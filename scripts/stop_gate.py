"""Stop hook: notice when code changed but nothing was recorded.

Deliberately a reminder, not a wall. Blocking every turn that touches a file
would train the user to disable the plugin within a day, and most turns do not
contain a decision worth recording. Set LEDGER_STRICT=1 to make it block
instead; the loop guard below honours stop_hook_active either way.

It also de-duplicates: it nags once per distinct set of unrecorded changes, not
once per turn, so a long session does not repeat the same reminder ten times.
"""

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _ledger as L  # noqa: E402
import check_state  # noqa: E402

MESSAGE = """\
Code changed this session but nothing was written to the decision ledger.

Changed outside the ledger:
{changed}

If any of that involved a choice between options, an idea you tried and
dropped, a scope change, or a point where the user corrected you, record it now
with the `decision-ledger` skill. One record per decision.

If it was purely mechanical -- a rename, a typo, a formatting pass -- no record
is needed and you can ignore this.
"""

ORPHAN_MESSAGE = """\
Content was removed from the briefing file and exists nowhere else in the
ledger ({state}):

{orphans}

That file is the only mutable one here, so this content has no other copy. If
it still matters, write it somewhere append-only before the change is
committed:

  a constraint or access rule     -> {constraints}
  a decision, rejection or change -> a numbered record
  narrative, or an open question  -> {journey}

If it is genuinely obsolete, removing it is correct and you can ignore this.
{recovery}
"""

# Said only where it is true. Promising a recovery that does not exist, about
# the one file that can lose content, in the one environment with no history,
# would be the worst wrong answer this hook could give.
IN_GIT = "The previous version remains in git until the working tree is committed."
NO_GIT = ("This project has no git history: there is no previous version of "
          "that file to recover from.")


BRIEFING_MESSAGE = """This project has {n} ledger record(s) but no briefing file ({state}).

The briefing is the cold-start entry point: without it, someone arriving with
no memory of this work has to read every record to find out where things
stand, and a new session will say the state is unknown.

Write it now -- current state, what is in progress, what is blocked, the next
step, and pointers to the fuller files.

Length is not the test; shape is. It carries what is true *now* plus pointers
to the records that hold the detail, and it is rewritten as things change
rather than appended to. A section carrying detail that no record holds is the
thing to avoid, however short the file is.
"""


def missing_briefing_warning(cwd, payload):
    """Records accumulating with no briefing.

    Checked on its own because the other two warnings cannot see it: writing
    records *is* touching the ledger, so a project can fill up with records,
    never trip anything, and still fail the one promise this plugin makes.
    """
    if L.path_for("briefing", payload).is_file():
        return None
    n = sum(len(L.records(k, payload)) for k in L.KIND_KEY)
    if not n:
        return None  # nothing recorded yet; nothing to brief
    if already_reported(cwd, "last-briefing", str(n), payload):
        return None
    return BRIEFING_MESSAGE.format(
        n=n, state=L.path_for("briefing", payload).name)


OVERLONG_MESSAGE = """The briefing is longer than this session can inject: {rel} is {total} lines, and the first {cap} reach a session.

So {missing} line(s) at the end of it reach nobody -- and the end of that file
is where the pointers live: the constraints, the open questions, the next step.
Nothing is lost from the repository; every record is still on disk. What is
lost is the signposting a cold start runs on, which is the briefing's one job.

This is yours to fix now, as part of wrapping up, and it does not need the
user's permission: the briefing is a compaction of what is true now, not a log
that grows. Find the sections that have turned into history, put them in a
numbered record or the journey file, confirm they are there, and only then
take them out of the briefing.

Do not delete the overflow, and do not raise `state_max_lines` instead of
doing the rewrite.
"""


REVERSAL_MESSAGE = """{n} half-written reversal(s) in the ledger:

{detail}

A reversal is two statements that have to agree: the rejection records that it
was overturned and by what, and the deciding record records what it overturns.
Until both are written the briefing states something untrue about what this
project has settled -- either an objection that silently vanished, or one
asserted against a decision the project has already taken.

Finish the link. Never edit the rejection's reasoning to do it: set its status
to `reversed`, add `reversed_by`, and leave what was argued exactly as it was
argued.
"""


