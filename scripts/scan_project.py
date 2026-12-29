"""Detect a project's existing memory conventions. Read-only.

This script never writes to the project it scans. It opens files, reads a
bounded prefix of each, and prints JSON. That is the whole blast radius.

Its job is the one judgement in adoption that must not be left to prose: what
files already exist, what each one is, and -- for a changelog -- what order and
entry format it uses. Getting the order wrong files new entries under the
oldest heading in a file that may hold years of work.

Usage:
    python <plugin>/scripts/scan_project.py [path]            # one project, JSON
    python <plugin>/scripts/scan_project.py --survey [parent] # every child, JSON array
"""

import json
import re
import subprocess
import sys
from pathlib import Path

MAX_READ = 400_000  # bytes read from any one file; enough to judge shape

# Two tiers, because matching loosely on an adoptable role is how a ledger
# ends up appending session narrative into someone's API reference.
#
#   strong: may match as the whole stem, a prefix or a suffix
#   exact:  must be the entire stem
#
# Surveying 82 projects found "notes" and "log" as suffixes catching
# API_NOTES.md, PLATFORM_NOTES.md, 02-research-notes.md and
# VIDEO_DOWNLOAD_research_log.md -- none of them journeys, all of them files
# the ledger would then have written into. See ADR-0013.
ROLE_PATTERNS = {
    "changelog": {
        "strong": ("changelog", "change-log", "changes", "release-notes", "releases"),
        "exact": ("history",),
    },
    "status": {
        "strong": ("status", "project-state"),
        "exact": ("state", "current", "progress"),
    },
    "journey": {
        "strong": ("journey", "devlog", "dev-log", "worklog", "work-log",
                   "session-log", "diary", "narrative"),
        "exact": ("log", "notes"),
    },
    "decisions": {
        "strong": ("decisions", "decision-log", "architecture-decisions"),
        "exact": ("adr",),
    },
    "rejections": {
        "strong": ("rejections", "rejected", "not-doing"),
        "exact": ("declined", "wontfix"),
    },
    "constraints": {
        "strong": ("constraints", "gotchas"),
        "exact": ("caveats", "limits", "environment"),
    },
    "plan": {
        "strong": ("plan", "roadmap"),
        "exact": ("todo", "backlog"),
    },
    "readme": {"strong": (), "exact": ("readme",)},
}

MEMORY_DIRS = (".ai", "docs/memory", "docs/project-memory", "docs/adr",
               "docs/decisions", "adr", "decisions", "docs/records")

DATE_RE = re.compile(r"(\d{4}-\d{2}-\d{2})")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import _ledger as L  # noqa: E402
import mine_history  # noqa: E402


def role_of(path):
    """Classify a file by name, or None. Exact matches win over loose ones."""
    stem = path.stem.lower().replace("_", "-").strip("-")
    # Strip a leading sequence number: "02-research-notes" -> "research-notes".
    stem = re.sub(r"^\d+[-.]", "", stem)

    for role, tiers in ROLE_PATTERNS.items():
        if stem in tiers["exact"] or stem in tiers["strong"]:
            return role
    for role, tiers in ROLE_PATTERNS.items():
        for name in tiers["strong"]:
            if stem.startswith(name + "-") or stem.endswith("-" + name):
                return role
    return None


def read_prefix(path):
    """The head of a candidate document, with secret-shaped text masked.

    Adoption reads documents the user did not hand over one by one, so what
    it reads can contain anything. Masking here means an excerpt quoted into
    a proposal, and from there into a record, carries no credential.
    ADR-0073.
    """
    try:
        with path.open("r", encoding="utf-8", errors="replace") as fh:
            text = fh.read(MAX_READ)
    except Exception:
        return ""
    return L.redact(text)[0]


VERSION_RE = re.compile(r"^#{2,4}\s+v?\d+(\.\d+)*\b", re.I)
DECLARED_RE = re.compile(
    r"(newest|most recent|latest)\s*(entries\s*)?(first|at the top)"
    r"|reverse[- ]chronological"
    r"|(oldest|earliest)\s*(entries\s*)?(first|at the top)", re.I)


