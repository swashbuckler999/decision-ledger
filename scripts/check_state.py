"""Detect content dropped from the mutable state file with no copy elsewhere.

`00-PROJECT-STATE.md` is the only file in the ledger that gets rewritten, which
makes it the only place content can vanish silently. The rule is move-it-before-
you-remove-it; this script checks whether the rule was actually followed.

It compares the working copy against the last committed version, and for every
removed line asks: does this content still exist anywhere else in the ledger?
Lines that exist nowhere else are orphans.

Usage:
    python <plugin>/scripts/check_state.py            # report orphans
    python <plugin>/scripts/check_state.py --quiet    # exit code only

Exit codes: 0 nothing orphaned (or nothing to compare), 1 orphans found.

The matching is a heuristic and deliberately errs toward false positives: it is
better to ask about a line that was in fact preserved than to miss one that was
not. Rewording a line while keeping its meaning may flag it.
"""

import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _ledger as L  # noqa: E402

# Words too common to make a line distinctive.
STOPWORDS = {
    "that", "this", "with", "from", "have", "been", "were", "they", "them",
    "then", "than", "when", "what", "which", "will", "would", "could", "should",
    "about", "there", "their", "these", "those", "into", "only", "also", "some",
    "more", "most", "such", "here", "does", "done", "make", "made", "need",
    "needs", "still", "very", "just", "like", "each", "every", "both", "where",
}
MATCH_RATIO = 0.6
MIN_WORDS = 3


def content_words(line):
    out = set()
    for raw in line.lower().split():
        word = "".join(ch for ch in raw if ch.isalnum())
        if len(word) > 3 and word not in STOPWORDS:
            out.add(word)
    return out


def committed_version(path, cwd):
    """The last committed text of path, or None if unavailable."""
    try:
        rel = path.relative_to(cwd).as_posix()
    except ValueError:
        return None
    try:
        out = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=cwd,
                             capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=15)
    except Exception:
        return None
    return out.stdout if out.returncode == 0 else None


def ledger_corpus(exclude, payload=None):
    """Every line of every other ledger file, wherever they are configured."""
    roots = []
    for key in ("changelog", "journey", "constraints", "decisions",
                "rejections", "change_requests"):
        roots.append(L.path_for(key, payload))
    lines = []
    seen = set()
    for root in roots:
        candidates = sorted(root.rglob("*.md")) if root.is_dir() else [root]
        for path in candidates:
            if path == exclude or not path.is_file() or path in seen:
                continue
            seen.add(path)
            try:
                lines.extend(
                    path.read_text(encoding="utf-8-sig", errors="replace").splitlines())
            except Exception:
                continue
    return lines


def is_preserved(removed, corpus_sets):
    """True if some line elsewhere carries most of this line's content words."""
    words = content_words(removed)
    if len(words) < MIN_WORDS:
        return True  # too thin to judge; do not cry wolf
    for other in corpus_sets:
        if not other:
            continue
        overlap = len(words & other) / len(words)
        if overlap >= MATCH_RATIO:
            return True
    return False


def find_orphans(cwd=None, payload=None):
    """Lines dropped from the state file that exist nowhere else in the ledger.

    Returns (orphans, reason_if_not_checked).
    """
    # The payload matters: the Stop hook resolved git against the hook's cwd
    # but the briefing against the process cwd, so a mismatch compared the
    # wrong file against the right history.
    cwd = Path(cwd) if cwd else L.project_dir(payload)
    state = L.path_for("briefing", payload)
    if not state.is_file():
        return [], "no briefing file"

    old = committed_version(state, cwd)
    if old is None:
        # No git, or the file has never been committed. Fall back to the copy
        # SessionStart took, which is the only record of what the briefing
        # held before this session touched it. Without this the guard on the
        # one mutable file in the ledger was dead in exactly the projects that
        # have no history to recover from -- ADR-0050.
        old = L.read_briefing_snapshot(cwd, payload)
    if old is None:
        return [], "no earlier version to compare against"

    current = state.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    current_set = {line.strip() for line in current}

    removed = [line.strip() for line in old.splitlines()
               if line.strip() and line.strip() not in current_set]
    if not removed:
        return [], None

    corpus_sets = [content_words(line) for line in ledger_corpus(state, payload)]
    corpus_sets += [content_words(line) for line in current]

    return [line for line in removed if not is_preserved(line, corpus_sets)], None


