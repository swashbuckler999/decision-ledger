---
name: ledger-adopt
description: Set up the decision ledger in a project that already keeps its own notes. Finds existing changelogs, status files and decision records, proposes a mapping onto them, and writes .ledger.json only after you approve it. Never moves, reformats or overwrites anything.
when_to_use: Use when setting up the ledger in a project that ALREADY KEEPS NOTES -- a CHANGELOG, STATUS, DECISIONS or docs/adr it maintains by hand -- or when the user asks to adopt or retrofit it. If the project keeps no notes at all but has months of commits, use ledger-backfill instead; if it has both, run this one first and backfill after.
allowed-tools: Read, Write, Glob, Grep, Bash(python *), Bash(git log *), Bash(git status *)
---

# Adopt the ledger into an existing project

> **Running a script from a skill.** `scripts/` is in the *plugin*, not in
> the user's project, so a bare `scripts/...` path resolves against their
> repository and finds nothing. `$CLAUDE_PLUGIN_ROOT` does not help either:
> the harness substitutes it for hook commands, but it is **empty** in a tool
> shell, and in Git Bash the empty expansion silently becomes a path under the
> Git install.
>
> Two reliable anchors, in order of preference:
>
> 1. The **absolute paths in the project-memory context block** injected at the
>    start of the session, under "Running the ledger scripts". Prefer these.
> 2. If that block is absent -- which it is in a project with no ledger yet --
>    the plugin root is **two levels up from this skill's base directory**, the
>    absolute path given at the top of this file. `scripts/` and `skills/` are
>    siblings there.
>
> Always pass `--project "<absolute project root>"`. The scripts otherwise fall
> back to the working directory, which the harness can change mid-session, and
> the ledger would be written somewhere else without any error.


A project that has kept notes for years has more to lose than one starting
fresh, and it is also the project where this is worth the most. Your job is to
fit the ledger around what exists, not to replace it.

**Nothing is moved, renamed, reformatted or rewritten by this skill. Ever.**
Its output is one new config file and some new directories. If you find
yourself about to restructure someone's changelog, stop — that is the
`ledger-takeover` skill, which the user invokes deliberately, and it is not
part of adoption.

## 1. Run the scanner. Do not do this by eye.

```
python "<plugin root>/scripts/scan_project.py" --propose <project path>
```

It prints a draft `.ledger.json` on stdout and review notes on stderr. It is
read-only — it never writes to the project it scans.

This step is mechanical on purpose. Establishing a changelog's order and entry
format decides where every future entry lands, in a file that may hold years
of work, and it is a deterministic property of the file rather than a
judgement. The scanner reads it the same way every time; prose does not. See
ADR-0012.

It uses three signals in order of authority: an order the file **declares** in
words, the **position** of its newest and oldest dates, and finally **git
history** — whether added lines land near the top or the bottom. In the corpus
behind this design, git history was the only thing that settled 7 of 26 files.

What it cannot settle, it marks `unconfirmed` and you must ask about. Do not
quietly accept the default in that case: that is the one place a wrong answer
puts entries where nobody will look.

For reference, the shapes this was built against are in `docs/corpus-survey.md`.

## 1b. What the scanner looks for

At the project root and one level into `docs/`:

| Looking for | Typical names |
|---|---|
| Changelog | `CHANGELOG*`, `CHANGES*`, `HISTORY*`, `RELEASES*` |
| Status / state | `STATUS*`, `STATE*`, `CURRENT*`, `PROJECT-STATE*` |
| Narrative | `JOURNEY*`, `DIARY*`, `LOG*`, `NOTES*` |
| Decisions | `DECISIONS*`, `docs/adr/`, `docs/decisions/`, `ADR-*.md` |
| Rejections | `REJECT*`, `NOT-DOING*`, `declined/` |
| Constraints | `CONSTRAINTS*`, `GOTCHAS*`, `ENVIRONMENT*` |
| Other memory | `.ai/`, `docs/memory/`, `docs/project-memory/` |

Record each one's **size and shape**, not just its name. A 300 KB changelog
and a 10-line stub need different treatment, and the shape decides the mapping
in step 2.

## 2. Put every file it found into exactly one of three states

Not two. `adopted` on its own describes one outcome and silently implies a
second that nobody chose: a file it does not name is left live, still written
by hand, beside a ledger that now holds the same kind of thing. That is two
maintainers for one body of knowledge, which is the thing this whole skill
exists to prevent. It happened in a real adoption and went unnoticed for a
day — see ADR-0061.

| State | Meaning | What happens to it afterwards |
|---|---|---|
| `adopted` | fills a ledger role nothing else fills | the ledger appends to it, in the file's own style |
| `backfilled` | holds content the ledger needs, in the wrong shape | read into records by `ledger-backfill`, then frozen |
| `frozen` | the ledger already fills its role with something else | never written to again; kept as the historical copy |

