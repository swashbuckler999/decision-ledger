---
id: ADR-0083
type: decision
title: The first measured compactions under the new brief
date: 2026-12-29
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0077, ADR-0079, ADR-0082]
tags: [pre-compact, measurement, context-cost]
paths: [scripts/pre_compact.py]
---

# ADR-0083: The first measured compactions under the new brief

## Discussion

The ADR-0077 fix was to be judged by one thing: run a project to two
compactions and measure both summaries from the transcript. It holds only if
the second is not larger than the first. That was carried as an open item on
the grounds that it could not be run from inside the session doing the work.

That was wrong, and the reason is worth recording. The plugin's hooks here are
loaded from this source checkout, not from the plugin cache, so **this
repository is the only place in the world where 0.4.0's code actually runs.**
The session building it is therefore the first session subject to it, and its
own transcript is the measurement.

## Decision

Measured, from this session's transcript, by summary character count:

| compaction | time (UTC) | brief in force | summary |
|---|---|---|---|
| 1 | 2026-12-11 18:46 | pre-fix | 20,602 chars |
| 2 | 2026-12-29 11:11 | ADR-0077 brief | 30,991 chars |
| 3 | 2026-12-29 12:02 | + ADR-0079 manifest | 28,699 chars |

The fix's own commit landed at 08:43 UTC on 2026-12-29, before compactions 2
and 3 and after compaction 1, so 2 and 3 are the consecutive pair the bar asks
for.

**On the stated bar, it passes: 28,699 is not larger than 30,991** -- a fall
of 7.4% where the pre-fix behaviour reliably grew.

## Reasoning

Recorded with its weaknesses stated, because a measurement reported more
confidently than it deserves is worse than none:

- **n = 1.** One consecutive pair, in one session, on one project.
- **The margin is small.** 7.4% is not the order-of-magnitude reduction the
  enhancement review was aiming at; it is the difference between growth and
  no growth, which is what ADR-0077 actually claimed.
- **This project is the worst possible sample in one respect and the best in
  another.** Worst: the work under discussion *is* the brief, so the session's
  content is unusually self-referential and the summary has more reason to
  restate the plugin's own reasoning than an ordinary project would. Best: its
  ledger is far larger than a typical user's, so the restatement pressure the
  fix targets is at its strongest here.
- **Compaction 2 was larger than compaction 1**, which is not evidence against
  the fix -- they are eighteen days and a different codebase apart, and
  compaction 1 covered a much quieter session -- but it does mean the only
  honest comparison is 2 against 3.
- The baseline carried in `00-PROJECT-STATE.md` (169,400 / 162,134 / 73,374
  characters against 56,955 of tool output) comes from a different and much
  larger project, and is **not** comparable to these numbers in absolute
  terms. It remains the test worth running there.

## Cost

Accepting a 7.4% fall on a single pair as "the bar is met" risks closing an
open item that deserved a larger sample. The item is therefore recorded as
met-once, not as settled, and the larger project's run stays on the list.

## Re-evaluation trigger

Any later pair of consecutive compactions under 0.4.0 where the second is
larger than the first. One such pair makes this entry a fluke rather than a
result, and should reopen ADR-0077.

## Conclusion & consequences

The first consecutive pair of compactions under the new brief shrank rather
than grew. The bar is met once, on this project. The field test on the project
the original measurements came from is still worth running and cannot be run
until 0.4.0 is installed there -- which means published, since the hooks there
load from the plugin cache and the marketplace still serves 0.3.0.

## Diversions & Pivots

- Carried for most of this release as "cannot be run from inside this
  session". It could: the session doing the work was itself running the code,
  and nobody checked. Recorded because the same blind spot will recur on any
  property that is only observable from a transcript.
