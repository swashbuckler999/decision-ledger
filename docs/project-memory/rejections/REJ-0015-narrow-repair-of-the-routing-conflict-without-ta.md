---
id: REJ-0015
type: rejection
title: Narrow repair of the routing conflict without takeover
date: 2026-12-29
status: rejected
reversed_by: null
related: [ADR-0078, ADR-0080, ADR-0061]
tags: [takeover, adoption, scope]
paths: [skills/ledger-takeover/**, scripts/session_start.py]
---

# REJ-0015: Narrow repair of the routing conflict without takeover

## What was proposed

Ship ADR-0078 and stop there. Detect the conflict at adoption, name it in the
briefing, say it at the Stop gate, add the staleness line -- then let each
affected project fix its own one line. The defect is a contradiction between
two files; correcting the contradiction corrects the defect.

This is the smaller change by a wide margin, it is fully covered by tests, and
it introduces no new capability, no new skill, and no operation that modifies
files the plugin did not create. Every argument this project has ever made
about surgical changes favours it.

## Discussion

It was the shape of the original report, and it was implemented first: the
detection in ADR-0078 is real work that stands on its own and is a
prerequisite for anything else. The question was only whether it is enough.

## Why it was rejected

It fixes the next occurrence and does nothing for the existing ones. Every
project adopted under an affected version is already in the drifted state by
the time this ships -- a ledger that exists, is wired, reports healthy, and
has received nothing for weeks. A detector cannot un-drift them.

And the state it would leave them in is the one the measurement indicts.
Re-opening a store or correcting a line leaves two stores, two conventions and
no authority -- half-ownership, which produced the failure in the first place.
Partial ownership is worse than either full ownership or none, so a repair
that restores partial ownership is restoring the defect.

The staleness line makes this worse rather than better on its own: a project
told every session that its ledger has gone quiet, with no operation able to
do anything about the pile of records outside it, is a project being nagged
about a problem the plugin declines to solve.

## What was done instead

ADR-0078 shipped as the prerequisite, and ADR-0080 added `ledger-takeover` as
the answer for a project already drifted. The detection is what makes the
takeover's survey trustworthy; the takeover is what makes the detection
actionable.

## Re-evaluation trigger

Do not revisit as a substitute for takeover. If takeover proves unsafe at its
boundary and is withdrawn (see ADR-0080's trigger), this becomes the fallback
and the staleness line should be reconsidered with it -- a warning with no
remedy attached should not ship alone.

## User's own words

> Nothing handles a project that adopted correctly and then drifted. That is
> the state EVERY project adopted under an affected version will be in by the
> time this ships.
