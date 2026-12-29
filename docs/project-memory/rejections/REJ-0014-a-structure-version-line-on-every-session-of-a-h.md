---
id: REJ-0014
type: rejection
title: A structure-version line on every session of a healthy project
date: 2026-12-29
status: rejected
reversed_by: null
related: [ADR-0080, ADR-0057, REJ-0004, ADR-0078]
tags: [briefing, signal-to-noise, continuity]
paths: [scripts/session_start.py]
---

# REJ-0014: A structure-version line on every session of a healthy project

## What was proposed

Report the structure comparison in the briefing every session, whatever the
result -- "ledger structure 2, plugin expects 2, current". One line. It makes
the check visible rather than implicit, proves the comparison ran, and means a
user who has been told nothing can tell the difference between "nothing to
report" and "the check is broken".

## Discussion

That last point is not nothing. This plugin has already shipped one defect
where a feature was unreachable by construction and said nothing about it for
a release, and a silent check is indistinguishable from an absent one from the
outside.

## Why it was rejected

Silence is the correct output for a healthy ledger. A line every session
telling a well-maintained project that it is fine is noise, and noise is how
real warnings come to be ignored. The briefing is injected into every turn of
every session on every project with a ledger; a line there is the most
expensive place in this plugin to put something that says nothing.

The visibility argument is real but belongs somewhere else. A check whose
correct output is nothing is verified by a test, which this one has, not by
narrating itself to the user forever.

This is the same judgement as ADR-0057 (an ordinary briefing cut is not
reported, because the user cannot act on a line count mid-task) and REJ-0004
(a guard that cries wolf is worse than no guard).

## What was done instead

ADR-0080. Matching versions produce no output at all. Being behind is said
once per project per version, with the command that fixes it, and then not
again.

## Re-evaluation trigger

Evidence that the comparison silently stopped running on real projects -- for
instance a version bump that nagged nobody when it should have nagged
everybody. That would mean the test is not covering what it claims, and the
fix is a better test, not a louder briefing.

## User's own words

> Silence is the correct output for a healthy ledger. A line every session
> telling a well-maintained project that it is fine is noise, and noise is how
> real warnings get ignored.
