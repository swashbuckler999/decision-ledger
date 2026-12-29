"""Report what this project's session context costs, in tokens.

A line count says nothing about what a session is charged. This prints the
figure SessionStart recorded for the last real injection, and a breakdown by
source computed from the ledger as it stands now, so it is visible which part
of the context is expensive and which part is merely long.

Usage:
    python <plugin>/scripts/context_cost.py            # report
    python <plugin>/scripts/context_cost.py --quiet    # exit code only

Exit codes: 0 under the ceiling or no ceiling set, 1 over the ceiling.

Token counts are estimates. `_ledger.estimate_tokens` explains the arithmetic
and why no tokenizer ships with this plugin (ADR-0071). Treat them as accurate
to within roughly a fifth -- enough to decide what to compact, not enough to
bill anyone.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _ledger as L  # noqa: E402


def read(path):
    try:
        return path.read_text(encoding="utf-8-sig", errors="replace")
    except OSError:
        return ""


def breakdown(payload=None):
    """(label, tokens, detail) per source SessionStart draws on."""
    rows = []

    state = L.path_for("briefing", payload)
    if state.is_file():
        text = read(state)
        rows.append((L.rel_path_or_default("briefing", payload), L.estimate_tokens(text),
                     f"{L.count_lines(state)} lines, injected whole unless "
                     f"state_max_lines is set"))

    constraints = L.path_for("constraints", payload)
    if constraints.is_file():
        headings = [ln for ln in read(constraints).splitlines()
                    if ln.startswith("## ")]
        rows.append(("constraints (headings only)",
                     L.estimate_tokens("\n".join(headings)),
                     f"{len(headings)} of them; the detail stays on disk"))

    for kind, label in (("adr", "decisions in force"),
                        ("rej", "settled rejections"),
                        ("cr", "change requests")):
        lines = []
        for path in L.records(kind, payload):
            front = L.frontmatter(path)
            # Only what SessionStart actually injects. Counting every record
            # on disk would overstate the cost of a long-lived ledger, which
            # is the opposite of the mistake this script exists to correct.
            if kind == "adr":
                if front.get("status", "").strip().lower() != "accepted":
                    continue
            elif kind == "rej" and L.is_reversed(path):
                continue
            rid = front.get("id", path.stem)
            lines.append(f"- **{rid}** {front.get('title', path.stem)}")
        if lines:
            rows.append((label, L.estimate_tokens("\n".join(lines)),
                         f"{len(lines)} injected, one line each"))

    return rows


def main(argv):
    quiet = "--quiet" in argv
    payload = {}
    cwd = L.project_dir(payload)

    measured = L.read_context_cost(cwd, payload)
    cap = L.context_max_tokens(payload)
    rows = breakdown(payload)
    listed = sum(tokens for _label, tokens, _detail in rows)

    if not quiet:
        if measured is None:
            print("No injection has been measured yet. The figure is written "
                  "by SessionStart, so it appears after this project's next "
                  "session starts.")
        else:
            print(f"Last measured injection: ~{measured} tokens, "
                  f"charged at the start of every session.")
        print()
        print("By source, as the ledger stands now:")
        width = max((len(label) for label, _t, _d in rows), default=0)
        for label, tokens, detail in rows:
            print(f"  {label.ljust(width)}  ~{str(tokens).rjust(6)}  {detail}")
        print(f"  {'listed above'.ljust(width)}  ~{str(listed).rjust(6)}")
        print()
        if measured is not None and measured > listed:
            print(f"The measured figure is ~{measured - listed} tokens higher "
                  f"than the sources above. That difference is the fixed "
                  f"scaffolding -- headings, the script paths, the standing "
                  f"instructions -- and it is paid whatever the ledger holds.")
            print()
        if cap is None:
            print("No ceiling is set. `context_max_tokens` in .ledger.json "
                  "sets one; nothing is cut without it (ADR-0066).")
        elif measured is None:
            print(f"Ceiling: {cap} tokens. Nothing measured against it yet.")
        elif measured > cap:
            print(f"OVER the {cap}-token ceiling this project set, by "
                  f"{measured - cap}.")
        else:
            print(f"Under the {cap}-token ceiling this project set, with "
                  f"{cap - measured} to spare.")

    if cap is not None and measured is not None and measured > cap:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
