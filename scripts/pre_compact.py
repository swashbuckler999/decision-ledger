"""PreCompact hook: the single most important hook in this plugin.

Compaction is where reasoning dies. The conclusion survives the summary; the
argument that produced it usually does not. This hook does two things:

1. Writes a checkpoint to the activity log so there is an on-disk trace
   regardless of what the summary keeps.
2. Prints instructions for the compaction summary itself. On exit 0 a PreCompact
   hook's stdout becomes those instructions (capped at 10,000 characters).
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _ledger as L  # noqa: E402

INSTRUCTIONS = """\
Preserve decision reasoning above all else in this summary -- by pointing at
where it already lives, not by repeating it.

Reasoning already written into docs/project-memory/ is carried as its record
id and path and nothing else: `ADR-0031`, `REJ-0009`,
docs/project-memory/decisions/ADR-0031-....md. Do not quote it, summarise it,
or restate its argument. The record is the copy; this summary is not a second
one. An id costs a few tokens and the argument behind it costs hundreds, and
whoever reads this summary can open the file.

Keep in full, and ONLY for reasoning produced since the last compaction:
- every choice made and the argument that produced it, not just the conclusion
- every option considered and discarded, and the reason it lost
- every point where the user objected, corrected course, or changed scope
- constraints discovered, and assumptions still unverified

Anything older than the last compaction is either on disk, and therefore a
pointer, or it was lost before this hook could reach it. Do not carry forward
the lists a previous summary built: re-earn every item from this stretch of
the session alone. Lists that only grow are how this summary comes to cost
more than the conversation it replaces.

Mark reasoning that is not yet on disk as UNRECORDED where you keep it. That
label is the next session's first task: write those records, then cite them by
id. Reasoning only reaches this summary once; once it is in the ledger it
survives every later compaction for the price of an id.

Drop freely: tool output, file listings, command transcripts, intermediate
search results, and restatements of code already on disk. Those can be
recovered by reading the repository. Reasoning cannot.

Target about 15,000 characters. Going over is not a reason to squeeze the
reasoning out -- it means reasoning that belongs in docs/project-memory/ is
still only in the conversation. The remedy is to record it and cite it, not to
say less about it.
"""

FLUSH_FIRST = """\
Before continuing work after compaction, write every item marked UNRECORDED
into docs/project-memory/ with the decision-ledger skill. First task, not a
later one -- an unrecorded decision is one compaction away from gone.
"""


def unrecorded_hint(payload):
    """Say what this session changed and what the ledger actually received.

    The brief used to ask the model to recall which reasoning was unrecorded.
    It is cheaper and more reliable to read it off disk: this is the same
    question the Stop gate answers, and the answer bounds what the summary has
    to carry. A session that recorded nothing is told so plainly, because that
    is the case where the summary is the only copy.

    Returns "" when it cannot tell. A hint is worth having and never worth
    losing the instructions over, so every failure here is silent.
    """
    try:
        cwd = L.project_dir(payload)
        files = L.changed_this_session(cwd, payload)
        if not files:
            return ""
        outside = [f for f in files if not L.is_ledger_path(f, payload)]
        records = [f for f in files if L.is_recording_path(f, payload)]
        if not outside:
            return ""  # nothing happened here to have reasoning about
        if not records:
            return (f"\nThis session changed {len(outside)} file(s) outside the"
                    " ledger and wrote no\nrecords. Nothing decided in this"
                    " stretch is on disk yet, so this summary is\nits only"
                    " copy: keep that reasoning, mark it UNRECORDED, and cite"
                    " nothing.\n")
        return (f"\nThis session changed {len(outside)} file(s) outside the"
                f" ledger and wrote {len(records)} record\nfile(s). Cite those"
                " by id rather than restating them, and keep only what\nthey do"
                " not yet cover.\n")
    except Exception:
        return ""


def body():
    payload = L.read_hook_input()

    # The instructions used to print before this test, so every project being
    # compacted -- on a machine where the plugin is installed at user scope,
    # that is every project -- was told to write records into
    # docs/project-memory/. A directory it had never asked for, named in a
    # voice it had no reason to trust. The plugin is opt-in everywhere else;
    # this was the one place it was not. Found by an external review
    # (ADR-0069).
    #
    # `project_scope_enabled` is here as well as `ledger_exists` because
    # ADR-0057 settled that a project-scope enable IS the consent. A project
    # that opted in but has not had its ledger created yet still wants its
    # reasoning rescued -- that is the window in which losing it costs most.
    if not (L.ledger_exists(payload)
            or L.project_scope_enabled(L.project_dir(payload))):
        return

    # The brief, then what this session has and has not recorded, then the
    # instruction that acts on it. Order matters: the hint is the only part
    # read off disk, and it is what tells the summary how much it must carry.
    print(INSTRUCTIONS + unrecorded_hint(payload) + "\n" + FLUSH_FIRST)

    if not L.ledger_exists(payload):
        return

    trigger = payload.get("trigger", "unknown")
    log = L.activity_dir(payload) / f"{L.today()}.md"
    L.append_line(log, f"- {L.now_iso()} **compaction checkpoint** (trigger: {trigger})")


L.guard(body)