def reversal_warning(cwd, payload):
    """A reversal with only one of its two halves written.

    Not left to the agent's memory, because the second file is written after
    the first and is the easy one to forget -- and the result is a ledger that
    reads as confident and is wrong. ADR-0065.
    """
    try:
        broken = check_state.find_broken_reversals(payload)
    except Exception:
        return None
    if not broken:
        return None
    if already_reported(cwd, "last-reversals", digest_of(broken), payload):
        return None
    return REVERSAL_MESSAGE.format(
        n=len(broken), detail="\n".join(f"  - {b}" for b in broken))


def briefing_length_warning(cwd, payload):
    """A briefing long enough that part of it reaches no session.

    Length on its own is no longer a finding. The briefing is a compaction of
    what is currently true, so a big project's is legitimately big and a line
    count cannot tell a briefing from a history anyway (ADR-0066). This fires
    only where lines are actually being lost -- past a limit the project
    asked for, or past the backstop.

    Checked at the end of a session as well as at the start, because this is
    where it grows: a session that lengthened the briefing had already read it,
    so the start-of-session notice is a turn too early to have seen what this
    turn did. ADR-0003 -- a rule that depends on an agent remembering a
    sentence is the kind that fails.

    Re-reported when the count changes, so a file still growing says so again
    rather than being silenced by the first warning.
    """
    state = L.path_for("briefing", payload)
    if not state.is_file():
        return None
    cap, _chosen = L.state_line_budget(payload)
    total = L.count_lines(state)
    if total <= cap:
        return None
    if already_reported(cwd, "last-overlong", str(total), payload):
        return None
    return OVERLONG_MESSAGE.format(
        rel=L.rel_path_or_default("briefing", payload), total=total, cap=cap,
        missing=total - cap)


# Three sessions, not two: one session that only adds is ordinary -- a
# decision was taken and the briefing gained a line for it. Two is a habit
# forming. Three is the file having stopped being a compaction, which is the
# only thing worth interrupting anyone about.
GROWTH_SESSIONS = 3

BRIEFING_GROWTH = "ledger-briefing-growth"

GROWTH_MESSAGE = (
    "**{rel} has only grown for {runs} sessions running.** Nothing has been "
    "taken out of it in that time, which means it is being appended to and "
    "cut rather than rewritten -- a log with a status header, not a briefing.\n\n"
    "This is your work at wrap-up, not a decision to hand to the user. The "
    "briefing carries what is true NOW plus pointers; anything in it that has "
    "become history belongs in an append-only record. Move it there, confirm "
    "it landed, then remove it from the briefing. The orphan guard will fail "
    "the session if a line leaves that file without appearing somewhere else, "
    "so the rewrite is checked rather than trusted."
)


BUDGET_MESSAGE = (
    "**This project's session context is over the ceiling it set.** The last "
    "briefing injection cost about **{tokens} tokens**; `context_max_tokens` "
    "is {cap}.\n\n"
    "That estimate covers everything SessionStart assembled -- the briefing, "
    "the constraints, the decisions in force, the settled rejections and the "
    "script paths -- and it is charged on every session of this project, "
    "before any work begins. Bring it down by compacting the briefing and "
    "moving what has become history into records, not by cutting what a "
    "session needs to know: a ceiling met by dropping a live constraint costs "
    "more than it saves. `python <plugin>/scripts/context_cost.py` breaks the "
    "figure down by source -- the briefing names the absolute path."
)


def context_budget_warning(cwd, payload):
    """Injected context over a ceiling the project asked for.

    Only where it asked. ADR-0066 settled that an unrequested limit on the
    briefing is wrong, and nothing about changing the unit changes that
    argument -- a big project's context is legitimately big.

    The number is the one SessionStart recorded after assembling the text, so
    this reports what was really sent rather than a reconstruction of it.
    """
    cap = L.context_max_tokens(payload)
    if cap is None:
        return None
    tokens = L.read_context_cost(cwd, payload)
    if tokens is None or tokens <= cap:
        return None
    if already_reported(cwd, "last-over-budget", str(tokens), payload):
        return None
    return BUDGET_MESSAGE.format(tokens=tokens, cap=cap)