def entry_lines(text):
    """Lines that head an entry, at the shallowest level that has any.

    An entry heading is dated or versioned: "## 2026-11-22 - thing" or
    "## v2 (Current - June 2026)". Requiring two of them missed every
    single-entry changelog, of which this corpus has several.
    """
    for level in ("## ", "### ", "#### "):
        rows = [ln for ln in text.splitlines()
                if ln.startswith(level)
                and (DATE_RE.search(ln) or VERSION_RE.match(ln))]
        if rows:
            return level.strip(), rows
    bullets = [ln for ln in text.splitlines()
               if ln[:2] in ("- ", "* ") and DATE_RE.search(ln)]
    if len(bullets) >= 2:
        return "bullet", bullets
    return None, []


def declared_order(text):
    """An order the file states outright, which beats any inference."""
    head = "\n".join(text.splitlines()[:25])
    m = DECLARED_RE.search(head)
    if not m:
        return None
    if m.group(0).lower().startswith(("oldest", "earliest")):
        return "oldest-first"
    return "newest-first"


def infer_order(rows):
    """Compare where the newest and oldest dates sit, not first versus last.

    First-versus-last is wrong whenever several entries share a date, which is
    most short changelogs -- it reports them as undetermined.
    """
    dated = [(DATE_RE.search(r).group(1), i) for i, r in enumerate(rows)
             if DATE_RE.search(r)]
    if len(dated) < 2:
        return "single-entry" if len(dated) == 1 else None
    newest = min(i for dt, i in dated if dt == max(d for d, _ in dated))
    oldest = min(i for dt, i in dated if dt == min(d for d, _ in dated))
    if newest == oldest:
        return "undetermined"
    return "newest-first" if newest < oldest else "oldest-first"


def git_order(path, root):
    """Where does new content actually land? The strongest available signal.

    Dates cannot settle a changelog whose entries all share one day, which is
    most short ones. Git can: compare the file against an earlier revision and
    see whether the added lines sit near the top or the bottom.
    """
    try:
        rel = path.relative_to(root).as_posix()
    except ValueError:
        return None
    try:
        log = subprocess.run(
            ["git", "log", "--format=%H", "-n", "8", "--", rel],
            cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20)
        commits = log.stdout.split()
        if len(commits) < 2:
            return None
        old = subprocess.run(["git", "show", f"{commits[-1]}:{rel}"],
                             cwd=root, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=20)
        if old.returncode != 0:
            return None
    except Exception:
        return None

    old_lines = old.stdout.splitlines()
    new_lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    if not old_lines or len(new_lines) <= len(old_lines):
        return None

    # The first line where the two versions diverge, as a fraction of the file.
    cut = next((i for i, (a, b) in enumerate(zip(new_lines, old_lines)) if a != b),
               len(old_lines))
    fraction = cut / max(len(new_lines), 1)
    if fraction < 0.25:
        return "newest-first"
    if fraction > 0.75:
        return "oldest-first"
    return None


def changelog_shape(path, root=None):
    """Order, heading style and entry count for a changelog-like file."""
    text = read_prefix(path)
    style, rows = entry_lines(text)
    declared = declared_order(text)
    inferred = infer_order(rows)

    order, source = declared, "declared"
    if not order or order in ("undetermined", "single-entry"):
        if inferred in ("newest-first", "oldest-first"):
            order, source = inferred, "inferred"
        else:
            from_git = git_order(path, root) if root else None
            if from_git:
                order, source = from_git, "git-history"
            else:
                order, source = inferred, None

    return {
        "order": order,
        "order_source": source,
        "order_confident": order in ("newest-first", "oldest-first"),
        "entry_style": style,
        "entry_sample": rows[0][:90] if rows else None,
        "dated_entries": len(rows),
        "truncated": path.stat().st_size > MAX_READ,
    }


