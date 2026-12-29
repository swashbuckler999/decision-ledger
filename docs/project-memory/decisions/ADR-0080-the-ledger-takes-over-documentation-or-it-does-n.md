---
id: ADR-0080
type: decision
title: The ledger takes over documentation, or it does not own it
date: 2026-12-29
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0078, ADR-0061, ADR-0009, ADR-0005, REJ-0012, REJ-0013, REJ-0014, REJ-0003]
tags: [takeover, adoption, skills, continuity, silent-failure]
paths: [skills/ledger-takeover/**, skills/decision-ledger/**, skills/ledger-adopt/**, scripts/_ledger.py, scripts/session_start.py]
---

# ADR-0080: The ledger takes over documentation, or it does not own it

## Discussion

ADR-0078 makes the routing conflict detectable at adoption, at session start
and at the Stop gate. It does nothing for the projects already in the state it
describes: a ledger that exists, is wired correctly, reports healthy, and has
received nothing for weeks while records pile up in a store the plugin
declared closed.

**Every project adopted under an affected version is in that state by the
time this ships.** A detector that only prevents the next occurrence leaves
every existing user exactly where they were.

A narrow repair -- re-open the store, fix the line, carry on -- was the
obvious answer and is the wrong one. The measured failure was not a broken
line in a config. It was two stores with contradictory routing and no
authority anywhere, which is what half-ownership produces every time.
**Partial ownership is worse than either full ownership or none.** A project
that keeps its own notes and never installs this plugin is coherent. A project
whose ledger owns everything is coherent. A project where the ledger owns the
numbered records while `CLAUDE.md` routes decisions elsewhere has two
maintainers for one body of knowledge and no way for either to notice.

## Decision

A new user-invoked skill, `ledger-takeover`, takes the project's
documentation over completely: survey what is there, arrange it into the
ledger's structure, ask where the files cannot decide, then maintain it.

Three constraints bound it, and none is negotiable:

1. **A skill, not a hook.** A hook gets one shot at stdout and no reply, so it
   can never ask a clarifying question and can never be trusted to
   restructure anything. The hooks' only job is to detect drift and name this
   command. That also removes the auto-update hazard structurally rather than
   by policy: the code that restructures runs only when a person invokes it
   (REJ-0012).
2. **Reorganise structure, never rewrite content.** Every dated entry keeps
   its date and its exact words; where an entry must move, it moves whole.
   A takeover that passes its own test but silently edits history has failed
   the only check that matters.
3. **One commit, clean tree, fully revertible.** It refuses to run against a
   dirty working tree or without git, and it states the exit -- `git revert
   <sha>` -- in the plan, so the user sees the way out before approving the
   way in.

Shape of a run: Survey (facts with numbers) -> Plan (one line per file,
ending in the exit) -> Ask (only what the files cannot settle, each with a
recommended default) -> Execute on approval as one commit -> Maintain.

Backfill inside a takeover stays opt-in and selective (REJ-0013): by default
one record pointing at the drift window and its range, with per-entry
conversion offered only for decisions that still constrain work today.

**Continuity across updates** is part of the same decision, not a nicety:

- `.ledger.json` records a `structure` version beside the format version;
  absent means 1, and `STRUCTURE_VERSION` in `_ledger.py` is what the
  installed plugin expects.
- At session start the two are compared. Matching, the briefing says
  **nothing** (REJ-0014).
- Behind, it says so **once** per project per version, names the takeover
  command, and stops. It does not migrate, does not restructure, does not
  block work.
- Migration happens only on invocation, and a project several versions behind
  migrates in **one** run rather than by replaying each version.
- A takeover that finds nothing to change writes nothing and says so. Run
  twice, the second run is a no-op.

The "never rewrite a ledger file you did not create in this session" rule in
the `decision-ledger` skill is rewritten to say what it actually means --
no unattended or incidental rewriting **during ordinary work** -- with an
explicit, user-invoked carve-out for takeover. The equivalent line in
`ledger-adopt` ("that is the migrate operation, and it is deliberately not
built") now names the skill instead. Shipping the old rule next to a skill
that contradicts it by definition would have left the next session to guess
which one binds.

## Reasoning

The rule was mis-scoped, not wrong. Everything it protects against -- a
session reformatting someone's changelog in passing, a hook tidying a file
nobody asked it to touch -- is real and stays forbidden. What it did not
distinguish is a deliberate, planned, approved, revertible, one-commit
operation that a person asked for, which is the only circumstance under which
restructuring is safe at all.

Idempotence is the cheapest regression test this operation can have, and it
is also what makes continuity true rather than claimed: if a second run is a
no-op, then the first run reached a fixed point, and a project arriving from
any earlier version reaches the same one.

The structure version is reported and never acted on because the alternative
-- a plugin that rearranges a user's repository when they update it -- is the
single worst thing this project could do. It would arrive silently, in a
session nobody asked to be a migration, in a tree that may already have work
in it.

## Cost

A sixth skill, and the largest one. It is the first operation in this plugin
that modifies files it did not create, which costs the project its simplest
and strongest promise -- "nothing is moved, renamed or rewritten, ever" -- and
replaces it with a bounded version of the same promise. That boundary is now
load-bearing and has to be defended in review of every future change.

A structure version means every future layout change has a migration to write,
and a wrong `STRUCTURE_VERSION` bump nags every project on the machine once.

The takeover's verification bar is heavy -- a genuinely drifted project, a
revert check, a no-alterations check, a second run, a fresh session, and a
check that the tree is legible without `.ledger.json` -- and a synthetic
project will not satisfy it.

## Re-evaluation trigger

A takeover run that alters the text of a dated entry, or that a `git revert`
does not fully undo. Either means the operation is not safe at the boundary it
claims, and it should be withdrawn rather than patched. Also: a second run
that writes anything on an already-current ledger, which would mean the fixed
point does not exist and continuity across updates is not real.

## Conclusion & consequences

The ledger either owns a project's documentation or it does not. There is no
supported half state, and where one is detected the answer is a takeover, not
a repair. Hooks detect and name; only the user's invocation changes anything.

Shipped unverified against the stated bar: the takeover has not been run on a
genuinely drifted project, and the skill's own instructions are the only thing
standing behind its three constraints. This is recorded in the project state
as the next thing to do, not as done.

## Diversions & Pivots

- The original report asked for a repair path for the specific conflict. Its
  own addendum superseded that with takeover before it was implemented, on the
  grounds that every adopted project would already be drifted. Both readings
  are in this record because the narrow one was genuinely considered and lost
  on a reason, not on preference.

## User's own words

> a half-owned ledger produced two stores, contradictory routing and no
> authority anywhere. PARTIAL OWNERSHIP IS WORSE THAN EITHER FULL OWNERSHIP
> OR NONE.

> The rule is mis-scoped, not wrong: it exists to stop unattended, incidental
> rewriting during ordinary work, which stays right. Rewrite it to say that,
> and carve out an explicit, user-invoked takeover. Do not ship both rules
> unreconciled.

> Silence is the correct output for a healthy ledger.
