---
id: ADR-0082
type: decision
title: A mistyped glob must not be able to produce silence
date: 2026-12-29
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0081, ADR-0079, ADR-0078, REJ-0017]
tags: [pre-compact, external-review, schema]
paths: [scripts/pre_compact.py, scripts/_ledger.py]
---

# ADR-0082: A mistyped glob must not be able to produce silence

## Discussion

ADR-0081 had the manifest prefer a record's declared `paths:` and exclude a
record whose declared scope covers none of the files in flight -- including
when the record's own body names one of them. That is correct for a correctly
declared record. A review of the build, before it was pushed, named the case
it is wrong for and called it a release blocker:

A `paths:` list is hand-typed, so it is exactly the kind of field people
fat-finger. A record declaring one subtree, whose body names a file in
another, is now dropped where the weaker text matching would have surfaced it.
So the field makes the manifest **worse on precisely the records most likely
to be wrong**, and says nothing when it does.

The same review found two smaller things in the same mechanism: the cap of 12
had no stated ordering and truncated silently -- a silent truncation inside a
mechanism whose whole job is to stop things being lost -- and the build report
had numbered the two defects the opposite way round from the audit files that
specified them.

## Decision

Three changes, all inside the manifest.

1. **A record excluded only by its own `paths:`, whose text names a file in
   flight, is surfaced as a possible mis-declaration.** One line, under the
   list, naming the records. It is not promoted into the list -- a record that
   says it does not govern this file is not evidence that it does -- but it is
   never silent.
   It is said **even when nothing else matched at all**, which is the case
   that matters most: one mistyped glob on the only relevant record would
   otherwise produce a confident empty manifest.

2. **The cap states its ordering and prints its total.** Declared scopes
   before text-matched ones; within each, the most specific scope first
   (measured by wildcard count, so `src/loader.py` precedes `src/**` precedes
   `**`); then newest first. When the cap bites the output says `showing 12 of
   20` and points at `INDEX.md`, instead of trailing off.

3. **The defect numbering follows the audit files, which are canonical.**
   Defect 1 is the adoption and routing conflict; Defect 2 is the compaction
   context leak. The linkage manifest was never a defect -- it is a capability
   inside Defect 2. No committed file had the wrong numbering (the error was
   in a build report only), so this entry exists to fix the number in the
   project's memory rather than in its code.

## Reasoning

The failure mode the manifest exists to prevent is a governing record not
being seen. Replacing "we guessed and over-reported" with "we were precise and
under-reported" is not an improvement if the under-reporting is silent: an
over-report costs a reader one glance at an id, and a silent omission costs
them the decision. So where the two matching methods disagree, the
disagreement itself is the output.

Why not fall back to text matching for an excluded record and list it
normally: that reinstates the guesswork for every record whose author was
careful, and makes a correct `paths:` worth nothing. The separate line keeps
"declared" meaning declared while still refusing to be silent.

Why wildcard count for specificity rather than path depth: a record declaring
one file is a stronger claim than one declaring a subtree, whatever the depth,
and counting wildcards says that in one cheap expression. Depth would rank
`a/b/c/**` above `src/loader.py`, which is backwards.

Why print the total rather than raise the cap: the cap exists because the
brief has a 10,000-character budget and a manifest that fills it starves the
four things only the session knows. An honest "there were more" costs one line
and preserves both.

## Cost

Three more lines the manifest can print, against a budget that is already
shared with four other sections. The mis-declaration line can fire on a
record that merely mentions a filename in passing and is correctly scoped
elsewhere -- a false alarm, chosen deliberately over a silent omission, and
capped at six ids.

Specificity by wildcard count is a crude proxy: `**/*.py` and `src/**` rank
equally though one is far broader.

## Re-evaluation trigger

Mis-declaration lines firing on most compactions in a project whose `paths:`
are all correct -- which would mean records routinely mention files they do
not govern, and the signal is noise rather than a catch. One true catch is
worth many false ones here, so the bar for turning it off is high and should
be a measured ratio, not an impression.

## Conclusion & consequences

Where declared scope and a record's own text disagree about a file in flight,
the manifest says so. Where the cap bites, it says how much it hid and in what
order. The decision numbering in this ledger now matches the audit files that
specified the work.

## User's own words

> The failure to avoid is a confident manifest that omits a governing record
> because somebody mistyped a glob.

> A silent truncation inside a mechanism whose whole job is to stop things
> being lost is the wrong failure mode.

> two documents using the same numbers for different defects is precisely what
> breaks the cold start this plugin exists to protect
