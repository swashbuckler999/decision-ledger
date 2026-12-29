---
id: ADR-0079
type: decision
title: The compaction brief computes the linkage manifest
date: 2026-12-29
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0077, ADR-0049, ADR-0078, ADR-0003, ADR-0027]
tags: [pre-compact, context-cost, external-review, hooks]
paths: [scripts/pre_compact.py, scripts/_ledger.py]
---

# ADR-0079: The compaction brief computes the linkage manifest

## Discussion

ADR-0077 stopped the brief from asking for a second copy of the ledger. It
did not answer the question underneath: of the things a summary could carry,
which are actually worth the tokens?

An addendum to the same defect report named four, and only four, that cannot
be recovered by reading the repository afterwards:

1. **Linkage** -- which records govern the work in flight. Highest
   value-per-token of anything a summary can hold: a project with sixty
   decisions does not need their content in context, it needs to know that
   the file being edited right now is constrained by `ADR-0019` and `REJ-0001`.
2. **Live task state** -- what is half-done, what is uncommitted, which
   command failed, what the next step was. This belongs in no record and is
   lost completely if the summary drops it.
3. **Reasoning not yet recorded** -- what ADR-0077 already labels
   `UNRECORDED`.
4. **Negative results from this session** -- what was tried and failed.
   Usually not a decision, so usually not ledger material, and expensive to
   rediscover.

The brief written for ADR-0077 asked for none of (1) explicitly and all of
(2) only by implication. Worse, linkage was the one item it was asking the
model to **remember**, when the hook can compute it: it has `_ledger`, the
records on disk, and the PostToolUse activity trail naming every file the
session touched (ADR-0049).

## Decision

`pre_compact.py` computes the manifest and prints it above the brief:

```
Records in force for the work in flight:
  ADR-0019  The schema ships as a committed migration
  REJ-0001  Unofficial bridges, rejected
```

`linkage_manifest()` takes the paths this session changed, drops the ledger's
own files and names too generic to discriminate, and matches the remainder --
full posix paths and distinctive basenames -- against the text of every record
not marked reversed or superseded. Capped at twelve ids, with the overflow
stated rather than hidden.

`INSTRUCTIONS` is restructured around the four items, in that order, and its
first item points at the computed list rather than asking for it from memory.
Where nothing could be computed it says so and asks for ids instead, so the
brief never refers to a manifest that is not there.

A manifest is only as good as the ledger behind it. A ledger that stopped
receiving records three weeks ago would produce a confident, well-formatted,
out-of-date list -- which is why ADR-0078 came first, and why a stale ledger
makes the manifest say so in place of pretending.

## Reasoning

Computed beats remembered on every axis that matters here. It is accurate
rather than recalled, it is bounded by the cap rather than by the model's
restraint, it cannot compound across compactions the way a copied-forward
list does, and when the ledger behind it is stale it fails visibly instead of
quietly.

Matching on record text rather than on a declared `affects:` field: a field
nobody fills in is a field that reports nothing, and every record in this
corpus already names the files it binds in its prose. Reading sixty small
files at compaction time costs milliseconds and happens once per compaction.

Why titles and not ids alone: a bare id makes the reader open a file to learn
whether it is relevant. The title is the cheapest possible disambiguation.

Why not inject the manifest and drop the prose entirely: a count of records
and a list of ids is not a judgement about which of this session's discussions
mattered. Items 2, 3 and 4 have no computable source at all.

## Cost

A record whose subject is a file this session touched only incidentally will
be listed; the manifest over-reports rather than under-reports, which is the
safe direction but costs tokens. Basename matching also means a record that
names its subject only in prose ("the loader") is missed entirely. The
generic-name list is a judgement call that will need extending.

The brief now has a part that is computed and a part that is fixed, so a
future change to the fixed text has to keep the two in agreement -- the
dangling-reference failure the `None could be computed` branch exists to
prevent.

## Re-evaluation trigger

A measured compaction where the manifest is the largest part of the brief, or
where it lists most of the ledger. Either means the matching is too loose to
be a signal. Also: evidence that a session's summary dropped live task state
or a negative result even with the four-item brief -- that would say the
ordering, not the content, is what the model is reading.

## Conclusion & consequences

The PreCompact hook now carries one computed fact and one fixed instruction.
The instruction asks only for what cannot be computed. The measurement that
settles whether any of this worked -- two compactions in a real project, the
second summary no larger than the first -- is still outstanding and is
recorded as such in the project state.

## Diversions & Pivots

- Reporting summary sizes from `context_cost.py` in the brief was deferred,
  not rejected: a hook cannot see a summary's size, only the transcript can.
  It remains the honest way to prove the fix and has no implementation.

## User's own words

> The real prize: pre_compact.py should COMPUTE the linkage manifest rather
> than ask the model to recall it.