def briefing_growth_warning(cwd, payload):
    """A briefing that only ever gains lines has stopped being a compaction.

    ADR-0066 removed the line cap, on the argument that a file *regenerated*
    from what is currently true does not grow with the calendar -- so its size
    tracks what is in flight rather than how long the project has run. That is
    right, and it is only true if the rewriting actually happens. Nothing
    checked that it did. The orphan guard watches lines LEAVING the briefing;
    no check watched a briefing that never loses one, which is the shape this
    repository's own file drifted into -- a bullet appended per defect found.

    ADR-0066 named this detection and deferred it for want of field data, on
    the grounds that it must not fire on a project legitimately expanding. The
    user reported the behaviour on 2026-12-15; that is the data. See ADR-0070.

    Compared against the session-start snapshot (ADR-0050) rather than git, so
    it works in a project with no history. Counted once per session, by
    session id rather than by turn, and reset the moment a session removes
    anything -- a project that compacts is never accumulating a streak.
    """
    sd = L.state_dir(cwd, payload)
    state = L.path_for("briefing", payload)
    old = L.read_briefing_snapshot(cwd, payload)
    session = str(payload.get("session_id") or "")
    if sd is None or old is None or not state.is_file() or not session:
        return None  # nothing to compare, or no way to tell sessions apart

    def meaningful(text):
        return {ln.strip() for ln in text.splitlines() if ln.strip()}

    before = meaningful(old)
    after = meaningful(state.read_text(encoding="utf-8-sig", errors="replace"))
    added, removed = after - before, before - after

    counter = sd / BRIEFING_GROWTH
    try:
        data = json.loads(counter.read_text(encoding="utf-8"))
    except Exception:
        data = {}
    runs = int(data.get("runs") or 0)

    if removed:
        # Something was taken out: this session compacted. Streak over.
        try:
            counter.write_text(json.dumps({"runs": 0, "session": session}),
                               encoding="utf-8")
        except OSError:
            pass
        return None
    if not added:
        return None  # untouched; neither growth nor compaction

    if data.get("session") != session:
        runs += 1
        try:
            counter.write_text(json.dumps({"runs": runs, "session": session}),
                               encoding="utf-8")
        except OSError:
            pass
    if runs < GROWTH_SESSIONS:
        return None
    return GROWTH_MESSAGE.format(
        rel=L.rel_path_or_default("briefing", payload), runs=runs)


SECRET_MESSAGE = """\
Secret-shaped text is in the ledger:

{rows}

A record is append-only, so this does not go away by editing the file: once
it is committed it is in history until the history is rewritten. Deal with it
now, while it is still only in the working tree -- take the value out of the
record, and rotate the credential, because it has been on disk.

To keep a file like this out of what the hooks read, add it to `never_read`
in `.ledger.json`."""


def secret_warning(cwd, files, payload):
    """Secret-shaped text written into a ledger file this session.

    The redactor cannot reach this. `new_record.py` scaffolds a title and the
    agent writes the body itself, so no hook sees a record's text on the way
    in -- only afterwards, on disk. This is that check, and the Stop hook is
    the last point before a commit. ADR-0073.

    Scoped to the files this session touched: scanning the whole ledger every
    turn would cost more each turn as the ledger grows, which is the shape of
    problem ADR-0071 was about.
    """
    if not files:
        return None
    root = L.project_dir(payload)
    hits = []
    for rel in files:
        if not L.is_ledger_path(rel, payload):
            continue
        path = root / rel
        try:
            if not path.is_file():
                continue
            text = path.read_text(encoding="utf-8-sig", errors="replace")
        except Exception:
            continue
        kinds = L.secret_kinds(text)
        if kinds:
            hits.append((str(rel), kinds))
    if not hits:
        return None
    if already_reported(cwd, "last-secrets", digest_of(
            [f"{r}:{','.join(k)}" for r, k in sorted(hits)]), payload):
        return None
    rows = "\n".join(f"  {rel} -- {', '.join(kinds)}" for rel, kinds in sorted(hits))
    return SECRET_MESSAGE.format(rows=rows)


