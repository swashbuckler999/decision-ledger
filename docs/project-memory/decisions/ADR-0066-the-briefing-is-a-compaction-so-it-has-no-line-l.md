---
id: ADR-0066
type: decision
title: The briefing is a compaction, so it has no line limit
date: 2026-12-13
status: accepted
supersedes: [ADR-0064]
superseded_by: null
reverses: []
related: [ADR-0005, ADR-0003, ADR-0050, ADR-0057]
tags: [schema, cold-start, hooks]
---

# ADR-0066: The briefing is a compaction, so it has no line limit

## Discussion
ADR-0064, written the previous day, made the briefing limit configurable and
made truncation loud. The user objected to both halves in turn, and was right
about both.

**On the number.** ADR-0064 argued that a cap must exist because the briefing
is injected verbatim into every session, so each line is a cost paid forever.
The numbers do not support how strongly that was argued. 1500 lines of
markdown is roughly 24k tokens -- about 12% of a 200k context -- on a project
where the agent will read fifty files anyway. And the comparison is not
briefing-versus-nothing but briefing-versus-rediscovery: if the alternative is
an agent reading six records to orient itself, the briefing is often *cheaper*,
and reliable in a way "it will probably read the records" is not. A weak cost
argument had been presented as a strong one.

**On growth.** The remaining defence was that without a limit the file accretes
-- every session appends a paragraph, nobody removes one, and in a year it is a
changelog with a status header. The user rejected the premise:

> Briefing doesn't mean keep appending of whatever is happening - that is not
> briefing. Briefing can rewrite few parts which has been written, right? This
> whole will work like Claude use the compact in their sessions, right?

That is correct and it dissolves the argument. A file that is **regenerated**
from what is currently true does not grow with the calendar: its size tracks
how much is in flight, so a ten-year project with three open threads has a
short briefing and a genuinely large project legitimately has a long one. What
ADR-0064 described as the disease was a symptom of bad rewriting, and the cure
for that is the rewrite discipline, not a ceiling.

This repository is the evidence in both directions. It reached 202 lines in
three weeks because the briefing was being appended to -- a bullet per defect
found. Compacting those to "three defects of one kind, see ADR-0057/0061/0064"
took one sentence and lost nothing. The cap eventually forced that, a week
late and by accident.

**On the loud message.** ADR-0064 also sent the user a `systemMessage` every
session the briefing was cut. The user:

> First tell me - what the hell the user will do with the LOUD message?
> Someone is working on a critical project and we started asking - our
> briefing is not enough - what to do? Anyone will be irritated!!!

Also right. It interrupts someone who opened a session to work, with a fact
about file length, and hands them a chore. Meanwhile the fix -- moving a
section that has become history into a record -- is append-only, lossless,
mechanical, and already the job of an agent that is in the loop anyway.

## Decision
No briefing limit by default; the whole file is injected.

1. `STATE_MAX_LINES = 150` is deleted. `RUNAWAY_STATE_LINES = 2000` replaces
   it as a backstop, not a style rule.
2. `state_max_lines` in `.ledger.json` survives as an **opt-in ceiling** for a
   project that wants one. Unset -- the normal case -- means no limit; an
   unusable value also means no limit, so a typo can no longer quietly move
   where the file is cut.
3. `state_line_budget()` answers the question in one place and also reports
   **who chose the number**, which decides who hears about a cut.
4. A cut is always announced to the agent, and the context now tells it this
   is its own work at wrap-up: move what has become history somewhere
   append-only, confirm it landed, then remove it from the briefing. Not a
   decision to relay.
5. The user hears nothing about an ordinary cut. Only the backstop produces a
   `systemMessage`, and it says the file has gone wrong rather than that it is
   long.
6. The Stop gate stops warning about length as such. It fires only where lines
   are genuinely being lost.
7. The skills state the rule as shape, not size: carries what is true now plus
   pointers, rewritten rather than appended to. A section holding detail that
   no record holds is the defect, however short the file is.

