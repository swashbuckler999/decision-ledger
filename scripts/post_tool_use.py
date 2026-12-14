"""PostToolUse hook: keep a raw activity trail of file changes.

Not documentation -- working notes. Its only job is to give wrap-session
something factual to reconstruct from when the conversation itself is gone.
The activity folder is self-ignoring, so this never pollutes the repository.

**The trail is best-effort and systematically incomplete.** The hook matches
`Edit|Write|NotebookEdit`, so a file changed through the shell -- a heredoc, a
`sed -i`, a Python one-liner -- leaves no entry. A live session found this
directly: the same file edited via Bash produced nothing and via Edit produced
an entry immediately, and in permission modes that encourage the shell the
under-recording is the normal case, not the exception.

Matching `Bash` as well was considered and rejected: it would log every `ls`
and `git status` into a file nobody reads, and still could not say which
commands wrote anything.

So the trail is a hint, never evidence. Anything that must survive goes in a
record, which is written deliberately. Nothing in the ledger's promises rests
on this file being complete.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _ledger as L  # noqa: E402

GITIGNORE = "# Working notes, not documentation.\n*\n!.gitignore\n"


def body():
    payload = L.read_hook_input()
    if not L.ledger_exists(payload):
        return

    tool = payload.get("tool_name", "?")
    target = (payload.get("tool_input") or {}).get("file_path", "")
    if not target:
        return

    try:  # show the path relative to the project when we can
        target = str(Path(target).resolve().relative_to(L.project_dir(payload).resolve()))
    except Exception:
        # Outside the project. Record that it happened, never where: the full
        # path would carry a home directory and a username into a file that
        # lives in the project, and this trail exists to reconstruct work on
        # THIS project, which an outside path does not help with. A real
        # install noticed its own edit to a file under ~/.ssh being written
        # out in full.
        target = "(a file outside the project)"

    if L.is_ledger_path(target, payload):
        return  # do not log edits to the ledger itself

    # A project can name files whose very path it does not want written down
    # -- `never_read` in .ledger.json. The trail stores no file contents, so
    # this is about the path itself: "secrets/prod-aws.key" names the thing it
    # holds. ADR-0073.
    if L.is_excluded(target, payload):
        return

    folder = L.activity_dir(payload)
    L.append_line(folder / f"{L.today()}.md", f"- {L.now_iso()} {tool} `{target}`")


L.guard(body)
