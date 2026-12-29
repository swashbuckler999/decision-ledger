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
Four things cannot be recovered by reading this repository. Keep those, and
point at everything else.

1. LINKAGE -- which records govern the work in flight. A record's id is a
   pointer, never a retelling.
{linkage}
2. LIVE TASK STATE -- what is half-done, what is uncommitted, which command
   failed, what the next step was going to be. This belongs in no record and
   is lost completely if this summary drops it.
3. REASONING NOT YET RECORDED, in full, and ONLY from since the last
   compaction:
   - every choice made and the argument that produced it, not the conclusion
     alone
   - every option considered and discarded, and the reason it lost
   - every point where the user objected, corrected course, or changed scope
   - constraints discovered, and assumptions still unverified
   Mark each of these UNRECORDED. That label is the next session's first task.
4. NEGATIVE RESULTS from this session -- what was tried and failed. Usually
   not a decision, so usually not ledger material, and expensive to
   rediscover.

Reasoning already written into docs/project-memory/ is carried as its record
id and nothing else. Do not quote it, summarise it, or restate its argument.
The record is the copy; this summary is not a second one. An id costs a few
tokens and the argument behind it costs hundreds, and whoever reads this
summary can open the file.

Anything older than the last compaction is either on disk, and therefore a
pointer, or it was lost before this hook could reach it. Do not carry forward
the lists a previous summary built: re-earn every item from this stretch of
the session alone. Lists that only grow are how this summary comes to cost
more than the conversation it replaces.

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


MANIFEST_CAP = 12
GENERIC_NAMES = {"readme.md", "index.md", "main.py", "__init__.py", "setup.py",
                 "index.js", "index.ts", "test.py", "makefile", "dockerfile"}


def _subjects(files, payload):
    """The names worth matching records against, from this session's files.

    Full posix paths and their basenames, minus names so generic that every
    record in the project would match one. A manifest that lists everything
    says nothing, and costs tokens to say it.
    """
    out = set()
    for f in files:
        rel = Path(f).as_posix()
        if L.is_ledger_path(f, payload):
            continue  # the ledger's own files are not the work in flight
        out.add(rel.lower())
        base = Path(f).name.lower()
        if base and base not in GENERIC_NAMES and len(base) > 4:
            out.add(base)
    return out


def _rank(fm):
    """Sort key for a manifest row: most specific scope first, then newest.

    Specificity is measured as the glob's wildcard count, so `scripts/a.py`
    precedes `scripts/**` precedes `**`. A record with no declared scope sorts
    last within its own group, which is where a guess belongs. See ADR-0082.
    """
    globs = L.path_globs(fm) or []
    stars = min((g.count("*") for g in globs), default=9)
    date = str(fm.get("date") or "")
    return (stars, _invert_date(date))


def _invert_date(date):
    """Newest first, without reversing the whole tuple."""
    try:
        return tuple(-int(x) for x in date.split("-")[:3])
    except Exception:
        return (0, 0, 0)


def _suspect_only(suspect):
    """Nothing matched, but a record's own text names a file in flight.

    Said even when there is no manifest at all: the whole point is that a
    mistyped glob must not be able to produce silence. See ADR-0082.
    """
    if not suspect:
        return ""
    return ("Records in force for the work in flight:\n"
            "  none could be matched. These name a file in flight but their "
            "`paths:`\n  exclude it, so one of them may be mis-declared: "
            + ", ".join(sorted(suspect)[:6]) + "\n")


