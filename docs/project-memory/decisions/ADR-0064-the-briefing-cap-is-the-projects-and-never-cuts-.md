---
id: ADR-0064
type: decision
title: The briefing cap is the project's, and never cuts in silence
date: 2026-12-12
status: superseded
supersedes: []
superseded_by: ADR-0066
related: [ADR-0005, ADR-0003, ADR-0057, ADR-0061, ADR-0066]
tags: [schema, cold-start, hooks, silent-failure]
---

# ADR-0064: The briefing cap is the project's, and never cuts in silence

## Discussion
ADR-0005 capped `00-PROJECT-STATE.md` at 150 lines. The owner objected to the
number, and in checking the objection a worse defect came out from under it.

Two things were wrong, and only one of them was the number.

**There were two caps, and they disagreed.** `STATE_MAX_LINES = 150` in
`_ledger.py` was what the Stop gate told people to keep the file under.
`MAX_STATE_LINES = 160` in `session_start.py` was where the file was actually
cut. So a briefing could sit inside the limit it had been told about and still
lose its last ten lines.

**Nothing said a word when the file was longer.** Not at read time, not at the
end of a session, not to the agent and not to the user. The injector called
`head(state, 160)` and moved on. An agent handed 160 lines of a 177-line
briefing cannot tell it is reading part of one; the user is never told that
the end of the file they maintain reaches no session.

This repository was in exactly that state while the defect was being written:
its own briefing stood at 177 lines, 17 of them reaching nothing, for two
days. No test, no hook and no session noticed.

On the content question the owner was also right that nothing is destroyed:
every record is on disk and in git, and the briefing holds no unique content
by design. That is not a reason to shrug at it. The briefing is the only file
injected -- everything else is read on demand -- and the end of it is where
this project, by its own convention, puts the pointers: the constraints, the
open questions, the next step. A cut takes the signposts and leaves the
description, so a cold session does not merely lack detail: it does not know
the detail exists. That is the one job the file has.

## Decision
One cap, read from the project's own config, and loud at both ends.

1. `STATE_MAX_LINES = 150` stays, as a **default**. `MAX_STATE_LINES` is
   deleted. Both the injector and the Stop gate call
   `L.state_max_lines(payload)`, which reads `"state_max_lines"` from
   `.ledger.json` and falls back to the default. An unusable value (zero,
   negative, `true`, a word, a list) reads as absent, like the rest of the
   config.
2. When the briefing is longer than the cap, SessionStart says so **in the
   injected context and in `systemMessage`** -- the file's length, how many
   lines did not arrive, and the two ways out. The context block also forbids
   the agent trimming the file on its own and forbids filling the gap by
   inferring state from the code.
3. The Stop gate carries the same warning, keyed to the line count, because
   that is where the growth happens: a session that lengthens the briefing had
   already read it at the start, so the start-of-session notice is a turn too
   early to have seen what this turn did.
4. Both messages name the split as the first option -- move what has become
   history into a numbered record or the journey file -- and the raise as the
   second, with the round number to put in the config. Neither offers deletion.
5. This repository sets `"state_max_lines": 200` in its own `.ledger.json`,
   with the reason in the config's `notes` field.

## Reasoning
The owner is right that a fixed number does not scale, and this project is the
proof: three weeks old, and its briefing had to be compressed four times
today, from 202 lines down to 177, surviving only because every bullet names
the ADR that holds the detail. A project with eight subsystems and two years
of history cannot do that, and telling its owner to write less is telling them
to lose things.

But the answer is not a bigger fixed number, for two reasons. The briefing is
injected **verbatim into every session**, so each line is a cost paid forever
-- that is why a cap exists at all, and why "no cap" is not on the table. And
any fixed number is wrong one project later; 300 would be generous here and
cramped somewhere else. A number the project sets, written in a file the owner
can see, puts the trade-off where the information is.

The cap also still earns its keep as a signal. Over the limit is usually not
"this project is big", it is "a section of this file has turned into history",
and history has a home that is read on demand instead of injected every time.
So the overflow message names the move rather than only complaining -- that is
the difference between a limit that teaches the shape and one that just nags.

The silence is the part that makes this a defect rather than a preference. It
is the same failure as the silent install (ADR-0057) and the undefined file
state (ADR-0061), one layer down: nothing crashed, nothing was logged, and the
outcome nobody would have chosen was reached because no code could express the
alternative. A protection that quietly does nothing is indistinguishable from
one that works, and this project now treats that as its most serious class of
bug.

