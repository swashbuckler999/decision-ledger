---
id: REJ-0012
type: rejection
title: Unattended takeover on plugin update
date: 2026-12-29
status: rejected
reversed_by: null
related: [ADR-0080, ADR-0078, REJ-0014]
tags: [takeover, continuity, hooks, safety]
paths: [skills/ledger-takeover/**, scripts/session_start.py, hooks/**]
---

# REJ-0012: Unattended takeover on plugin update

## What was proposed

Have the plugin migrate a project's ledger itself when it notices the
structure version is behind -- from the SessionStart hook, at the moment the
discrepancy is detected. The user updates the plugin, opens a session, and the
tree is already arranged for the new layout. No command to learn, nothing to
remember, no project left behind on an old structure because nobody got round
to running something.

In its strongest form this is also the only version that reaches **every**
affected project. A migration that must be invoked will not be invoked in the
projects whose owners have stopped paying attention -- which is exactly the
population that drifted in the first place.

## Discussion

The pull is real. The measured failure took three weeks to not be noticed; a
migration waiting on someone to notice inherits the same weakness. And the
hook already has everything it needs: the config, the records, the tree.

## Why it was rejected

A hook gets one shot at stdout and no reply. It cannot ask a clarifying
question, so it cannot establish the one thing a restructuring needs to be
safe: that a person has looked at the plan and agreed to it. Everything a
takeover does that is defensible -- survey, plan, ask, approve, one revertible
commit -- is impossible from a hook by construction.

The arrival conditions are also wrong in every particular. It would run in a
session nobody asked to be a migration, in a tree that may already contain
uncommitted work, interleaved with a commit the user is about to make, on a
file set the user cannot see being changed. A `git revert` would not isolate
it. And it would run on the update, meaning the user's first experience of a
new version is their repository having been rearranged.

Making takeover a user-invoked skill removes this hazard **structurally**
rather than by policy: there is no code path that restructures without an
invocation, so no future change to a hook can reintroduce it by accident.

## What was done instead

ADR-0080. The hooks detect drift and name the command; `ledger-takeover`
does the work, refuses a dirty tree, and lands as one revertible commit. The
cost is accepted openly: a project whose owner never runs it stays on the old
structure indefinitely, and the plugin keeps working there.

## Re-evaluation trigger

Do not revisit -- the objection is structural. A hook cannot ask a question,
and a restructuring without a question is not safe at any level of care. If
the reach problem needs solving, solve it by making the notice better, never
by making the migration automatic.

## User's own words

> Takeover is a SKILL, not a hook -- a hook gets one shot at stdout and no
> reply so it can never ask a clarifying question.