def changed_files(cwd, payload=None):
    """What this session changed -- not everything the tree happens to be
    carrying.

    A path is this session's work if it was not already dirty at session
    start, or if its size or mtime has moved since. Without the baseline the
    gate listed every pre-existing untracked file as an unrecorded decision:
    a live session had it flag an editor settings file it had never written
    to, on a turn where the real decision had already been recorded. The only
    output was a false positive, and a reminder that cries wolf is one people
    learn to dismiss -- the failure REJ-0004 exists to avoid.

    With no baseline -- SessionStart never ran, or it ran against a different
    detection source -- every path is reported, as before. Over-reporting is
    the safe direction when the hook genuinely cannot tell.

    Detection no longer requires git: without it the project is walked and
    fingerprinted directly. Returns None only when nothing at all can be
    told, and the caller no longer goes quiet in that case.

    The mechanism moved to `_ledger.changed_this_session` when PreCompact
    needed the same answer (ADR-0077); this stays as the name the rest of
    this file reads by, and as the place the reasoning above is recorded.
    """
    return L.changed_this_session(cwd, payload)


def recorded_this_session(cwd, files, payload):
    """Did this session write a record anywhere -- including into a commit?

    Dirty ledger files are the obvious evidence and they are not the only
    evidence. `wrap-session` now tells the agent to commit, and committing
    empties the dirty set: a live session wrote a record, committed it, and
    was then told "nothing was written to the decision ledger" on the same
    turn. The gate was reading the absence of its own evidence as proof of
    the opposite.

    So commits made since the session's baseline count too.
    """
    if any(L.is_recording_path(f, payload) for f in files):
        return True
    base = L.read_session_baseline(cwd, payload) or {}
    return any(L.is_recording_path(p, payload)
               for p in L.committed_since(cwd, base.get("head")))


def already_reported(cwd, key, digest, payload=None):
    """Report once per distinct situation, not once per turn."""
    # The git directory where there is one -- in a worktree that is not
    # cwd/.git, which is a file there, so mkdir raised FileExistsError, the
    # marker was never written, and the de-duplication this function exists
    # for silently did nothing: the same reminder every single turn. Without
    # git it goes in the activity cache, so de-duplication works there too
    # rather than degrading in the one case where the reminders are new.
    sd = L.state_dir(cwd, payload)
    if sd is None:
        return False  # cannot remember; warn rather than go quiet
    marker = sd / f"ledger-{key}"
    try:
        if marker.is_file() and marker.read_text(encoding="utf-8").strip() == digest:
            return True
        marker.parent.mkdir(parents=True, exist_ok=True)
        marker.write_text(digest, encoding="utf-8")
    except Exception:
        pass  # the marker is an optimisation, not a requirement
    return False


def digest_of(items):
    return hashlib.sha256("\n".join(sorted(items)).encode()).hexdigest()[:16]


def orphan_warning(cwd, payload):
    """Content dropped from the state file with no copy anywhere else.

    Checked independently of the code-change nag below: editing the state file
    counts as touching the ledger, so the two must not suppress each other --
    the state file is exactly where silent loss happens.
    """
    try:
        orphans, _ = check_state.find_orphans(cwd, payload)
    except Exception:
        return None
    if not orphans:
        return None
    if already_reported(cwd, "last-orphans", digest_of(orphans), payload):
        return None
    listing = "\n".join(f"  {line}" for line in orphans[:15])
    if len(orphans) > 15:
        listing += f"\n  ...and {len(orphans) - 15} more"
    return ORPHAN_MESSAGE.format(state=L.rel_path_or_default("briefing", payload),
                                 orphans=listing,
                                 recovery=IN_GIT if L.is_git_repo(cwd) else NO_GIT,
                                 constraints=L.rel_path_or_default("constraints", payload),
                                 journey=L.rel_path_or_default("journey", payload))


FROZEN_MESSAGE = """\
A file frozen at the ledger handover was written to this session:

{files}

Frozen means the ledger took over what that file used to carry, and the file
stays as its author left it -- the historical copy, not a second place to
record things. Writing to it again puts two live systems on the same
knowledge, which is what the handover existed to end.

Put what you wrote there into the ledger instead ({changelog} if it is a
change, a record if it is a decision, {journey} if it is narrative), and put
the frozen file back as it was. If it genuinely has to be live again, say so
and move it out of `frozen` in .ledger.json deliberately.
"""