def record_dir_shape(d):
    """Numbering convention inside an existing decisions directory."""
    files = [p for p in d.glob("*.md") if p.name.lower() != "readme.md"]
    prefixes, widths, highest = set(), set(), 0
    for p in files:
        m = L.RECORD_STEM_RE.match(p.stem)
        num = L.record_number(p.stem)
        if m and num is not None:
            # No prefix is itself a convention -- adr-tools writes 0001-foo.md.
            prefixes.add((m.group(1) or "").upper() or "(none)")
            widths.add(len(m.group(2)))
            highest = max(highest, num)
    return {
        "files": len(files),
        "prefixes": sorted(prefixes),
        "id_widths": sorted(widths),
        "highest_id": highest,
        "numbered": bool(prefixes),
    }


def scan(root):
    root = Path(root)
    out = {
        "project": root.name,
        "is_git": L.is_git_repo(root),
        "files": {},
        "memory_dirs": [],
        "has_ledger_config": (root / ".ledger.json").is_file(),
    }
    if not root.is_dir():
        out["error"] = "not a directory"
        return out

    candidates = []
    try:
        candidates += [p for p in root.iterdir() if p.is_file() and p.suffix.lower() == ".md"]
    except Exception:
        pass
    docs = root / "docs"
    if docs.is_dir():
        try:
            candidates += [p for p in docs.iterdir()
                           if p.is_file() and p.suffix.lower() == ".md"]
        except Exception:
            pass

    for p in candidates:
        role = role_of(p)
        if not role:
            continue
        try:
            size = p.stat().st_size
        except Exception:
            continue
        rel = p.relative_to(root).as_posix()
        entry = {"path": rel, "bytes": size,
                 "lines": read_prefix(p).count("\n") + 1}
        if role in ("changelog", "journey", "status"):
            entry.update(changelog_shape(p, root))
        # Keep the largest candidate per role; a project may have several.
        if role not in out["files"] or size > out["files"][role]["bytes"]:
            out["files"][role] = entry

    for rel in MEMORY_DIRS:
        d = root / rel
        if d.is_dir():
            info = {"path": rel}
            info.update(record_dir_shape(d))
            out["memory_dirs"].append(info)

    roles = set(out["files"])
    out["verdict"] = (
        "greenfield" if not roles and not out["memory_dirs"]
        else "adopt" if roles - {"readme"} or out["memory_dirs"]
        else "readme-only"
    )
    return out


ENTRY_TEMPLATES = {
    "##": "## {date} - {id} {title}\n\nRecorded in `{path}`.\n",
    "###": "### {date} - {id} {title}\n\nRecorded in `{path}`.\n",
    "####": "#### {date} - {id} {title}\n\nRecorded in `{path}`.\n",
}

# MIRRORS _ledger.DEFAULTS. This script cannot import it: it runs before a
# ledger exists and is documented as standalone and read-only, so the table is
# duplicated on purpose. That makes it drift, and it did -- `briefing` read
# 00-BRIEFING.md here while every other source said 00-PROJECT-STATE.md, so a
# scanner-written config pointed the hooks at a file the install page never
# told anyone to create. Keep the two in step; see ADR-0046.
LEDGER_DEFAULTS = {
    "briefing": "docs/project-memory/00-PROJECT-STATE.md",
    "changelog": "docs/project-memory/CHANGELOG.md",
    "journey": "docs/project-memory/JOURNEY.md",
    "constraints": "docs/project-memory/CONSTRAINTS.md",
    "index": "docs/project-memory/INDEX.md",
    "decisions": "docs/project-memory/decisions",
    "rejections": "docs/project-memory/rejections",
    "change_requests": "docs/project-memory/change-requests",
    "activity": "docs/project-memory/activity",
}

# The briefing and index are never adopted: the briefing is injected into every
# session and rewritten as state changes, which is incompatible with a
# maintained status log, and the index is generated. See ADR-0009.
ADOPTABLE = ("changelog", "journey", "constraints")


