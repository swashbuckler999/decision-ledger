---
id: ADR-0059
type: decision
title: Tell a scaffold from a history by age and size
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: [ADR-0045, ADR-0057, ADR-0061]
tags: [detection, hooks, adoption]
---

# ADR-0059: Tell a scaffold from a history by age and size

## Discussion

`keeps_own_notes()` matched filenames and nothing else. Its own docstring
said so -- "No git, no file contents, no history mining" -- and the reason
was real: it runs inside a SessionStart hook with a timeout, on repositories
of unknown size.

The consequence was never followed through. A `STATUS.md` created sixty
seconds ago is the same string as eight months of maintained notes, so the
function could not separate the two situations that actually matter: a
project with years of hand-written history, where a parallel structure would
be destructive, and a freshly scaffolded project whose notes an agent wrote
an hour ago, which is the exact thing the ledger should be managing.

In the project that exposed this the gap was 69 minutes and 14 seconds
between the notes being written and the plugin being installed.

## Decision

`own_notes()` answers both questions: which files are there, and whether
they are history. Three signals, any one of which is enough:

1. **The oldest modification time** among the files found, from the `stat`
   the directory listing already performed.
2. **The largest file**, from the same `stat`. 20 KB of writing was not
   produced by a scaffolding pass.
3. **The age of the repository's first commit**, via
   `git log --max-parents=0`, which reads one object rather than walking
   history as `log --reverse` would.

Older than two days by any of them, and the notes are history.

`keeps_own_notes()` remains as the name-only question for callers that only
need to know whether anything is there.

## Reasoning

Two days rather than two hours. The gap that exposed the defect was 69
minutes and the thing on the other side of the line is measured in months,
so anything in between can be called history without losing much -- and the
two errors are not symmetric. Calling a young project history costs one
sentence asking whether to take it over. Calling an old project a scaffold
risks writing beside somebody's notes. The threshold errs towards history.

Three signals rather than one, because each fails somewhere the others do
not. Mtime alone misreads an actively maintained changelog as fresh, since
it was written today. Repository age alone says nothing in a project without
git. Size alone says nothing about a short but ancient file. Together they
leave only one real gap: a small, recent, un-versioned project with a short
notes file, which is a scaffold by every available measure and is treated as
one.

The cost ceiling that shaped the original design is respected. Two of the
three signals are free -- the `stat` has already happened -- and the third
is one bounded git call with a ten-second timeout, made only in a project
that has notes at all.

## Cost

An old project whose files were all rewritten today, that has no git, and
whose notes are all under 20 KB, reads as a scaffold. The consequence is
that the ledger directories are created beside its notes -- new files only,
nothing of the project's touched -- and the handover is offered anyway. A
wrong classification changes the announcement, not whether anything is
overwritten.

Three signals also mean three ways for the classification to drift from what
a human would say. Pinned by tests covering a fresh file, the same file
backdated, a large file with a fresh mtime, and an old first commit.

## Re-evaluation trigger

A report of a project with real history being announced as a new project.
That means the thresholds are wrong, and the direction to move them is
towards calling more things history.

## Conclusion & consequences

The auto-create branch is reachable again for the people whose standing
rules create a changelog before any plugin is installed.

## Diversions & Pivots

Reading file contents to judge age -- counting dated entries, say -- was
considered and dropped. It is the expensive signal in the one place that
cannot afford one, and `stat` already answers the question well enough.

## User's own words

> "Decide the case by more than filenames. Modification times, or the age of
> the first commit, separate a one-hour-old scaffold from years of notes at
> negligible cost."
