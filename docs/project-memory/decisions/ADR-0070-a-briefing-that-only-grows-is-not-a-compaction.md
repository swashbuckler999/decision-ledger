---
id: ADR-0070
type: decision
title: A briefing that only grows is not a compaction
date: 2026-12-15
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0005, ADR-0050, ADR-0064, ADR-0066, ADR-0003]
tags: [cold-start, hooks, schema, silent-failure]
---

# ADR-0070: A briefing that only grows is not a compaction

## Discussion
ADR-0066 removed the briefing's line cap one day after ADR-0064 made it
configurable. The argument was sound and still is: a file *regenerated* from
what is currently true does not grow with the calendar, so its size tracks
what is in flight rather than how long the project has run. A cap was a proxy
for "is this still a briefing", a property it cannot measure.

That argument has a precondition -- the rewriting has to actually happen --
and ADR-0066 put the precondition in the hands of the skills and the orphan
guard. The orphan guard watches lines *leaving* the briefing. Nothing watched
a briefing that never loses one. ADR-0066 knew this, named
growth-without-removal detection as the answer, and deferred it:

> Considered and rejected for now: growth-without-removal detection -- three
> consecutive sessions where the briefing only grew. The data is already on
> disk (ADR-0050 snapshots it every session), so it is cheap, but it needs
> care not to fire on a project that is legitimately expanding.

It deferred for want of field data. The owner supplied it:

> "it is presently truncating and appending instead of a proper briefing"

This repository is the evidence again, and in the same direction ADR-0066
described: its Current status section is a bullet appended per defect found.
The session that wrote ADR-0068 added another one rather than compacting the
ones around it, which is the behaviour, observed from inside, by the agent
doing it.

## Decision
A Stop-gate check, `briefing_growth_warning`.

Compare the briefing against the session-start snapshot that ADR-0050 already
takes. If a session added lines and removed none, count it. At **three
consecutive such sessions**, say so -- to the agent, not to the user.

- **Three, not two.** One session that only adds is ordinary: a decision was
  taken and the briefing gained a line for it. Two is a habit forming. Three
  is the file having stopped being a compaction.
- **Any removal resets the streak**, immediately. A project that compacts
  never accumulates one, however fast it is growing otherwise.
- **Counted by session id**, not per turn, so a long session counts once.
- **Compared against the snapshot, not git**, so it works where there is no
  history -- the environment ADR-0047 and ADR-0050 exist because of.
- **The message is the work, not a question.** It says what to do: move what
  has become history into an append-only record, confirm it landed, remove it
  from the briefing. ADR-0066 established that a user can do nothing useful
  with a fact about file length, and that has not changed.

## Reasoning
**Why this is not the cap coming back.** The cap asked "is this file long",
which a legitimately large project answers wrongly. This asks "is this file
being rewritten", which is the actual property ADR-0066 relies on and the one
a line count could never see. A 1500-line briefing that gets compacted every
few sessions never fires this. A 90-line one that only accretes does.

**Why it is safe against the objection ADR-0066 raised.** The worry was
firing on a project legitimately expanding. Growth is not the trigger --
growth *with no removal, three sessions running* is. An expanding project
that maintains its briefing removes superseded lines as it goes, which is
what maintaining it means.

**Why the Stop gate rather than SessionStart.** The same reason as
`briefing_length_warning`: this is where it grows. A session that lengthened
the briefing had already read it, so a start-of-session notice is a turn too
early to have seen what the turn did. And ADR-0003 -- a protection that
depends on an agent remembering a sentence is the kind that fails.

## Cost
- A third warning on a hook that already carries several, and the noise
  question in the briefing's open list gets sharper, not milder.
- It measures a proxy too. "Removed at least one line" is not the same as
  "compacted well": a session could delete one stale bullet, append six, and
  reset the streak. It catches the file that never loses anything, which is
  the observed failure, and claims nothing beyond that.
- One more piece of per-project state in the hooks' own directory.

## Re-evaluation trigger
If briefings in the field keep degenerating while this never fires, the
reset is too generous and the check should compare volumes rather than
presence -- grew by forty lines, lost one.

If it fires on a project whose briefing is being maintained properly, the
streak length or the reset rule is wrong, and the evidence is one such
report.

## Conclusion & consequences
ADR-0066 stands entirely. Its deferred mechanism is now built, on the field
data it asked for, one day after it asked.

The briefing of this repository is itself overdue a compaction by this
standard. That is noted here rather than done in the same breath, because
doing it is a rewrite the orphan guard has to check, not a line in a record.

## Diversions & Pivots

## User's own words

> "Also this has been fixed, and we have developed a mechanism through that
> account that it will not be compressed to that level in a very long project
> - also, it is presently truncating and appending instead of a proper
> briefing."