def frozen_warning(cwd, files, payload):
    """Something wrote to a file that was handed over and closed.

    Adoption used to leave files in an undefined state: not adopted, not
    absorbed, simply not mentioned again, while still being maintained by
    hand beside the ledger. Naming the state in `.ledger.json` is half the
    fix; noticing a write to one is the half that does not depend on anybody
    remembering (ADR-0003, ADR-0061).
    """
    if not files:
        return None
    hit = sorted(f for f in files if L.is_frozen_path(f, payload))
    if not hit:
        return None
    if already_reported(cwd, "last-frozen", digest_of(hit), payload):
        return None
    return FROZEN_MESSAGE.format(
        files="\n".join(f"  {f}" for f in hit[:10]),
        changelog=L.rel_path_or_default("changelog", payload),
        journey=L.rel_path_or_default("journey", payload))


ROUTING_MESSAGE = """\
Records are being routed away from the ledger by a standing instruction:

{lines}

That file is injected every turn and `.ledger.json` is not, so anything
written this session may have gone to the closed store rather than to the
ledger. This is not "nothing was recorded" -- decisions may well have been
written down, in the place the ledger stopped reading. Propose the exact edit
to the file above, or re-open that store deliberately. See ADR-0078.
"""


def routing_conflict_warning(cwd, payload):
    """Name the conflict instead of reporting generically that nothing landed.

    The generic nag invites dismissal in exactly this case, because decisions
    plainly *were* being recorded -- just somewhere the ledger declared
    closed. A reminder that describes the wrong symptom teaches the reader to
    distrust the reminder. See ADR-0078.

    Once per session: it is a condition of the repository, not of this turn,
    and nothing about it changes between turns.
    """
    hits = L.routing_conflicts(cwd, payload)
    if not hits:
        return None
    session = str(payload.get("session_id") or "no-session-id")
    if already_reported(cwd, "last-routing", session, payload):
        return None
    lines = "\n".join(f"  {h['file']}:{h['line']}  {h['text']}"
                      for h in hits[:6])
    return ROUTING_MESSAGE.format(lines=lines)


NO_PATHS_MESSAGE = """\
{names} declare{verb} no `paths:`.

That field is what makes the compaction manifest exact: a record that says
which files it governs is matched against them, and a record that does not can
only be guessed at from its own text. Add the globs it binds -- for example
`paths: [scripts/**, docs/schema.md]` -- while you still remember what the
decision was about. See ADR-0081.
"""

SPENT_MESSAGE = """\
These records govern paths that no longer exist in this repository:

{lines}

Either the code moved, in which case the record's `paths:` should follow it,
or the decision is spent, in which case say so in its status rather than
leaving a rule nobody can apply and nobody can see has stopped applying.
"""


def no_paths_warning(cwd, files, payload):
    """A record written this session that does not say what it governs.

    Checked only against records this session wrote, never the whole ledger:
    every existing record predates the field, and a gate that reported all of
    them at once would be a wall rather than a reminder on the first turn
    after an update. Backfilling the rest is takeover's job (ADR-0081).
    """
    if not files:
        return None
    missing = []
    for f in files:
        if not L.is_recording_path(f, payload):
            continue
        full = L.project_dir(payload) / f
        fm = L.frontmatter(full) or {}
        if not fm.get("id"):
            continue
        if not L.path_globs(fm):
            missing.append(fm["id"])
    if not missing:
        return None
    names = ", ".join(sorted(missing))
    return NO_PATHS_MESSAGE.format(
        names=names, verb="s" if len(missing) == 1 else "")


def spent_warning(cwd, payload):
    """Records whose declared paths match nothing. Once per session.

    A repository condition rather than a condition of this turn, and one the
    user can only act on deliberately, so it is said once and not repeated.
    """
    spent = L.spent_records(cwd, payload)
    if not spent:
        return None
    session = str(payload.get("session_id") or "no-session-id")
    if already_reported(cwd, "last-spent", session, payload):
        return None
    lines = "\n".join(f"  {rid}  ->  {', '.join(globs)}" for rid, globs in spent)
    return SPENT_MESSAGE.format(lines=lines)


def unrecorded_warning(cwd, files, payload):
    if files is None:
        return None  # detection unavailable; SessionStart has already said so
    # Three buckets, not two. The activity trail is a ledger path but not a
    # recording, so it belongs in neither: counting it as code would nag about
    # the plugin's own bookkeeping, and counting it as a recording silences the
    # nag on the first edit of every new project. It is simply ignored.
    ledger_touched = recorded_this_session(cwd, files, payload)
    code_touched = [f for f in files if not L.is_ledger_path(f, payload)]
    if not code_touched or ledger_touched:
        return None
    if already_reported(cwd, "last-nag", digest_of(code_touched), payload):
        return None
    listing = "\n".join(f"  {f}" for f in code_touched[:20])
    if len(code_touched) > 20:
        listing += f"\n  ...and {len(code_touched) - 20} more"
    return MESSAGE.format(changed=listing)