def propose(root):
    """Draft a .ledger.json from a scan, plus the questions a human must settle.

    Returns (config, review). Nothing is written; the caller decides.
    """
    info = scan(root)
    paths = dict(LEDGER_DEFAULTS)
    adopted, review = [], []

    for role in ADOPTABLE:
        found = info["files"].get(role)
        if found:
            paths[role] = found["path"]
            adopted.append(role)

    # Every directory that holds records gets a line, whether or not its
    # numbering is understood. Silence here is how a second decisions folder
    # appears beside someone's existing one with nobody told.
    # The ledger's own directory is not someone else's record folder. Without
    # this, a project that already has the ledger installed gets warned about
    # its own files on every scan.
    own = {Path(v).parent.as_posix() for v in LEDGER_DEFAULTS.values()}
    own |= {Path(v).as_posix() for v in LEDGER_DEFAULTS.values()}

    cfg_names = {}
    claimed = False
    for d in info.get("memory_dirs", []):
        if not d["files"] or d["path"] in own:
            continue
        if d.get("numbered") and not claimed:
            paths["decisions"] = d["path"]
            adopted.append("decisions")
            claimed = True
            review.append(
                f"{d['path']} already holds {d['files']} numbered records "
                f"(prefixes {', '.join(d['prefixes'])}, highest {d['highest_id']}). "
                f"Adopted: new decisions continue at "
                f"{d['highest_id'] + 1:04d}; nothing is renumbered.")
            if d["prefixes"] == ["(none)"]:
                cfg_names["record_names"] = "bare"
                review.append(
                    f"{d['path']} names records without a letter prefix "
                    "(adr-tools style), so new ones match: "
                    f"{d['highest_id'] + 1:04d}-title.md. The id inside each "
                    "record is still ADR-NNNN.")
        else:
            review.append(
                f"{d['path']} holds {d['files']} file(s) with no numbering this "
                "tool recognises. NOT adopted -- decisions default to "
                f"{LEDGER_DEFAULTS['decisions']}. Check it by hand: if those are "
                "records, point `paths.decisions` at that directory instead, or "
                "you will end up with two decision folders.")
            unclassified.append(d["path"])

    cfg = {"version": 1, "paths": paths, "adopted": sorted(set(adopted))}
    cfg.update(cfg_names)

    # The other two states. `adopted` on its own said nothing about a file it
    # did not name, so a discovered file could stay live beside the ledger
    # without anybody choosing that -- see ADR-0061. Every discovered file
    # now lands in exactly one of adopted / backfill / frozen, and anything
    # that lands in none is named so the skill has to ask.
    cfg["backfilled"] = []
    cfg["frozen"] = []
    unclassified = []

    cl = info["files"].get("changelog")
    if cl:
        if cl["order_confident"]:
            cfg["changelog_order"] = cl["order"]
            review.append(
                f"Changelog order is {cl['order']}, from {cl['order_source']}.")
        else:
            # Leaving the key out would silently fall back to the default,
            # which is the same guess with none of the paper trail. Write it
            # down, mark it unconfirmed, and make the skill ask.
            cfg["changelog_order"] = "newest-first"
            cfg["unconfirmed"] = ["changelog_order"]
            review.append(
                f"CANNOT DETERMINE changelog order (saw '{cl['order']}' from "
                f"{cl['dated_entries']} entries). Proposed newest-first as the "
                "corpus default and marked it unconfirmed. ASK the user before "
                "writing this config -- a wrong order files entries where "
                "nobody will look.")
        template = ENTRY_TEMPLATES.get(cl["entry_style"])
        if template:
            cfg["changelog_entry"] = template
            review.append(
                f"Entry format copied from the file's own style "
                f"({cl['entry_style']}): {cl['entry_sample']}")

    status = info["files"].get("status")
    if status:
        # Frozen, not "left alone". A status entry is Done / Open / waiting
        # on / why it shifted -- a snapshot of the briefing with a date on
        # it, which makes the file a log of past briefings. Every one of
        # those jobs already has a home: the changelog, the briefing itself,
        # the journey. It fills no empty role, so by the deciding rule it is
        # frozen. "Points at it" is what left it live and being written by
        # hand beside the ledger for a day (ADR-0061).
        cfg["frozen"].append(status["path"])
        review.append(
            f"{status['path']} ({status['bytes']:,} bytes) is FROZEN, not "
            "adopted. It cannot be the briefing -- the briefing is capped, "
            "injected every session and rewritten in place, while a status "
            "log is long on purpose. But it fills no empty ledger role "
            "either: what its entries hold is already housed by the "
            "changelog, the briefing and the journey. So it is kept exactly "
            "as its author left it, as the historical copy, and never "
            "written to again. Do NOT add a banner to it saying so -- the "
            "redirect goes in the briefing and in the README's reading "
            "order.")

    # A record role found as a single FILE rather than a directory. Detected
    # but never adoptable: records are one file each, and REJ-0003 rejected
    # the single-file shape. Saying nothing is the ADR-0014 defect -- a real
    # install met a project whose whole decision history was an 800-line
    # DECISIONS.md, and the scanner discussed changelog formatting while
    # ignoring it. The file then sits unreferenced while new records start at
    # 0001 beside it, which is the loss this tool exists to prevent.
    for role, label in (("decisions", "decision"), ("rejections", "rejection"),
                        ("change_requests", "change-request")):
        found = info["files"].get(role)
        if not found:
            continue
        cfg["backfilled"].append(found["path"])
        review.append(
            f"{found['path']} ({found['bytes']:,} bytes, "
            f"{found.get('lines', 0):,} lines) holds {label} history in ONE "
            "file. Not adopted: this ledger writes one record per file, and "
            "the single-file shape was rejected in REJ-0003 because it has to "
            "be edited to supersede anything, which breaks the append-only "
            f"guarantee. New {label}s will go to "
            f"{LEDGER_DEFAULTS[role]}/ starting at 0001.\n"
            f"      It is NOT ignored: run the `ledger-backfill` skill, "
            "which reads a decisions document as a source in its own "
            "right -- the author already drew the boundaries, dated the "
            "entries and wrote the reasoning, so nothing has to be "
            "invented. Entries marked superseded become real supersedes "
            "/ superseded_by links, which a flat file cannot express. "
            f"Start with: read_decisions_doc.py {found['path']} "
            "--summary. The original is never modified, moved or "
            "deleted, and stays the historical source: link it from the "
            "briefing (ADR-0009). If it is still being written to, "
            "settle which store is authoritative first -- two live "
            "places for one kind of record is worse than one old one.")

    if not info["is_git"]:
        review.append(
            "Not a git repository: the Stop hook and orphan detection stay "
            "silent here, because both compare against committed history.")

    # A project with months of commits and no notes is not greenfield, however
    # empty its docs directory looks. Treating it as greenfield is how the
    # reasoning behind everything already built gets left in the commit log
    # where no future session will look for it.
    # ...unless the ledger is already installed here. The ledger's own files are
    # deliberately excluded from role detection, so an installed project looks
    # like one with no memory files at all, and every scan of every real
    # installation was advising a backfill that would duplicate what is already
    # recorded. Checked on the records themselves rather than the config, since
    # a project can have the directory without a .ledger.json.
    installed = info.get("has_ledger_config") or any(
        d["files"] for d in info.get("memory_dirs", []) if d["path"] in own)

    if info["is_git"] and not (set(info["files"]) - {"readme"}) and not installed:
        try:
            hist = mine_history.scan(root)
        except Exception:
            hist = None
        if hist and hist["total_commits"] >= 5:
            span = (f"({hist['first_commit']} to {hist['last_commit']})"
                    if hist["first_commit"] else "")
            if hist["matched"]:
                review.append(
                    f"No memory files, but {hist['total_commits']} commits exist "
                    f"{span} and {hist['matched']} of them carry evidence worth a "
                    "record. This project is NOT greenfield. Run the "
                    "`ledger-backfill` skill before starting new work, or "
                    "everything decided so far stays invisible to the next "
                    "session.")
            else:
                # Advising a reconstruction that will find nothing is noise, and
                # noise is what gets a tool uninstalled. Say what is true: the
                # history is there and carries no written reasoning to recover.
                review.append(
                    f"No memory files, and {hist['total_commits']} commits exist "
                    f"{span}, so this project is NOT greenfield -- but none of "
                    "those commits carry recoverable reasoning: no message "
                    "bodies, no reverts, nothing stating a reason. Running the "
                    "`ledger-backfill` skill would reconstruct almost nothing, "
                    "so start the ledger from now instead and ask the owner for "
                    "the rejections directly. Work that was considered and "
                    "dropped is the one thing no history can reconstruct, and "
                    "here it is the only thing left to recover.")

    # Named last so it is the final thing read, and emitted even when empty
    # is not: a key that is sometimes absent is a key nobody checks. An
    # adoption that cannot place a file must ask rather than finish, so the
    # skill is told here, by the scanner, which files are still homeless.
    if unclassified:
        cfg["unclassified"] = sorted(unclassified)
        review.append(
            "UNCLASSIFIED, and the adoption cannot be reported finished "
            "while they are: " + ", ".join(sorted(unclassified)) + ".\n"
            "      Every file this project keeps has to end in exactly one "
            "state -- adopted (it fills a ledger role nothing else fills, "
            "and the ledger appends to it), backfilled (its content is read "
            "into records, then it is frozen), or frozen (the ledger "
            "already fills its role, so it is kept as the historical copy "
            "and never written to again). A file in none of them stays live "
            "beside the ledger by default, which is two maintainers for one "
            "body of knowledge. Ask the user about each, then write it into "
            "the config. See ADR-0061.")

    # Never close a store you cannot redirect. Closing a file the project's
    # own CLAUDE.md still routes records at produces two stores with
    # contradictory instructions, and puts the authoritative one on the losing
    # side: the instruction file is injected every turn, `.ledger.json` is read
    # by nobody. Measured on a real project, the ledger then received nothing
    # for three weeks while decisions landed daily in the closed file, with
    # every surface still reporting healthy. Checked here, before the config is
    # written, because afterwards the closure is already a fact. See ADR-0078.
    closing = list(cfg.get("frozen") or []) + list(cfg.get("backfilled") or [])
    conflicts = L.routing_conflicts(root, targets=closing) if closing else []
    if conflicts:
        cfg["routing_conflicts"] = [
            f"{h['file']}:{h['line']} -> {h['target']}" for h in conflicts]
        shown = "\n".join(
            f"        {h['file']}:{h['line']}  {h['text']}" for h in conflicts[:8])
        review.append(
            "ROUTING CONFLICT. This adoption would close a store the "
            "project's own instructions still point at:\n" + shown + "\n"
            "      An instruction file is injected into every turn and "
            "`.ledger.json` is not, so the instruction wins and the ledger "
            "receives nothing -- silently, while every surface reports "
            "healthy. DO NOT write this config as it stands. Either propose "
            "the exact edit to the file above and have the user approve it, "
            "or adopt that store read-only and leave it open. Never close a "
            "store you cannot redirect. See ADR-0078.")

    return cfg, review