def records_by_id(payload=None):
    """Every record in the ledger, keyed by the id in its frontmatter."""
    found = {}
    for kind in L.KIND_KEY:
        for path in L.records(kind, payload):
            rid = L.frontmatter(path).get("id", path.stem).strip()
            if rid:
                found[rid] = path
    return found


def find_broken_reversals(payload=None):
    """Reversals where only one half of the link was written.

    A reversal is two statements that have to agree: the rejection says it was
    overturned and names what overturned it, and the deciding record says what
    it overturns. Either half alone is worse than neither.

    A rejection marked `reversed` with nothing to point at vanishes from the
    briefing's do-not-propose list leaving no trace of why -- the next session
    sees no objection and no reversal, so the argument is simply gone. A
    decision claiming `reverses` against a rejection still marked `rejected`
    is the opposite: the briefing asserts both at once, telling the session not
    to propose what the project has decided to do.

    Checked rather than trusted because the two files are written by hand, in
    sequence, and the second one is the easy one to forget. See ADR-0065.
    """
    known = records_by_id(payload)
    problems = []

    for path in L.records("rej", payload):
        fm = L.frontmatter(path)
        rid = fm.get("id", path.stem)
        by = (fm.get("reversed_by") or "").strip()
        by = "" if by in ("null", "~") else by
        if L.is_reversed(path):
            if not by:
                problems.append(
                    f"{rid} is marked reversed but names nothing that reversed "
                    f"it; set `reversed_by` to the deciding record's id")
            elif by not in known:
                problems.append(
                    f"{rid} says it was reversed by {by}, which is not a record "
                    f"in this ledger")
            elif rid not in L.id_list(L.frontmatter(known[by]).get("reverses")):
                problems.append(
                    f"{rid} says it was reversed by {by}, but {by} does not "
                    f"list it in `reverses`")
        elif by:
            problems.append(
                f"{rid} names {by} in `reversed_by` but its status is still "
                f"\"{fm.get('status', '?')}\"; set it to \"reversed\"")

    for path in L.records("adr", payload):
        fm = L.frontmatter(path)
        rid = fm.get("id", path.stem)
        for target in L.id_list(fm.get("reverses")):
            if target not in known:
                problems.append(
                    f"{rid} claims to reverse {target}, which is not a record "
                    f"in this ledger")
            elif not L.is_reversed(known[target]):
                problems.append(
                    f"{rid} claims to reverse {target}, but {target} is still "
                    f"live -- the briefing will assert both at once")

    return problems


def main():
    L.use_utf8_stdout()
    L.take_project_flag(sys.argv)
    quiet = "--quiet" in sys.argv
    orphans, reason = find_orphans()

    broken = find_broken_reversals()
    if broken:
        if not quiet:
            print(f"{len(broken)} half-written reversal(s):\n")
            for line in broken:
                print(f"  {line}")
            print("\nA reversal is two linked statements. Until both are "
                  "written the briefing states something untrue about what "
                  "this project has settled.\n")

    if reason:
        if not quiet:
            print(f"orphan check not run: {reason}")
        return 1 if broken else 0
    if not orphans:
        if not quiet:
            print("No orphaned content. Everything removed from the state file "
                  "still exists elsewhere in the ledger.")
        return 1 if broken else 0

    if not quiet:
        print(f"{len(orphans)} line(s) removed from {L.rel_path_or_default("briefing")} with no copy "
              "elsewhere in the ledger:\n")
        for line in orphans:
            print(f"  {line}")
        print("\nIf any of that still matters, write it somewhere append-only "
              "before it is lost:")
        print(f"  a constraint or access rule -> {L.rel_path_or_default("constraints")}")
        print("  a decision, rejection or scope change -> a numbered record")
        print(f"  narrative, or an open question worth keeping -> {L.rel_path_or_default("journey")}")
        # Only say this where it is true. In a project without git there is no
        # previous version and telling the user there is would be the worst
        # possible wrong answer: this is the one file that can lose content and
        # the one environment with nothing to get it back from.
        if L.is_git_repo(L.project_dir()):
            print("\nThe previous version is still in git: "
                  f'git show HEAD:{L.rel_path_or_default("briefing")}')
        else:
            print("\nThis project has no git history, so there is no previous "
                  "version to recover from. If the line matters, it has to be "
                  "written somewhere now.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
