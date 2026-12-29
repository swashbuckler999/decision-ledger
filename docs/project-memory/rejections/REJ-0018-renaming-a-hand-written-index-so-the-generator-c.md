---
id: REJ-0018
type: rejection
title: Renaming a hand-written index so the generator can run
date: 2026-12-30
status: rejected
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0085, ADR-0080, REJ-0016]
tags: [takeover, cli]
paths: [scripts/build_index.py, skills/ledger-takeover/**]
---

# REJ-0018: Renaming a hand-written index so the generator can run

## What was proposed

The route `build_index.py` itself suggested until now: "Move or rename it
first if you want a generated index." Applied to a takeover, that means
renaming the project's hand-written `INDEX.md` to a frozen name and generating
a new one beside it. It needs no new code, and it preserves every byte of what
a person wrote.

## Why it was rejected

It leaves the project with **two maps**. The frozen one is the file people
have been linking to and opening for months; the generated one is the accurate
one. Nothing marks which is which except a filename, and the stale copy is the
one with the familiar name in everybody's history.

It also reads as the opposite of what a takeover promises. The skill's rule is
that a superseded file is frozen and **kept** -- kept in place, as the record
of what the project used to do. An index is not that. It is a derived view:
regenerating it destroys no argument, no date and no decision, because every
line in it is a restatement of something that exists in a record file. Freezing
a derived view treats it as content, which is precisely the category confusion
the never-rewrite rule is meant to prevent.

And in the run that prompted this, the hand-written index was **missing a
record** -- one ADR absent for three weeks. Keeping it as a frozen artefact
preserves an error, with the project's own name on it.

## What was chosen instead

`build_index.py --adopt`: keep any prose above the first table, replace the
hand-maintained tables with generated ones, write the marker so later rebuilds
are ordinary. One file, one map, nothing a person wrote in prose discarded.
The default refusal is unchanged for every other caller. See ADR-0085.

## What would reverse this

An index whose hand-written tables carry information the generator cannot
reproduce -- annotations, groupings, an editorial ordering that means
something. `--adopt` would then be destroying content rather than refreshing a
view, and the honest answer would be to keep both files and say so in the
briefing.