USAGE = """\
usage: scan_project.py [--propose | --survey] [<path>]

  <path>       the project to scan; defaults to the working directory
  --propose    print a .ledger.json proposal for that one project
  --survey     scan every CHILD directory of <path> as its own project

This script takes the project as a POSITIONAL path, not --project. Other
scripts here do take --project, and that inconsistency is what made an
unrecognised flag worth rejecting rather than silently reading as a path:
`--survey --project "<root>"` used to die with FileNotFoundError: '--project'.
See ADR-0085.
"""


def main():
    L.use_utf8_stdout()
    flags = {"--survey", "--propose"}
    unknown = [a for a in sys.argv[1:] if a.startswith("-") and a not in flags]
    if unknown:
        print(f"scan_project.py: unrecognised option {unknown[0]!r}\n",
              file=sys.stderr)
        print(USAGE, file=sys.stderr)
        return 2
    args = [a for a in sys.argv[1:] if a not in flags]
    target = Path(args[0]) if args else Path.cwd()

    if "--propose" in sys.argv:
        cfg, review = propose(target)
        print(json.dumps(cfg, indent=2))
        if review:
            print("\n--- review before writing this config ---", file=sys.stderr)
            for note in review:
                print(f"  * {note}", file=sys.stderr)
        return 0

    if "--survey" not in sys.argv:
        print(json.dumps(scan(target), indent=2))
        return 0

    results = []
    for child in sorted(q for q in target.iterdir() if q.is_dir()):
        if child.name.startswith("."):
            continue
        try:
            results.append(scan(child))
        except Exception as exc:
            results.append({"project": child.name, "error": repr(exc)})
    print(json.dumps(results, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
