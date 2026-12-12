---
id: ADR-0005
type: decision
title: State file is hand-maintained and capped at 150 lines
date: 2026-11-24
status: accepted
supersedes: []
superseded_by: null
related: [ADR-0004, ADR-0064, ADR-0066]
tags: [schema, cold-start]
---

# ADR-0005: State file is hand-maintained and capped at 150 lines

## Discussion
`00-PROJECT-STATE.md` is the cold-start entry point and the only mutable file in
the ledger. Two options: generate it from the records, or maintain it by hand.

Gemini's second answer made the supporting argument for a cap without proposing
one: segmenting files prevents an agent reading a 50-page document on cold
start. Gemini's first answer proposed 150 lines.

## Decision
Hand-maintained, capped at 150 lines, with the cap stated in the file itself and
in the skills that write it.

## Reasoning
A generated state file can only restate what the records already say. The value
of the state file is the part no record contains: what is half-finished, what is
blocked, what the next concrete step is, and what is uncertain. That is
synthesis, not aggregation.

The cap is the load-bearing part. An uncapped state file accretes history, stops
being a briefing, and gets skimmed — at which point the cold start silently
degrades to reading code. 150 lines is roughly what a person reads before
deciding whether to keep reading.

Why generation lost: it would produce a file that is always accurate and never
useful.

## Cost
It can go stale, and nothing detects staleness. The `wrap-session` skill is the
only defence, and it depends on being invoked.

## Re-evaluation trigger
If the state file is repeatedly found contradicting the records, add a generated
"records added since this file was last touched" footer rather than generating
the whole file.

## Conclusion & consequences
`INDEX.md` is generated and carries the map; `00-PROJECT-STATE.md` is written and
carries the judgement. They are not the same file and must not merge.

## Diversions & Pivots

## User's own words
> n/a

---

## Amendment, 2026-12-12 (ADR-0064)

The decision stands: hand-maintained, not generated, and capped. Two things
about the cap have changed.

**150 is now the default, not the number.** A project sets its own with
`"state_max_lines"` in `.ledger.json`. The owner's objection was that a long
project cannot squeeze into a fixed 150, and that is right -- but the reason
for a cap is that the briefing is injected verbatim into every session, so a
bigger fixed number is the same mistake one project later. The number belongs
to the project, written where its owner can see what it costs.

**Going over it is no longer silent.** This file said the cap was stated "in
the file itself and in the skills that write it", and that was the whole
enforcement: nothing checked. Worse, the injector cut at 160 while this record
and the Stop gate both said 150, so a briefing could obey the stated limit and
still lose its last ten lines. SessionStart and the Stop gate now both report
the file's length, how many lines reached no session, and the two ways out.

See ADR-0064 for the reasoning, the routes rejected, and what would reverse it.

---

## Amendment, 2026-12-13 (ADR-0066)

The cap is gone entirely; yesterday's amendment, which made it configurable,
lasted a day.

The decision that survives is the one this record was actually about: the state
file is **hand-maintained, not generated**, because its value is the synthesis
no record contains. That still holds.

What was wrong was the reasoning for 150 lines. This record said an uncapped
state file "accretes history, stops being a briefing, and gets skimmed". It
accretes only if it is appended to -- and it is not supposed to be. It is a
compaction, rewritten each time to say what is true now, so its size tracks how
much is in flight rather than how old the project is. A ten-year project with
three open threads has a short one.

The cap was a proxy for "is this still a briefing", which a line count cannot
measure. The replacement is shape: everything in it is either current, or a
pointer to the record holding the detail. Unmeasurable by the plugin, and
correct, which is the better trade.

The title's "capped at 150 lines" is historical. See ADR-0066.
