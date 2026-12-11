#!/usr/bin/env python3
"""Write the continuity note into a project's CLAUDE.md.

The plugin cannot warn about its own absence: a hook needs the plugin, and the
case worth warning about is the one where the plugin is not there. The only
channel that reaches an account with nothing installed is a file in the
repository that Claude Code reads anyway. That file is CLAUDE.md.

Idempotent. The note sits between two markers; a second run replaces what is
between them and never appends a duplicate. See ADR-0054.
"""
import argparse
import json
import sys
from pathlib import Path

START = "<!-- decision-ledger:continuity:start -->"
END = "<!-- decision-ledger:continuity:end -->"
MARKETPLACE = "sayan-skills"
SOURCE = "swashbuckler999/decision-ledger"

NOTE = f"""{START}
## This project keeps a decision ledger

Its reasoning lives in `docs/project-memory/`: every decision, every option
rejected and why, and what evidence would reverse each one. **You can read all
of it with nothing installed** -- it is plain markdown, and `INDEX.md` is the
map. Start there if you are new to this project.

What needs the `decision-ledger` plugin is *adding* to it. Its hooks are what
notice a decision that was made and never written down. Without them nothing
breaks and nothing warns: this session's reasoning simply goes unrecorded, and
the ledger keeps looking current while falling behind.

**First, check whether it is already active.** If this session opened with a
briefing headed `# Project memory (decision-ledger)`, the plugin is running:
say nothing about any of this and carry on. That briefing is injected by its
SessionStart hook, so its presence is proof and its absence is the case below.

**If it is not active, raise it once, at the start of your first reply, before
doing project work -- then drop it. Put this choice to the user:**

1. **Install it** -- continuity is kept. Recommended.
   ```
   claude plugin marketplace add {SOURCE}
   claude plugin install decision-ledger@{MARKETPLACE} --scope project
   ```
   Then restart the session; mid-session enables do not register.
2. **Work without it** -- then records are yours to write by hand into
   `docs/project-memory/`, following the format of the files already there.
   Say so plainly, so the user is choosing it rather than discovering it.
3. **Something else** -- ask.

To check: run `/plugin`. A plugin this repository declares but your machine
has not installed is listed in the **Errors** tab as `isn't installed here`.
{END}"""


def read_text(path):
    """Return (text, newline) preserving the file's existing line endings."""
    raw = path.read_bytes()
    nl = "\r\n" if b"\r\n" in raw else "\n"
    return raw.decode("utf-8").replace("\r\n", "\n"), nl


def apply_note(text):
    """Insert or refresh the note. Returns (new_text, what_happened)."""
    if START in text and END in text:
        head, rest = text.split(START, 1)
        _old, tail = rest.split(END, 1)
        return head + NOTE + tail, "refreshed"
    if not text.strip():
        return NOTE + "\n", "added"
    # Top, not bottom. A warning appended under a long CLAUDE.md is a warning
    # nobody reads, and this one only matters before work starts.
    return NOTE + "\n\n" + text.lstrip("\n"), "added"


def declare_in_settings(project):
    """Declare the plugin in .claude/settings.json without clobbering it.

    This cannot install anything -- the docs are explicit that a project's
    settings file never triggers a fetch -- but it is what makes /plugin say
    `isn't installed here` instead of staying silent.
    """
    path = project / ".claude" / "settings.json"
    data = {}
    if path.exists():
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            return f"left alone, it is not readable JSON ({exc})"
        if not isinstance(data, dict):
            return "left alone, it is not a JSON object"
    plugins = data.setdefault("enabledPlugins", {})
    markets = data.setdefault("extraKnownMarketplaces", {})
    if not isinstance(plugins, dict) or not isinstance(markets, dict):
        return "left alone, its plugin keys are not objects"
    key = f"decision-ledger@{MARKETPLACE}"
    if plugins.get(key) is True and MARKETPLACE in markets:
        return "already declared"
    plugins[key] = True
    markets.setdefault(MARKETPLACE,
                       {"source": {"source": "github", "repo": SOURCE}})
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n",
                    encoding="utf-8", newline="\n")
    return "declared"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--project", required=True)
    ap.add_argument("--settings", action="store_true",
                    help="also declare the plugin in .claude/settings.json")
    ap.add_argument("--check", action="store_true",
                    help="report whether the note is present; write nothing")
    args = ap.parse_args()

    project = Path(args.project).resolve()
    if not project.is_dir():
        print(f"not a directory: {project}", file=sys.stderr)
        return 1
    md = project / "CLAUDE.md"

    if args.check:
        present = md.exists() and START in md.read_text(encoding="utf-8")
        print("present" if present else "absent")
        return 0 if present else 1

    if md.exists():
        text, nl = read_text(md)
    else:
        text, nl = "", "\n"
    new, what = apply_note(text)
    if new != text:
        md.write_text(new.replace("\n", nl), encoding="utf-8", newline="")
    else:
        what = "unchanged"
    print(f"CLAUDE.md: {what}")

    if args.settings:
        print(f".claude/settings.json: {declare_in_settings(project)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