> **The deciding rule.** A file is **adopted** when it fills a ledger role
> that is otherwise empty. A file is **frozen** when the ledger already fills
> that role with something else. No case-by-case judgement is needed, and no
> file can be left out, because every file either fills an empty role or does
> not.

**You may not report the adoption finished while any discovered file is in
none of the three.** The scanner lists those under `unclassified`. Ask about
each one and write the answer into the config; an adoption that cannot
classify a file asks, it does not finish.

Three rules that hold in every case:

- **A frozen file is not modified.** No banner inside it saying it is frozen.
  The handover's promise is that the historical copy stays exactly as its
  author wrote it. The redirect goes in the briefing and in the README's
  reading order instead.
- **Nothing is moved, renamed or rewritten**, in any of the three states.
- **Freezing creates no new file.** Nothing becomes homeless: the content is
  already housed, which is precisely why the file fills no empty role.

**Adoptable — map onto the existing file, append in its style**

- `changelog` — append new record lines in whatever format is already used.
  Match their date style, their heading level, their bullet character.
- `journey` — same.
- `constraints` — same, if one exists.
- `decisions` / `rejections` / `change_requests` — if the project already has a
  decisions directory, point at it and continue its numbering. Do not
  renumber anything.

**Not adoptable — the ledger owns these**

- `briefing` — always a new file, even when `STATUS.md` exists.

  This is the part people get wrong, so be explicit about why. The briefing is
  injected into every session and is rewritten as
  state changes. A maintained `STATUS.md` is often a status *log* — tens or
  hundreds of kilobytes, append-only in practice, valuable precisely because
  it is long. Mapping the briefing onto it would inject the whole log
  into every session, probably mid-sentence, and invite rewriting a file
  nobody wanted rewritten.

  **So the status file is `frozen`, not "left alone".** Those are different
  things, and the difference is the defect in ADR-0061: "cannot be the
  briefing" was carried through as "stays exactly as it is", and the file
  went on being written by hand beside the ledger. Look at what a status
  entry actually holds — Done, Open, waiting on, next, a quote — and it is a
  snapshot of the briefing with a date on it. Every one of those jobs already
  has a home:

  | What a status entry held | Where it belongs now |
  |---|---|
  | Done — what was built or run | the changelog |
  | Open, waiting on — right now | the briefing, rewritten each time |
  | Why it shifted, what was dropped, the user's words | the journey |

  It fills no empty role, so by the deciding rule it is frozen: kept exactly
  as it is, never written to again, and linked from the briefing as the
  historical record.

- `index` — generated; never point it at a hand-written index.

## 2b. Never close a store you cannot redirect

Before any file is marked `frozen` or `backfilled`, check what the project's
own instructions say about it. The scanner does this for you and reports
`ROUTING CONFLICT` with the file and line; it also writes a
`routing_conflicts` key into the proposed config.

This is not a formality. A project's `CLAUDE.md` is injected into **every
turn** and is the user's own standing instruction. `.ledger.json` is a config
file read by no runtime code. Close a store the instructions still point at
and the instruction wins: a real project adopted correctly, had its decisions
log closed, and then received **nothing for three weeks** while decisions
landed in the closed file daily — index resolving, hooks firing, briefing
present, every surface reporting healthy. See ADR-0078.

So where the scanner reports a conflict, do one of exactly two things, and say
which in the plan:

1. **Redirect it.** Show the user the precise edit to their instruction file —
   the current line, and the line that replaces it, pointing at the ledger's
   own path — and let them approve it. Do not edit an instruction file without
   approval; it is theirs, and in most projects it is the most carefully
   maintained file they have.
2. **Leave it open.** Adopt that store read-only: do not close it, and record
   in the plan that it stays live. A store the ledger reads but does not write
   is honest. A store the ledger declares closed while the project keeps
   writing to it is a silent failure.

Never a third thing, and never silently. If the user approves neither, the
adoption is not finished — say so rather than writing the config.

## 3. Say the whole plan out loud, then wait

Show the user a table with one row per **file**, not per ledger key: the file,
the state it will end in, and who writes it afterwards. Spell out what a
handover means before they agree to it — adopted files keep being written, in
their own style; backfilled files are read into records and then closed;
frozen files are kept exactly as they are, as the historical copy. Nothing is
moved, rewritten or deleted in any case, and the ledger is the only thing
maintaining the project's memory afterwards.