# The stores a session can record into, in the order the summary lists them.
STORES = (("decisions", "decisions"),
          ("rejections", "rejections"),
          ("change_requests", "change requests"),
          ("constraints", "constraints"),
          ("journey", "journey"))

SUMMARY_MESSAGE = """\
Recorded this session: {counts}

Check the zeros against what actually happened: an option tried and dropped is
a rejection, a change of direction is a change request, an environment rule
you discovered goes in constraints. Write any that happened. If they are
genuinely zero, ignore this.
"""


def store_summary_warning(cwd, files, payload):
    """A session that recorded one kind of thing and missed another.

    The gate above is binary -- recorded *anything* versus recorded *nothing*
    -- so it cannot see a session that recorded one kind of thing and missed
    another. That bites hardest in the projects `ledger-adopt` exists for: a
    reporter whose project had adopted its own DECISIONS.md wrote a decision
    most sessions, which kept the gate permanently satisfied, and over three
    days missed three rejections and an environment constraint in silence.
    Note the inversion -- the better kept the project's decision file, the
    more reliably the warning is suppressed.

    Fires only where the nag above is silent by construction -- code changed
    AND something was recorded -- so the two can never both appear, and once
    per session rather than once per distinct change set: this is a prompt to
    think, not a report of a specific file.

    Kept to two lines and a count on purpose. It fires on every productive
    session, which is exactly the frequency at which a long message becomes
    the noise REJ-0004 exists to avoid; the reasoning lives in ADR-0048, not
    in every session's context.
    """
    if files is None:
        return None
    if not any(not L.is_ledger_path(f, payload) for f in files):
        return None  # no code changed: nothing to have recorded about
    if not any(L.is_recording_path(f, payload) for f in files):
        return None  # nothing recorded at all: that is the nag's job

    counts = []
    for key, label in STORES:
        try:
            owned = L.path_for(key, payload).relative_to(
                L.project_dir(payload)).as_posix()
        except Exception:
            continue
        n = sum(1 for f in files
                if Path(f).as_posix() == owned
                or Path(f).as_posix().startswith(owned.rstrip("/") + "/"))
        counts.append(f"{label} {n}")

    if not counts:
        return None
    session = str(payload.get("session_id") or "no-session-id")
    if already_reported(cwd, "last-stores", session, payload):
        return None
    return SUMMARY_MESSAGE.format(counts=", ".join(counts))


def complete_the_trail(cwd, files, payload):
    """Record files that changed without a PostToolUse entry to explain them.

    The trail matches `Edit|Write|NotebookEdit`, so a file written by a
    heredoc, a `sed -i`, a build step or an external editor left no entry. In
    the permission modes that encourage the shell that is not under-recording
    but near-total blindness: a reporter's trail for a full day of substantial
    work held one line, the compaction checkpoint.

    Matching `Bash` too was rejected and stays rejected -- it would log every
    `ls` and still could not say which commands wrote anything (REJ-0003's
    reasoning). This takes the other direction the reporter proposed: ask the
    tree what changed, not the tool call. One line per file per day, written
    at Stop, so the trail is complete however the file was changed.
    """
    if not files:
        return
    code = [f for f in files if not L.is_ledger_path(f, payload)]
    if not code:
        return
    try:
        day = L.activity_dir(payload) / f"{L.today()}.md"
        seen = day.read_text(encoding="utf-8") if day.is_file() else ""
        for f in sorted(code)[:200]:
            if f"`{f}`" in seen:
                continue  # a tool call already explained this one
            L.append_line(day, f"- {L.now_iso()} changed `{f}`")
    except Exception:
        pass  # working notes: never worth failing a session over


NO_LEDGER_MESSAGE = """\
This project is switched on for decision-ledger but has no ledger, so nothing
this session decided has been recorded anywhere.

{notes}

Say so to the user before the session ends, and offer to set it up now. One
session's reasoning is small; two days of it is what this cost the last time
nobody said anything.
"""