def linkage_manifest(payload, files):
    """The records that govern the files this session touched, computed.

    The highest value-per-token item a summary can carry, and the one the
    brief used to ask the model to remember: a project with sixty decisions
    does not need their content in context, it needs to know that the file
    being edited right now is constrained by ADR-0019 and REJ-0001. Computed
    from the records on disk against the paths the session touched, so it is
    accurate rather than recalled, bounded, and incapable of compounding
    across compactions. See ADR-0079.

    A record that declares `paths:` is matched exactly against the files the
    session touched. A record that does not is matched the only way left --
    its tags and the text of its body -- and is marked `?` in the output,
    because on the day this ships every project on earth has zero records
    carrying the field, and a manifest that required it would be useless on
    arrival and would read as broken rather than as incomplete. See ADR-0081.

    A manifest is only ever as good as the ledger behind it, so a ledger that
    has stopped receiving records says so here rather than printing a
    confident, well-formatted, out-of-date list (ADR-0078).

    Returns "" when there is nothing to say. Every failure is silent: a hook
    that cannot compute a manifest must still print the brief.
    """
    try:
        if not files:
            return ""
        subjects = _subjects(files, payload)
        if not subjects:
            return ""

        # Declared paths first, in their own right: a record that says what it
        # governs is not a guess and must not be mixed in with ones that are.
        changed = [str(f).replace("\\", "/") for f in files
                   if not L.is_ledger_path(f, payload)]
        strong, weak, suspect = [], [], []
        for kind in ("adr", "rej", "cr"):
            for p in L.records(kind, payload):
                fm = L.frontmatter(p) or {}
                if str(fm.get("status", "")).strip().lower() in ("reversed", "superseded"):
                    continue
                declared = L.governed_by_paths(fm, changed)
                rid = fm.get("id") or p.stem
                try:
                    text = p.read_text(encoding="utf-8", errors="replace").lower()
                except Exception:
                    text = ""
                named = any(s in text for s in subjects)
                if declared is True:
                    strong.append((_rank(fm), rid, L.title_of(p)))
                elif declared is False:
                    # It said what it governs and this is not it -- but its own
                    # text names a file in flight. A glob is hand-typed and
                    # therefore fat-fingered; dropping the record silently is
                    # the one failure this manifest must not have. See
                    # ADR-0082.
                    if named:
                        suspect.append(rid)
                elif named:
                    weak.append((_rank(fm), rid, L.title_of(p)))
        if not strong and not weak:
            return _suspect_only(suspect)

        # Ordering is stated rather than incidental: declared matches before
        # text-matched ones, then the most specific scope, then the newest.
        # A cap that drops entries silently defeats the point of the manifest,
        # so the count is printed whenever it bites (ADR-0082).
        strong.sort()
        weak.sort()
        lines = [f"  {rid}  {title}" for _r, rid, title in strong[:MANIFEST_CAP]]
        room = MANIFEST_CAP - len(lines)
        if room > 0 and weak:
            lines += [f"  {rid}  {title}  ?" for _r, rid, title in weak[:room]]
        total = len(strong) + len(weak)
        if total > MANIFEST_CAP:
            lines.append(f"  (showing {MANIFEST_CAP} of {total}: declared scopes "
                         "first, then most specific, then newest -- the rest are "
                         "in INDEX.md)")
        out = ["Records in force for the work in flight:"] + lines
        if weak and room > 0:
            out.append("  ? = this record declares no `paths:`, so it was matched "
                       "on its text; treat it as a lead, not a fact "
                       "(`ledger-takeover` fills the field in)")
        if suspect:
            out.append("  possibly mis-declared, and excluded only by its own "
                       "`paths:`: " + ", ".join(sorted(suspect)[:6]))

        stale = L.staleness(L.project_dir(payload), payload)
        if stale and stale[0] >= 7:
            out.append(f"  (this ledger's newest record is {stale[0]} days old, so "
                       "this list may be out of date -- see the briefing)")
        return "\n".join(out) + "\n"
    except Exception:
        return ""


def unrecorded_hint(payload, files=None):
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
        if files is None:
            files = L.changed_this_session(L.project_dir(payload), payload)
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

    # The computed manifest first, then the brief that refers to it, then what
    # this session did and did not record, then the instruction that acts on
    # it. The manifest leads because it is the part that is true rather than
    # remembered, and the brief's first item points at it.
    files = L.changed_this_session(L.project_dir(payload), payload) or []
    manifest = linkage_manifest(payload, files)
    linkage = ("   Computed above from the files this session touched; add\n"
               "   any it missed, by id alone." if manifest else
               "   None could be computed from the ledger, so name them\n"
               "   yourself, by id alone.")
    pieces = [manifest,
              INSTRUCTIONS.format(linkage=linkage),
              unrecorded_hint(payload, files),
              FLUSH_FIRST]
    print("\n".join(p.strip("\n") for p in pieces if p) + "\n")

    if not L.ledger_exists(payload):
        return

    trigger = payload.get("trigger", "unknown")
    log = L.activity_dir(payload) / f"{L.today()}.md"
    L.append_line(log, f"- {L.now_iso()} **compaction checkpoint** (trigger: {trigger})")


L.guard(body)
