---
id: ADR-0078
type: decision
title: Never close a store you cannot redirect
date: 2026-12-29
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0012, ADR-0061, ADR-0062, ADR-0049, ADR-0009, REJ-0003, REJ-0004]
tags: [adoption, silent-failure, external-review, hooks, session-start, stop-gate]
paths: [scripts/_ledger.py, scripts/session_start.py, scripts/stop_gate.py, scripts/scan_project.py, skills/ledger-adopt/**]
---

# ADR-0078: Never close a store you cannot redirect

## Discussion

An external report measured what adoption did to a real project. The adoption
itself was correct by this project's own rules: a hand-kept decisions document
filled a role the ledger fills better one record at a time (REJ-0003), so it
was marked closed in `.ledger.json` and the ledger took over.

The project's own instruction file still said this:

| Situation | Where it goes |
|---|---|
| Something is chosen or rejected | the project's decisions document |

Nothing reconciled the two. The outcome, measured:

| | |
|---|---|
| Adopted | 25 Nov |
| Last numbered record written | 7 Dec |
| Decisions still landing in the closed store | daily, for three weeks after |
| Anything that reported the problem | nothing |
| Records in the ledger at the end | 22 decisions, 1 rejection, 2 change requests |

Every surface reported healthy. The index resolved, the hooks fired, the
briefing was injected, the state file was current as of the day the ledger
went quiet. The ledger was not broken; it was simply no longer where the
project wrote things down.

The asymmetry is the whole defect. An instruction file is injected into
**every turn** and is the user's own standing instruction. `.ledger.json` is a
config file read by no runtime code at all -- its `notes` field, where this
project's own adoption guidance puts the explanation of a closure, is read by
nothing. So the two instructions were never equal: the hard rule wins on every
turn, forever, and the soft one loses silently.

Four separate surfaces could have caught it and none did. Adoption wrote the
closure without looking at the instruction file. SessionStart read the ledger
without comparing it to the instructions. The Stop gate, which exists
precisely to notice that nothing was recorded, said the generic thing --
inviting dismissal, because decisions plainly *were* being recorded, in a file
the user could see. And nothing anywhere compared the age of the newest record
to the age of the repository.

## Decision

**Never close a store you cannot redirect.** Four changes, one per surface
that missed it.

1. **At adoption.** `scan_project.py --propose` scans every `CLAUDE.md` and
   `AGENTS.md` in the project, nested ones included, for lines naming any
   path the proposal would mark `frozen` or `backfilled`. On a hit it writes
   `routing_conflicts` into the config and adds a `ROUTING CONFLICT` review
   note telling the skill not to write the config as it stands. `ledger-adopt`
   gains step 2b: either propose the exact edit to the instruction file for
   the user to approve, or adopt that store read-only and leave it open.
   Never a third thing, and never silently.
2. **At session start.** The same check runs against whatever `.ledger.json`
   marks frozen, and names the file and line in the briefing -- above the
   project state, because everything below it is read as the project's
   reasoning and is stale by an unknown amount while the routing is broken.
3. **Staleness, in the briefing.** The newest record's own frontmatter date
   against the number of commits since it. Past both thresholds (7 days and
   10 commits) the briefing says so, naming both numbers. This is the one
   check that would have caught the measured case on day one and catches every
   other cause of a quiet ledger too, including causes nobody has thought of.
4. **At the Stop gate.** `routing_conflict_warning` names the conflict
   instead of reporting generically that nothing was recorded, and says
   explicitly that this is not "nothing was recorded" -- records may well have
   been written, in the place the ledger stopped reading. Once per session,
   since it is a condition of the repository rather than of the turn.

Detection lives in `_ledger.routing_conflicts`, so all three hooks and the
scanner read one implementation. It takes explicit targets at adoption time,
because at that moment the config does not say the store is closed yet -- the
check has to run *before* the closure, not after.

## Reasoning

The principle is a generalisation of ADR-0061, which made every discovered
file land in exactly one of adopted, backfilled or frozen so that no file
could stay live beside the ledger without somebody choosing that. This is the
same failure one level up: the *config* said closed, the *instructions* said
live, and the config was not the authority. ADR-0061 settled which state a
file is in; this settles that the state has to agree with what the project
tells its agents every turn.

Why not simply have adoption edit the instruction file: it is the user's own
file, and in most projects the most carefully maintained one they have. The
cost of being wrong is high and silent in the other direction. Proposing the
exact edit costs one round trip and makes the change the user's.

Why basename matching rather than something cleverer: it is the shape a
routing table actually takes, and a hit is a question to the user rather than
an action taken, so a false positive is cheap. Lines containing closure words
("frozen", "no longer", "read-only", and nine others) are skipped, because a
line naming a closed store in order to say it is closed is the fix rather than
the defect -- without that carve-out a project that documented its closure
correctly would be reported as broken forever, which is the crying-wolf
failure REJ-0004 exists to avoid.

Why staleness has two thresholds and says nothing below them: silence is the
correct output for a healthy ledger. A line every session telling a
well-maintained project that it is fine is noise, and noise is how real
warnings come to be ignored.

## Cost

The conflict check reads every instruction file in the project on every
session start and every Stop -- bounded at 40 files, and they are small, but
it is work that did not happen before. Basename matching has a false-negative
mode this does not close: a routing rule that names its target some other way
("record decisions in the usual place") is invisible to it. The closure-word
list is a heuristic, and a genuine routing row whose text happens to carry one
of those words is missed.

The staleness thresholds are a guess. Seven days and ten commits is an
unexamined pair of numbers chosen to be quiet on this repository and loud on
the measured case.

## Re-evaluation trigger

A project where the staleness line fires on a ledger that is genuinely
current, or where the routing warning fires on a correctly documented closure.
Either means the thresholds or the closure-word list are wrong, and a guard
that cries wolf is worse than no guard. Also: a second measured instance of a
silent routing conflict that basename matching did not catch -- that would
say the check needs to read what the instruction means rather than what path
it names.

## Conclusion & consequences

An adoption that would close a store the project's instructions still point
at must stop and ask. A session whose ledger and instructions disagree is told
so before it reads the project state. A ledger that has gone quiet says how
quiet, in commits as well as days. These bind every adoption from 0.4.0
forward; the projects adopted before it are the subject of ADR-0080.

## Diversions & Pivots

- The report's own framing was a narrow repair -- fix the conflict, warn on
  it. Reading it next to the takeover addendum changed the scope: a project
  that has already drifted for three weeks needs more than a warning, and
  every project adopted under an affected version is in that state. That is
  ADR-0080, which this record is a prerequisite for rather than a complete
  answer. A generated manifest or a confident briefing built on a ledger that
  stopped receiving records three weeks ago is worse than none.

## User's own words

> Fix in this order; each depends on the one before being sound.

> When the Stop gate sees decisions landing in a closed store, say that. The
> generic "nothing was written" invites dismissal, because decisions plainly
> were being recorded.