NO_LEDGER_WITH_NOTES = ("It already keeps its own notes ({names}), so the way "
                        "in is the `ledger-adopt` skill: it maps the ledger "
                        "onto them and writes nothing until the mapping is "
                        "approved.")
NO_LEDGER_FRESH = ("Ask for the `decision-ledger` skill and it will create "
                   "the ledger and write the first record.")


def _said_this_session(payload, key):
    """Once per session, remembered outside the project.

    The usual marker lives in the state directory, and there is no ledger
    here to hold one -- `activity_dir` would create the very directory this
    situation is about. The plugin's own data directory has no such problem.
    Nowhere to remember means saying it anyway, for REJ-0009's reason.
    """
    data = os.environ.get("CLAUDE_PLUGIN_DATA")
    session = str(payload.get("session_id") or "")
    if not data or not session:
        return False
    try:
        import hashlib
        name = hashlib.sha256(
            f"{key}:{session}".encode("utf-8")).hexdigest()[:16]
        stamp = Path(data) / "said-this-session" / name
        if stamp.exists():
            return True
        stamp.parent.mkdir(parents=True, exist_ok=True)
        stamp.write_text(L.now_iso(), encoding="utf-8")
    except Exception:
        return False
    return False


def no_ledger_warning(payload):
    """The gate used to switch itself off exactly where it was needed.

    `if not ledger_exists(payload): return` made every protection in the
    plugin conditional on the ledger existing, so a failure to create one
    removed all of them at once and left nothing that could notice (D5).
    In a project that asked for the ledger by name, a turn that ends with
    the reasoning unrecorded is the thing this hook exists to catch --
    whether the reason is that nobody wrote a record or that there is
    nowhere to write one.

    Only where the project asked. Account-wide installs stay silent here:
    SessionStart has already said its piece once, and a reminder at the end
    of every turn in a repository the user never named is the noise REJ-0004
    exists to avoid.
    """
    cwd = L.project_dir(payload)
    if not L.project_scope_enabled(cwd):
        return
    if _said_this_session(payload, "no-ledger"):
        return
    notes = L.own_notes(cwd)
    L.emit_context("Stop", NO_LEDGER_MESSAGE.format(
        notes=(NO_LEDGER_WITH_NOTES.format(names=", ".join(notes["names"][:5]))
               if notes["names"] else NO_LEDGER_FRESH)))


def body():
    payload = L.read_hook_input()
    if payload.get("stop_hook_active"):
        return  # already continuing once; never loop
    if not L.ledger_exists(payload):
        return no_ledger_warning(payload)

    cwd = L.project_dir(payload)
    files = changed_files(cwd, payload)

    # `files is None` means detection failed outright, which no longer silences
    # the rest of this hook. It used to: every warning was computed after an
    # early return, so in a project without git the orphan guard on the
    # briefing was off -- the only mutable file in the ledger, in the one
    # environment with no git history to recover it from, with no notice to
    # the user that anything had been switched off. See ADR-0047. The two
    # warnings that read the ledger rather than the tree work regardless, so
    # they now run first and unconditionally.
    warnings = [w for w in (orphan_warning(cwd, payload),
                            missing_briefing_warning(cwd, payload),
                            briefing_length_warning(cwd, payload),
                            briefing_growth_warning(cwd, payload),
                            context_budget_warning(cwd, payload),
                            reversal_warning(cwd, payload),
                            routing_conflict_warning(cwd, payload),
                            spent_warning(cwd, payload),
                            no_paths_warning(cwd, files, payload),
                            secret_warning(cwd, files, payload),
                            frozen_warning(cwd, files, payload),
                            unrecorded_warning(cwd, files, payload),
                            store_summary_warning(cwd, files, payload)) if w]

    # After the warnings are computed from `files`, never before: this writes
    # into the activity folder, and the folder is deliberately not evidence of
    # anything being recorded (ADR-0028).
    complete_the_trail(cwd, files, payload)
    if not warnings:
        return
    text = "\n\n".join(warnings)

    if os.environ.get("LEDGER_STRICT") == "1":
        print(json.dumps({"decision": "block", "reason": text}))
    else:
        L.emit_context("Stop", text)


L.guard(body)
