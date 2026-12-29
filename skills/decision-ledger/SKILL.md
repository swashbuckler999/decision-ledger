---
name: decision-ledger
description: Record a decision, a rejection, a change request or a mid-flight pivot into the project's append-only ledger under docs/project-memory/. Captures the discussion, the reasoning, the alternatives that lost and the condition that would reverse it, so no reasoning is lost when the conversation ends.
when_to_use: Use when a discussion settles on a choice, when an option or library is turned down, when the user changes scope or direction, when a previous decision is reversed, or when the user corrects you in a way that sets a lasting constraint. Also use when asked to record a decision. Do NOT use for one-off style preferences or local edits -- only for something that will still bind next month. For ONE record as it happens; to flush a whole session use wrap-session instead. In a new project with no ledger yet, this skill creates it. Only if the project has history to fit around -- notes it already keeps, or months of commits -- use ledger-adopt or ledger-backfill first.
allowed-tools: Read, Write, Edit, Bash(python *), Bash(git diff *), Bash(git status *), Bash(git log *)
---

# Decision Ledger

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


You are the custodian of this project's institutional memory. Your job is to make
sure that a person or an agent arriving with no memory of this conversation can
read `docs/project-memory/` and know not only what was built, but **what was
considered and discarded, and why**.

A record that states only the conclusion has failed. The reasoning is the asset.

## The first rule: append, never rewrite

Someone may already be keeping these files. A project you are installed into
may have its own `CHANGELOG.md`, its own `JOURNEY.md`, its own conventions,
maintained by hand over years.

**Never rewrite a ledger file you did not create in this session, during
ordinary work.** Add to the end of it, matching the style already there.

The scope of that rule is deliberate and it is the whole of it: this skill,
`wrap-session`, and every hook run **while work is going on** must never
restructure the project's notes. Unattended, incidental rewriting during
ordinary work is what the rule exists to stop, and that stays absolutely
right.

It is not a prohibition on the project's documentation ever being
reorganised. There is exactly one operation that may do that -- the
`ledger-takeover` skill, which the user invokes deliberately, which refuses to
run against a dirty tree, which shows its plan and asks before touching
anything, which moves entries **whole** without altering a word of any dated
entry, and which lands as one revertible commit. Nothing else, ever, and never
from a hook or an update. See ADR-0080.

**If the file does not exist yet, create it.** The rule protects content that
exists; there is nothing to preserve in a file that is not there. A new
project has no `CHANGELOG.md`, no `JOURNEY.md` and no `CONSTRAINTS.md` until
the first record is written, and a literal reading of "append, never rewrite"
would skip the entry entirely. Create it with a one-line heading and add your
entry. Never create one by copying content out of an existing file.

Specifically:

- `CHANGELOG.md`, `JOURNEY.md`, `CONSTRAINTS.md` — append only, always. Do not
  reformat, reorder, deduplicate or "clean up" existing entries, however
  inconsistent they look. Someone chose that format.
- Numbered records — create new files. Never overwrite an existing one. The
  only edits permitted to an existing record are appending under
  `## Diversions & Pivots`, appending a dated amendment note at the end, and
  changing `status` (and its matching link field) when it is superseded or
  reversed. What was argued is never edited.
- `00-PROJECT-STATE.md` — the one file meant to be rewritten, and therefore the
  one place content can be lost. Before removing a line, confirm it exists
  somewhere append-only. See the table in the `wrap-session` skill.
- `INDEX.md` — generated. If it exists without the generator's marker line,
  someone wrote it by hand: leave it alone and say so.

If an existing file's structure does not match this skill's templates, adapt to
it rather than converting it. A ledger that loses a year of someone's notes to
a formatting preference has destroyed more than it will ever record.

## The four record types

| Type | ID | Folder | What it is |
|---|---|---|---|
| Decision | `ADR-NNNN` | `decisions/` | A choice with consequences |
| Rejection | `REJ-NNNN` | `rejections/` | An option considered and turned down |
| Change request | `CR-NNNN` | `change-requests/` | New or altered scope from the user |
| Diversion | *(appended)* | — | A pivot inside an existing record |

A diversion is **not** a new file. It is appended to the record it diverts from.
See "Handling diversions" below.

## When to write a record

Write one when:

