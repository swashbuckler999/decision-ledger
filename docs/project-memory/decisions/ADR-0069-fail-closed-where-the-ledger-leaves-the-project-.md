---
id: ADR-0069
type: decision
title: Fail closed where the ledger leaves the project, and three more
date: 2026-12-15
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0008, ADR-0009, ADR-0045, ADR-0057, ADR-0065, ADR-0066, ADR-0068]
tags: [security, hooks, schema, silent-failure, opt-in]
---

# ADR-0069: Fail closed where the ledger leaves the project, and three more

## Discussion
ADR-0068 triaged four external reviews and left four defects recorded and
open. The owner said:

> "Fix all four"

They are not one bug, but they rhyme. In each, the system reached an outcome
nobody chose, and in each the reason was that the safe answer and the quiet
answer were the same answer. That is the family this project already named
after ADR-0057, 0061, 0064 and 0065, and these are four more members of it.

## Decision

**1. `path_for()` checks the default, and raises when it fails.**
It containment-checks a configured override and then returned the *default*
path unchecked, on the reasoning that a fixed relative path cannot escape by
construction. Reproduced on Windows with a directory junction, no admin rights
needed; it was the highest-priority defect of the four. It escapes by what the filesystem does with it, not by what the
string says: a symlink -- or on Windows a junction, which needs no
administrator rights -- at `docs/project-memory` redirects the briefing, the
activity trail, the index and every record out of the repository. Reproduced
by the review and again here, both before and after the fix.

There is nowhere safer to fall back to, because the default *is* the fallback.
So this raises `LedgerPathError`, and `guard()` -- which exists to make sure
no hook can ever break a session -- now treats that one exception as
something to say out loud rather than swallow. The session still continues.

An unsafe *override* still falls back to the default, deliberately: a typo in
a hand-edited config should not kill a working ledger. It no longer falls back
in silence.

**2. PreCompact speaks only where the project asked for it.**
Compaction instructions reached projects that never opted in.
`print(INSTRUCTIONS)` ran before the `ledger_exists` test, so on a machine
with the plugin installed at user scope -- the normal case -- every project
being compacted was told to write records into `docs/project-memory/`. The
plugin is opt-in everywhere else; this was the one place it was not. The test
is now `ledger_exists or project_scope_enabled`, the second because ADR-0057
settled that a project-scope enable *is* the consent, and a project that has
opted in but has no ledger yet is in the window where losing reasoning costs
most.

**3. A decision is in force only if it says `status: accepted`.**
The filter was `.get("status", "accepted") != "superseded"`, and the ADR
scaffold is created with `status: accepted`. So a record that had only been
scaffolded -- and any record whose frontmatter failed to parse -- was
presented to every session under "Accepted decisions in force". A scaffold is
not an approval. Records that are neither accepted nor superseded are now
counted and named in the briefing rather than dropped, because quietly
omitting a real decision is the worse of the two failures.

**4. A record title is a single line.**
The title is joined from argv and written straight into YAML frontmatter, so
a newline in it creates frontmatter keys. Control characters are now rejected
at the door with a message naming the problem.

## Reasoning

**Why (1) raises rather than returning something.** Every caller of
`path_for` goes on to read or write what it is handed. A value that cannot be
trusted has to stop being a value; returning a "safe" substitute would mean
writing the ledger somewhere the user did not ask for, which is a quieter
version of the same bug.

**Why `guard()` was changed at all.** It is the reason a hook can never break
a session, and that is worth keeping exactly as it is -- for failures. This
is not a failure of the hook, it is the discovery that the project's records
are landing outside the project. A user who is not told that has lost the
thing the plugin exists to provide and has no way to find out.

**Why (4) is rejection rather than escaping.** Escaping would let the title
through in some encoded form and move the question to whoever reads it back.
Refusing costs the caller one retype and leaves no second representation to
keep consistent.

**What was checked and found not to be a problem.** A colon in a title is
harmless: the reader partitions on the first one. All 79 records in this
ledger parse. Both were briefly believed otherwise during ADR-0068 and are
recorded there as the measurement errors they were.

## Cost
- Hooks can now emit a message about a path, which is a new voice in the
  user's session for a condition most projects will never meet. Bounded: it
  fires only where a resolved path leaves the root.
- The accepted-status filter is stricter than what any existing record needs,
  so it changes nothing today and will surprise the first person who writes a
  record by hand and omits the status. That is what the named count is for.
- Four fixes in one change. They share a cause and a test run, and splitting
  them would have made four records that each cite the other three.

## Re-evaluation trigger
A report of `LedgerPathError` in a project with no symlink anywhere near the
ledger -- that would mean `resolve()` is answering a different question than
assumed on some filesystem, and the check is producing false accusations,
which is worse than the hole it closed.

Or any project that legitimately keeps its ledger behind a link, for instance
on a mounted volume by deliberate choice. That is the "external-storage mode"
the review named, and it would need to be declared rather than inferred.

## Conclusion & consequences
Four defects from ADR-0068 are closed, each with a regression test that fails
without the fix. The suite is 602 checks.

What remains open from that record is the one that was never a bug: the
threat model. Nothing here decides who may write to a ledger, and the answer
governs how much the rest of this matters.

## Diversions & Pivots

## User's own words

> "Fix all four"