Why the Stop gate too, and not just SessionStart: ADR-0003 -- a rule that
depends on an agent remembering a sentence is the kind that fails. This defect
happened in precisely that way, to this project, while the project was being
written.

## Cost
- Every line past the default is a real token cost on every session of every
  person working on the project, and raising the limit hides nothing: it is
  the owner's call, made visibly.
- Another config key to document, in five places that quote the number.
- A project that raises the limit and then never splits anything ends up
  injecting a history again, and the plugin will not stop it. That is the
  price of making it the project's choice rather than ours.
- The warning repeats every session until the project acts. Intended: it is an
  unanswered question, not a nag, and it stops the moment the file fits or the
  limit is raised -- the same test REJ-0009 was held to.

## Re-evaluation trigger
If projects routinely raise the limit above about 400 lines, the cap has
stopped being a useful signal and the briefing has become the history after
all. The fix then is not a larger number but a structural one: split the
briefing into an always-injected head and an on-demand tail, which is a
schema change and needs its own record.

Reverses if someone shows the injected briefing is **not** charged per
session, in which case the cap only ever protected attention and can be much
larger.

## Conclusion & consequences
ADR-0005 keeps its decision -- hand-maintained, not generated, and capped --
and is amended, not superseded: what changes is that the number is no longer
ours and the cut is no longer silent. The cap stated "in the file itself and in
the skills that write it" is now stated as a default with the project's
override beside it.

Everything that quotes the number had to move together, which is the real
lesson: the figure appeared in the README, `AGENT-INSTALL.md` and three skills,
and in two source constants that disagreed. A number repeated in seven places
is a number that will be wrong in at least one of them.

## Diversions & Pivots
Considered and rejected: **raise the default to 300 and leave the rest alone.**
It fixes this repository and leaves the defect. With a 300-line default a
400-line briefing is cut exactly as silently as before, and the project that
hits it is by definition the one with the most to lose. The number was never
the bug.

Considered and rejected: **drop the cap entirely**, injecting the whole file.
It converts a visible failure into an invisible one -- the briefing grows into
a history, the cold start degrades to skimming, and the cost arrives as a
slightly larger bill every session rather than as a message anyone reads. This
is ADR-0005's own argument and it still holds.

Considered and **not** done: clamping the configured value to an upper bound.
A typo of `1600` for `160` would then be silently corrected, which is the
behaviour this record exists to remove. An over-large limit simply never
truncates, never warns, and sits in a file the owner can read.

## User's own words
> I have a objection of one file where the line limit is 150. There should be a
> logic - for a long long session on a project which is essentially a bigger
> project can't easily have a 150 lines briefing squeeze into it. You don't
> have to agree with me. Please correct me if I am wrong, or I have missed
> something which I have explain against my present thought with reasoning!!!

And, on being shown what the fix was for:

> But instead of doing anything which can loose the context let it run. It is a
> briefing of the work, right? We have all others documents which are capturing
> and maintaining all the details, right? Nothing is lost - just the briefing
> is getting truncated, which is bad, right?

Both readings were right and they set the shape of the fix: the cap is the
project's to choose, and the truncation is the thing that had to stop being
silent. Nothing in the repository was being lost; the orientation at the start
of a session was.

---

## Amendment, 2026-12-13 (superseded by ADR-0066)

Superseded the next day, in two steps, both driven by the user.

**The number went first.** This record argued that a cap must exist because the
briefing is injected into every session, so every line is paid for forever.
The arithmetic does not carry the weight that was put on it -- 1500 lines is
roughly 24k tokens, and the real comparison is against an agent reading six
records to orient itself, which often costs more and happens less reliably.
Then the premise went too: the briefing is a *compaction*, rewritten rather
than appended to, so it does not grow with the calendar at all. What this
record called the disease was a symptom of bad rewriting.

**Then the loud message.** "What the hell the user will do with the LOUD
message?" -- nothing, which is the answer. The user cannot act on a line count
mid-task, and the fix is append-only, lossless and squarely the agent's job.
The `systemMessage` this record added is gone; only the 2000-line backstop
still reaches a person, and it says the file has gone wrong rather than that it
is long.

**What survives is the principle, not the mechanism.** Nothing may be cut in
silence. That was this record's real finding, it was correct, and ADR-0066
keeps it -- enforced in the one place a cut still happens.