## Reasoning
A line count was a stand-in for "is this still a briefing", a property it
cannot measure. A 1500-line file of current state and pointers is a good
briefing; a 150-line file of dated narrative is a bad one. Policing the proxy
gives the right answer only by luck, and ADR-0064 shipped the unlucky case:
it truncated without a word.

The backstop is kept because it is not the same claim. A 2000-line briefing is
not a long briefing, it is a file that has gone wrong, and injecting it would
cost every session of that project real money. That is worth one sentence to a
person -- which is also the test the removed message failed: tell the user only
when something is wrong that they would want to know about, not when the tool
is working as designed.

Why the agent is told but not asked: the two channels are not interchangeable
(ADR-0057), and that cuts both ways -- some things belong in neither. The
agent-facing notice costs the user nothing and is necessary, because an agent
handed part of a briefing cannot otherwise tell. The user-facing one cost
attention and bought nothing.

The safety net for an agent rewriting the briefing already exists: the orphan
guard fails the session if a line leaves that file without appearing somewhere
append-only (ADR-0050 for the no-git case). So the rewrite is verified rather
than trusted, which is what makes it safe to do without asking.

## Cost
- A project that never compacts its briefing now pays for it in tokens with
  nothing stopping it until 2000 lines. That is the price of the briefing
  being the project's own file, and the rewrite discipline is now carried by
  the skills and the orphan guard rather than by a number.
- "Judge it by shape" is harder to check than "count the lines". The plugin
  cannot verify it, and does not pretend to -- a measurable wrong rule was
  swapped for an unmeasurable right one, knowingly.
- Two reversals of the same area in two days. The churn is real and is recorded
  here rather than smoothed over.

## Re-evaluation trigger
If briefings in the field routinely pass the backstop, the rewrite discipline
is not happening and the answer is structural, not numeric: an injected head
and an on-demand tail. ADR-0064 named that same trigger and guessed it was
far off; it arrived in a day, from the argument rather than from field data.

Reverses if the injected briefing turns out to be charged in a way that makes
a long one genuinely expensive -- per-session token pricing on a large team,
say. Then the ceiling becomes the default again, but loudly and by the project.

## Conclusion & consequences
ADR-0064 is superseded. **What survives from it is the principle, not the
mechanism:** nothing may be cut in silence. That was the real finding and it
still holds -- it is now enforced in the only place a cut still happens.

ADR-0005 keeps its decision -- the briefing is hand-maintained, not generated
-- and its cap is gone. The "150 lines" in its title is historical.

## Diversions & Pivots
Considered and rejected: **raise the default to 300.** It fixes this repository
and leaves the defect; a 400-line briefing would be cut exactly as silently,
and the project that hits it is by definition the one with most to lose.

Considered and rejected: **proportionality** -- scale the expected size to the
project's record count and documentation volume. Probably right, and deferred
rather than refused: the formula would be invented, and a new project with two
records must not be told its 100-line briefing is bloated. Revisit with field
data.

Considered and rejected for now: **growth-without-removal detection** -- three
consecutive sessions where the briefing only grew. The data is already on disk
(ADR-0050 snapshots it every session), so it is cheap, but it needs care not to
fire on a project that is legitimately expanding.

Considered and **refused**: detecting "this has become a history" from the
prose -- dated headings, past-tense sections. Cheap, tempting, and wrong. A
false accusation that a briefing has degenerated is worse than silence, and
ADR-0059's lesson was to decide on evidence, not on shape-matching.

## User's own words
> Why do we even need a limit - I am not able to understand. We have thousands
> line of documentation anyway to refer to. If a project is very big - the
> briefing can be of 1500 lines. [...] Just because there is no limit it
> should start writing a novel, right - it should be concise - all the
> references - reference note along with the briefing.

And, correcting the model of the file itself:

> Briefing doesn't mean keep appending of whatever is happening - that is not
> briefing. Briefing can rewrite few parts which has been written, right?
> This whole will work like Claude use the compact in their sessions, right?
