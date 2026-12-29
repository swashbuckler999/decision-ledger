---
id: ADR-0081
type: decision
title: Records declare the paths they govern
date: 2026-12-29
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0079, ADR-0080, ADR-0049, ADR-0061, REJ-0004, REJ-0016]
tags: [pre-compact, schema, external-review, context-cost, takeover]
paths: [scripts/_ledger.py, scripts/pre_compact.py, scripts/new_record.py, scripts/stop_gate.py, skills/decision-ledger/**, skills/ledger-takeover/**]
---

# ADR-0081: Records declare the paths they govern

## Discussion

ADR-0079 had the compaction hook compute which records govern the work in
flight instead of asking the model to recall them. It computed that by
matching the session's file paths against the **text** of each record, because
nothing in the schema said what a record governs.

That is the guesswork the manifest exists to replace, one level down. An
external enhancement review measured the underlying cost on a project with 25
records: 204 KB in total, about 51,000 tokens, averaging 5,465 bytes a record,
while the index carries only id, title, status and date. The index says a
decision *exists*; it does not say what it *requires*. So an agent that wants
to be correct opens bodies, and three relevant records cost about 4,000 tokens
to consult. At 200 records the rational move becomes not consulting the ledger
at all -- which is the same failure as having no ledger, arrived at by a
longer route.

The review proposed `paths:` as an enhancement and then moved it into 0.4.0
itself, on the grounds that the manifest depends on it: without it the
manifest guesses, and a guessing manifest is a confident-looking list of
maybes.

## Decision

Every record declares `paths:` in its frontmatter -- the repo-relative globs
the decision binds. Added to the three templates in `new_record.py` and in
`templates.md`, documented in the `decision-ledger` skill as step 2b, and
required at write time by a Stop-gate reminder.

Four things follow from it:

1. **The manifest prefers declared paths.** A record whose `paths:` cover a
   file the session touched is a fact. A record whose `paths:` cover none of
   them is excluded outright, rather than being guessed back in from its text.
2. **It degrades, loudly but gracefully.** A record with no `paths:` is still
   matched on its text and body, and marked `?` in the manifest, with one line
   saying what the mark means. On the day this ships every project has zero
   records carrying the field; a manifest that required it would be useless on
   arrival and would read as broken rather than as incomplete.
3. **Backfilling the field belongs to takeover, and only to takeover.** It is
   metadata, not entry text -- one frontmatter line, not one word of anybody's
   argument -- so REJ-0016 is not breached. But it touches every record, so it
   is proposed, approved and committed once, and never happens as a side
   effect of anything else. New section 3b in the takeover skill, including a
   diff check that every record-file change was the addition of one line.
4. **A record whose paths match nothing is surfaced.** Either the code moved
   and the globs should follow it, or the decision is spent and its status
   should say so. The Stop gate says which records and which globs, once per
   session.

Matching uses `fnmatch`, so `*` crosses `/` and `src/**` covers `src/a/b.py`
the way a reader expects a record's scope to read. A trailing `/` is expanded
to `/**`, because that is what a person means by `scripts/`.

The write-time reminder fires only on records **this session wrote**. Every
record in every existing project predates the field, and a gate that reported
all of them at once would be a wall on the first turn after an update rather
than a reminder.

## Reasoning

A declared scope is the difference between an index that tells you a rule
exists and one that tells you whether it applies to you. That is also the only
version of the manifest that is honest: ADR-0079's text matching finds records
that merely *mention* a filename, which on this repository means eight records
match any change to `_ledger.py`, most of them for reasons that no longer
bind.

Why not infer paths from the activity trail at write time: the trail says
which files were open when the record was written, which is not the same as
what the rule applies to from then on, and the difference is exactly the kind
of plausible-but-wrong metadata that is worse than none.

Why `?` rather than omitting weak matches: omitting them makes the manifest
look authoritative on day one when it is almost entirely unpopulated. A marked
lead is useful; a silent gap is a lie by omission.

Why `fnmatch` rather than `pathlib.PurePath.match`: `match` does not cross
separators with `*`, so `src/**` would not cover a nested file and every
record would have to spell out its depth. The cost is that `src/*.py` also
matches `src/a/b.py` -- over-matching, which names an extra record rather than
hiding one, and is the direction `tree_paths` already chooses.

## Cost

A new required field on every record, which is one more thing to get wrong and
one more thing for a record written in a hurry to leave empty. The manifest's
quality now depends on authors filling it honestly, and a wrong glob silently
binds the wrong files -- worse than an empty one, which is why the takeover
instructions say to leave it empty rather than guess.

`spent_records` walks the tree on every Stop, on top of the walk change
detection already does. The glob semantics are a deliberate simplification and
will surprise someone who expects `*` not to cross `/`.

The field is in the schema from 0.4.0 but populated nowhere until a project
runs a takeover, so for most users the manifest's first weeks are mostly `?`
rows. That is the degradation working, and it will still read as thin.

## Re-evaluation trigger

A manifest where the `?` rows outnumber the declared ones for long enough that
users learn to ignore the whole block -- which would mean the field is not
being filled, and the write-time reminder is not enough. Also: a record whose
declared paths were wrong and therefore excluded it from a manifest where it
belonged. A false negative here is worse than the guesswork it replaced, and
one measured instance should force the fallback to run alongside the declared
matching rather than only in its absence.

## Conclusion & consequences

A record says what it governs. The compaction manifest reads that rather than
guessing, says when it is guessing, and says when a record's scope no longer
exists. Filling the field in across an existing ledger is a takeover
operation, with the user's approval, in one commit.

Unverified against the review's own bar: the target is an order-of-magnitude
reduction in the tokens needed to answer "which decisions govern this file and
what do they require", measured on a project with 20 or more records before
and after. The second half of that question needs the `summary:` field, which
is deliberately not in this release.

## Diversions & Pivots

- The field arrived as item 1 of an enhancement set aimed at 0.5.0 and was
  moved into 0.4.0 mid-implementation, after ADR-0079 had already shipped the
  text-matching manifest. The sequence is recorded because the manifest now
  has two matching strategies for a reason, not by accident, and the weaker
  one is a compatibility shim rather than a design.

## User's own words

> Without it the manifest infers which records are in force from titles and
> tags, which is the guesswork it exists to replace.

> The manifest MUST degrade gracefully for records with no `paths:` yet. Fall
> back to tags and title matching, and state in its output which records were
> matched weakly.