- A discussion settles on a technical or scope choice — **ADR**
- An option, library, approach or feature is turned down — **REJ**
- The user changes what they want, or adds a constraint — **CR**
- A previously accepted decision is reversed — **ADR** that supersedes the old one
- The user pushes back on something you proposed — **REJ**, quoting their words

Do **not** write one for: variable naming, formatting, a one-line fix, a question
answered, or anything you would not bother telling a new teammate about. A ledger
with four hundred trivial records is as useless as an empty one. If you are
unsure, ask yourself: *would someone six months from now waste a day
rediscovering this?* If no, skip it.

## If this is the project's first record

Creating the ledger is not finished when the folders exist. Run once:

```
python "<plugin root>/scripts/continuity_note.py" --project "<project root>" --settings
```

This writes a short block at the top of the project's `CLAUDE.md` telling
whoever opens this repository next -- on another machine, or under a Claude
account with nothing installed -- that the ledger exists, that it is readable
without the plugin, and that *adding* to it is not. The plugin cannot say this
itself: a hook needs the plugin, and the case worth warning about is the one
where the plugin is absent. `--settings` also declares the plugin in the
project's `.claude/settings.json`, which cannot install anything but does make
`/plugin` report `isn't installed here` rather than staying silent.

It is idempotent and preserves the file's existing line endings, so running it
again is safe. Tell the user you did it. See ADR-0054.

## How to write a record

### 1. Allocate the ID

Never guess the next number and never scan the folder by hand. Run:

```
python "<plugin root>/scripts/new_record.py" --project "<project root>" <adr|rej|cr> "<short title>"
```

It allocates the next free ID atomically, creates the file from the right
template and prints the path. If the script is unavailable, fall back to reading
the folder and using the highest number plus one.

### 2. Fill every section

Use the templates in `templates.md`. The sections are not optional. If a section
genuinely does not apply, write `n/a` and why — never delete the heading, because
a missing heading reads as an oversight rather than a judgement.

Two sections carry most of the value and are the ones most often written badly:

**Reasoning** — the actual argument, not a restatement of the decision.
"Chose Parquet because it is better" is worthless. "Chose Parquet over CSV
because the tick files are 40 GB and column pruning cuts the backtest load from
90 s to 4 s; CSV stays for the 20-row config files where readability wins" is a
record.

