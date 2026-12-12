---
id: REJ-0011
type: rejection
title: Create the ledger beside established notes before the handover is approved
date: 2026-12-12
status: rejected
supersedes: []
superseded_by: null
related: [ADR-0057, ADR-0012, ADR-0059, ADR-0061]
tags: [install, adoption]
---

# REJ-0011: Create the ledger beside established notes before the handover is approved

## What was proposed

ADR-0057 holds that a project-scope install is consent and that the plugin
should take over rather than abstain. Read at full strength that says: create
`docs/project-memory/` in every opted-in project at the next session start,
whatever is already there, and sort the handover out afterwards. The hooks go
live immediately, which is the whole point, and nothing of the project's is
touched -- only new directories and a placeholder.

## Discussion

It is tempting because it is simple and because it removes the last place the
plugin can decide to do nothing, which is the failure being fixed. It is also
what the plugin now does when the notes are this session's own scaffolding,
so the question is only where the line sits.

## Why it is rejected

Because adoption may map the ledger **onto** those files. A project with a
`docs/adr/` directory and a maintained changelog ends up with
`paths.decisions` pointing at `docs/adr` and `paths.changelog` at
`CHANGELOG.md`. Creating `docs/project-memory/decisions/` first pre-empts a
mapping the user has not yet approved, and leaves an empty directory that
contradicts the config -- which is the duplicate-directory outcome the whole
design is built to avoid, produced by the fix for duplication.

ADR-0012 settled that the scan is mechanical and the mapping is approved.
Writing the destination before the mapping is approved reverses that.

The argument that abstaining is the real harm still holds, and it is answered
a different way: the offer is made every session until a ledger exists
(ADR-0057), so nothing goes quiet. What is withheld is the directory, not the
conversation.

## What was done instead

Three outcomes by age (ADR-0059). No notes, or notes younger than two days:
create. Notes that are somebody's history: offer, every session, and create
on their answer.

## Re-evaluation trigger

Evidence that the repeated offer is being ignored in practice -- projects
sitting for days with an unanswered handover offer and no ledger. That would
mean the conversation is not enough on its own, and the answer would be to
create the directories and reconcile the mapping afterwards, which
`ledger-adopt` can do since it never overwrites.

## User's own words

> "Create the ledger, adopt the files that can keep being written, backfill
> the rest into records, say out loud what is being taken over, and from then
> on be the only writer."

Rejected only for the narrow case of a project with established notes and an
unanswered offer -- and only the creation, not the saying.