| File | State | Who writes it now |
|---|---|---|
| `CHANGELOG.md` | adopted | the ledger, in the file's own style |
| `docs/JOURNEY.md` | adopted | the ledger, dated, append-only |
| `DECISIONS.md` | backfilled, then frozen | nobody — its content moves into records |
| `STATUS.md` | frozen | nobody — kept as written |
| `docs/project-memory/00-PROJECT-STATE.md` | new briefing | the ledger, rewritten as state changes |

Call out anything surprising, especially a large status file being frozen
rather than adopted, and anything the scanner listed as `unclassified`.

**Do not write the config until they agree.** This is the step where a wrong
guess silently attaches the ledger to the wrong file.

## 4. Write the config

`.ledger.json` at the project root. Paths are relative to the project root.
Include only the keys that differ from the defaults, plus `adopted`:

```json
{
  "version": 1,
  "paths": {
    "briefing": "docs/project-memory/00-BRIEFING.md",
    "changelog": "CHANGELOG.md",
    "decisions": "docs/adr"
  },
  "adopted": ["changelog", "decisions"],
  "backfilled": ["DECISIONS.md"],
  "frozen": ["STATUS.md"],
  "notes": "STATUS.md (98 KB) is a status log, frozen at the handover - ADR-0061."
}
```

`adopted` lists ledger **roles** whose file belongs to someone else and must
only ever be appended to. `backfilled` and `frozen` list **paths**, because
they are statements about files rather than about roles.

Every file the scanner discovered appears in exactly one of the three. If the
proposal came back with an `unclassified` key, that key must be gone — its
entries resolved into one of the other three — before the config is written.
The Stop hook warns when a session writes to anything in `frozen`, so a file
that silently goes live again is noticed rather than discovered months later.

### Match the changelog's order and format

Check both before writing the config, because getting either wrong puts entries
somewhere nobody will look:

- **Order.** Read the first and last dated entries. If the first is the most
  recent, the file is newest-first and needs
  `"changelog_order": "newest-first"` — otherwise every entry is filed under
  the oldest heading at the bottom.
- **Format.** Copy the shape already used. If entries are headed sections, set
  a matching multi-line template, for example
  `"changelog_entry": "## {date} - {id} {title}

Recorded in `{path}`.
"`.
  If they are bullets, leave the default.

A malformed config is ignored rather than fatal, so validate it after writing:

```
python "<plugin root>/scripts/build_index.py" --project "<project root>"
```

If that resolves to the paths you intended, the config parsed.

## 5. Create only what is missing

Make the directories for any record type the project lacks, and write the
briefing. Do not create a changelog, journey or constraints file that is being
adopted — the existing one is the file.

## 5b. Leave a note for the next account

```
python "<plugin root>/scripts/continuity_note.py" --project "<project root>" --settings
```

An adopted project already has collaborators, which is exactly the case this
covers: the next person may open it on another machine with nothing installed,
and the ledger would go stale while still looking current. The note goes at the
top of `CLAUDE.md`, is idempotent, and keeps the file's line endings. See
ADR-0054.

## 6. Seed the briefing honestly

Draft it from the project's own documents first, and only then from the code.
Mark anything inferred as inferred. A briefing that presents guesses as settled
fact is worse than no briefing, because the next session acts on it.

Give it a **"Where new work is recorded"** section, one line per role, naming
the file. Without it the next session has to guess which of two plausible
files to write to, and guessing wrong is how a frozen file comes back to
life:

```markdown
## Where new work is recorded

- Changes            -> CHANGELOG.md (adopted; the ledger appends here)
- Decisions          -> docs/project-memory/decisions/
- Rejections         -> docs/project-memory/rejections/
- Narrative, pivots  -> docs/JOURNEY.md (adopted)
- Current state      -> this file

Frozen at the handover on 2026-12-12, kept as written and no longer updated:
STATUS.md (the status log up to that date), DECISIONS.md (its content is in
ADR-0002..0009).
```

Say what you did not absorb, in the same place:

```markdown
Full history: CHANGELOG.md (369 KB, maintained by hand since 2026-03).
```

## 7. Tell the user what is not covered

Say plainly:

- Which existing files are now adopted, and that they will only be appended to
- Which are frozen, that they are kept exactly as written, and where the
  content they used to carry is recorded from now on
- Which are waiting on `ledger-backfill` to be read into records before they
  are frozen — until that runs they are neither, and the handover is not done
- That no existing content was read into records yet, so the rejections folder
  starts empty even though the project has surely rejected things before

Then hand over to **`ledger-backfill`**, which is the skill for exactly that.
Adoption maps the ledger onto the files a project keeps; it does not read the
project's past into records, and a project that has been worked on for months
has a past whether or not it wrote any of it down.

If the scanner reported `NOT greenfield`, this is not optional — run the
backfill before new work starts.