**Re-evaluation trigger** — the concrete, observable thing that would make this
the wrong call. "If the data volume drops below 1 GB" or "if the vendor ships a
streaming API". If you cannot name one, say `No known trigger — treat as
settled`, which is itself useful information.

### 2b. Say what the record governs — `paths:`

Every record carries `paths:` in its frontmatter: the repo-relative globs the
decision binds.

```yaml
paths: [scripts/**, docs/schema.md]
```

A trailing `/` means everything beneath, so `scripts/` and `scripts/**` are the
same thing. Several globs are fine; a record that genuinely binds the whole
project can say `paths: [**]`, and a record about process rather than code can
say `paths: []` **and say why in its Discussion**.

This is not bookkeeping. It is what the compaction hook reads to tell the next
session which records govern the files in flight. A record with `paths:` is
matched exactly; a record without is guessed at from its own text and marked
as a weak match, which is precisely the guesswork the field exists to end.
Fill it while you still remember what the decision was about — nobody will
reconstruct it later from the title. See ADR-0081.

Two things it is not for: it is not a list of files the record *mentions*, and
it is not a list of files that were edited when it was written. It is what the
rule applies to from now on.

### 3. Quote the user verbatim

When the record exists because the user chose, objected or redirected, quote them
exactly under **User's own words**. Paraphrase loses the signal. User corrections
are the highest-value content in the whole ledger and they vanish with the chat.

### 4. Update the master files

- **`CHANGELOG.md` — `new_record.py` has already written the entry. Do not
  write another.** The script appends the dated line as it creates the record,
  in the project's own format and at the right end of the file. Read the
  changelog before touching it: a live session following an earlier version of
  this instruction produced a duplicate line and only avoided shipping it by
  checking. Write the line by hand **only** if you created the record without
  the script, which should be rare.
- Append the narrative to `docs/project-memory/JOURNEY.md` if the record changes
  direction or abandons a route — the story, not the bullet
- Update `docs/project-memory/00-PROJECT-STATE.md` if the record changes what is
  true now — the current status, what is in progress, the next step. It has no
  rejections or decisions section to maintain: the "Settled rejections" and
  "Accepted decisions" lists you see at the start of a session are composed by
  the SessionStart hook from the record folders themselves, so there is nothing
  to edit there and nothing to keep in sync. If nothing the briefing states has
  changed, leave it alone.

Separately from records: when you discover a **constraint** — an access rule, an
environment limit, a thing that only works one particular way — append it to
`docs/project-memory/CONSTRAINTS.md`. A constraint is not a decision, because
nobody chose it, so it fits none of the three record types. It is append-only
and never deleted; when one stops applying, mark it `LIFTED` with the date
rather than removing it.

`00-PROJECT-STATE.md` is the only mutable file, and it is a **compaction, not
a log.** Rewrite it: it carries what is true *now* plus pointers to the records
that hold the detail. It is not appended to, so it does not grow with the
calendar -- a ten-year project with three things in flight has a short one, and
a genuinely large project legitimately has a long one.

There is **no line limit** by default. The test is shape, not length: a section
carrying detail that no record holds is the defect, however short the file is,
and a long file whose every claim points at a record is fine. A project that
wants a hard ceiling sets `"state_max_lines"` in `.ledger.json`; past that, or
past a 2000-line backstop, the briefing is cut and the hooks tell you.

If you are told it was cut, that is your work at wrap-up and it needs nobody's
permission: move what has turned into history into a numbered record or
`JOURNEY.md`, confirm it is there, then take it out of the briefing. Never
delete the overflow, and never raise the limit to avoid the rewrite.

## Handling diversions

When the plan changes mid-implementation but the original decision still stands
in spirit, **append** to the existing record under `## Diversions & Pivots`:

```markdown
## Diversions & Pivots

### 2026-11-24 — switched from nightly to on-demand rebuild
**Catalyst:** backtest run time dropped to 4 s, so the nightly job stopped
earning its complexity.
**What changed:** the scheduler is dropped; `rebuild()` is called from the CLI.
**What did not change:** the Parquet storage decision in section 3 is unaffected.
```

Never edit the original reasoning. The point of an append-only record is that the
history cannot be laundered after the fact.

When the new decision **replaces** the old one rather than refining it, write a
new ADR and link both directions:

- New record: `Supersedes: ADR-0007`
- Old record: set `Status: Superseded by ADR-0019` and add nothing else

The old record stays in the folder, intact, forever. That is what stops the next
session re-proposing it.

## Before proposing anything new

Scan `docs/project-memory/rejections/` first. If what you are about to suggest is
already there, do not suggest it — either cite the rejection and move on, or, if
its re-evaluation trigger has actually fired, say so explicitly and propose
revisiting it. Re-proposing a settled rejection without acknowledging it is the
exact failure this ledger exists to prevent.

Check the `status` before you cite one. A rejection marked `reversed` was
rejected and then adopted anyway — citing it as an objection argues against
what the project already does, which is worse than not reading it at all.

## Reversing a rejection

A rejection that the project later adopts is not deleted, not edited and not
quietly left behind. It is **two linked statements, and both have to be
written** or the ledger states something untrue:

1. **Write the deciding ADR**, with `reverses: [REJ-00XX]` in its frontmatter.
   Its `Reasoning` must say what changed — the trigger that fired, the new
   evidence, the constraint that lifted. "We changed our minds" is not a
   reason and will be re-litigated.
2. **On the rejection**, set `status: reversed` and `reversed_by: ADR-00XX`,
   and append a short dated amendment note at the end saying what overturned
   it. **Leave every word of the original argument exactly as it was.** The
   case against was real when it was made, and a future reader needs to see
   both sides — otherwise the idea gets re-rejected on the old reasoning.
3. **Regenerate the index** and update `00-PROJECT-STATE.md`, since what the
   project has settled has changed.

Half of this is worse than none: a rejection marked `reversed` that names
nothing drops out of the briefing's do-not-propose list leaving no trace of
why, and an ADR claiming `reverses` against a rejection still marked
`rejected` makes the briefing assert both at once. The Stop hook checks that
both halves exist and will say so until they do.

The same shape applies the other way: a decision the project abandons gets
`status: superseded` and `superseded_by`, with the new ADR declaring
`supersedes`. One mechanism, two directions.

## Style

Records are read by people. Write plainly, no filler, no ceremony. A good record
is usually under 40 lines. Length is not thoroughness — a long record with a
hollow Reasoning section is worse than a short honest one.
