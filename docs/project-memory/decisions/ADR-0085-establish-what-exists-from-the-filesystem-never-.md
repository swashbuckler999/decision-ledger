---
id: ADR-0085
type: decision
title: Establish what exists from the filesystem, never from a note
date: 2026-12-30
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0080, ADR-0081, ADR-0078, ADR-0061, REJ-0016, REJ-0018]
tags: [takeover, external-review, data-loss, cli, schema]
paths: [scripts/validate_paths.py, scripts/_ledger.py, scripts/scan_project.py, scripts/build_index.py, skills/ledger-takeover/**, skills/ledger-adopt/**]
---

# ADR-0085: Establish what exists from the filesystem, never from a note

## Discussion

`ledger-takeover` shipped in 0.4.0 and was run end to end against a real
drifted project: adopted about five weeks earlier, 25 records, roughly 170
commits of drift. The drift was diagnosed correctly and the records came
through intact. Four defects got in the way, and one of them broke the
guarantee the operation exists to make.

**The serious one.** `.ledger.json` carries a `notes` field. It is free text,
written by whoever adopted the ledger, validated by nothing, and **read by no
runtime code** -- an asymmetry already noted when the compaction work was done
and never acted on. In the observed project the notes asserted that a
particular file did not exist. It did: committed five weeks earlier, declaring
itself append-only. The survey trusted the note and the run wrote a fresh
version over it.

Worse than the overwrite is what happened beside it. The run verified
"additions only" with `git diff --numstat` **filtered to the record
directories**, and that check passed, correctly, across all 25 records at the
same moment the 26th file was being replaced -- because the overwritten file
sat at the configured `constraints` path, outside the filter. The guarantee
was verified and broken in one commit. It was caught only because a diffstat
showed deletions on a file believed to be new, and restored byte-for-byte from
the previous commit.

**The one that stopped the run at step one.** The takeover's first documented
command was `scan_project.py --survey --project "<root>"`. That script
recognises exactly two flags and filters them out of `sys.argv`; `--project`
survived the filter, became the positional path, and the run died with
`FileNotFoundError: '--project'`. `--survey` also means "scan every child
directory as its own project", which is not what was being asked for.
`ledger-adopt`'s SKILL.md documents the same script correctly, so the error was
local -- but `new_record.py` and `build_index.py` do accept `--project`, and
that inconsistency is what taught the agent the wrong shape.

**The one with no route.** `build_index.py` refuses to overwrite an `INDEX.md`
without its generator marker. The guard is right. But a project that adopted
the ledger and then drifted is exactly the project whose index is
hand-written, so the takeover's own rebuild step could not complete, and the
only advice offered was "move or rename it first" -- which contradicts the
same skill's rule that a superseded file is frozen and kept. In the observed
run that hand-written index was also missing a record entirely, so leaving it
hand-maintained was not a neutral outcome.

**And one that did not reproduce.** The report also found `rel_path` returning
`DEFAULTS[key]` when a key resolves to nothing, and attributed to it a
briefing that told every session to read a constraints file the project did
not have. The code finding is real. The symptom is not reproducible: tested on
four fixtures -- no key, a key pointing at a missing file, and an adopted file
under another name -- the briefing named a constraints file only when one
existed, and named the adopted path correctly. `session_start.py` has guarded
that sentence with `is_file()` all along.

The more likely explanation is the report's own evidence: the project *did*
have a committed constraints file, which is the file the takeover overwrote.
The briefing was naming a file that existed. The two defect reports contradict
each other on that point, and the one carrying git evidence wins.

## Decision

Five changes.

1. **`validate_paths.py`**, run as the first step of any survey, before a
   single write: stat every path `.ledger.json` claims, report each present,
   absent, or the wrong kind of thing, and print `notes` underneath, labelled
   as a human comment that nothing reads or checks. It reads only -- it never
   creates a missing directory, because a tool that silently makes what it
   expected hides the contradiction it is there to surface.
2. **The survey establishes what exists from the filesystem and from history,
   never from `notes`** -- `ls` and `git log --oneline -- <path>`, every time.
   Written into the takeover skill in as many words, with the consequence
   attached.
3. **The additions-only check covers the whole staged commit**, not the record
   directories. Any deletion in any ledger-owned file -- the briefing, the
   changelog, the constraints file, anything at a configured path -- stops the
   run.
4. **`scan_project.py` rejects an unrecognised `-flag`** with a usage message
   that states the positional form and says why the inconsistency exists, and
   the takeover skill's line 68 is corrected to the bare positional form.
5. **`build_index.py --adopt`** keeps any prose above the first table,
   replaces the hand-maintained tables, and writes the marker so later
   rebuilds are ordinary. The default refusal is unchanged and its message now
   names this route instead of suggesting a rename.

And for the finding that did not reproduce, the code fix stands anyway:
`rel_path` returns `None` rather than the conventional name, with
`rel_path_or_default` for callers naming a file to **write** and
`rel_path_present` for callers naming one to **read**. The constraints
sentence uses the last of those, so it cannot point at nothing even if a future
caller forgets the guard.

## Reasoning

The through-line of all four is the same mistake in different clothes:
**something was believed instead of being checked.** The notes were believed
over the filesystem. A documented command was believed to work without being
run. A verification was believed to cover the commit when it covered three
directories. A default path was returned as though it were a fact about the
project.

That is why the fixes are weighted towards checking rather than towards
guards. Two constraints were set on the work and both are respected: no guard
was weakened to let a procedure pass -- `build_index.py`'s marker check and the
refusal to rewrite dated content are untouched, and `--adopt` is a route
*around* the guard that still cannot destroy prose -- and the gap addressed is
that no route was defined, not that the guard was strict.

The docs-vs-CLI test is deliberately general rather than an assertion about
one line: it extracts every `script.py ...` invocation printed in every
SKILL.md, runs each against a fixture, and fails on an unrecognised option, a
path error or a usage exit. It only passes `--project` to scripts whose source
calls `take_project_flag`, which is itself the distinction the defect was
about.

## Cost

`validate_paths.py` is a ninth script and one more thing to keep in step with
`DEFAULTS`; a key added there and forgotten here reports nothing rather than
reporting wrongly, which is the safer failure but still a gap.

Rejecting unknown flags will break any caller that passed a harmless extra
flag -- there is no such caller in this repository, and a stranger's wrapper
script would now exit 2 instead of being quietly ignored.

The docs-vs-CLI test executes real scripts against a fixture, so it is among
the slowest in the suite, and it can only check invocations written in
backticks in the documented form. A command described in prose is still
unchecked.

`rel_path` returning `None` moves a decision to sixteen call sites. They are
all updated, but the next caller has to choose, and choosing wrongly is
silent.

## Re-evaluation trigger

A ledger-owned file lost in a run that passed the whole-commit check -- which
would mean "ledger-owned" is still too narrow and should be computed from the
config rather than from the record folders plus the named files. Also: a
takeover that cannot complete because `validate_paths.py` reported a
contradiction it could not resolve, which would mean validation needs a
documented resolution step rather than just a report.

## Conclusion & consequences

The survey now starts by asking the filesystem what is there, the verification
covers everything the run touched, the first documented command runs, and the
index step has one stated route. Released as 0.4.1.

## Diversions & Pivots

- The work was specified as four defects to fix in severity order. Three
  reproduced exactly as described. The fourth, D1, did not: its code finding
  was real and its observed symptom was not, and the most likely cause of that
  symptom was D4 -- the very file the run overwrote. Recorded rather than
  quietly fixed, because an audit that is right about the code and wrong about
  the consequence will be cited later for the consequence.

## User's own words

> Do not weaken a guard to make a procedure pass. `build_index.py`'s marker
> check and the refusal to rewrite dated content are both correct; the gap is
> that no route was defined around them, not that they are too strict.

> The notes are free text that nothing validates and no runtime code reads.

> This is the one failure mode the skill is built to make impossible.
