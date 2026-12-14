---
id: ADR-0074
type: decision
title: Lock the id allocation, and stop mistaking contention for a read-only disk
date: 2026-12-15
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0071, ADR-0073, REJ-0004]
tags: [concurrency, windows, hooks, testing]
---

# ADR-0074: Lock the id allocation, and stop mistaking contention for a read-only disk

## Discussion
`test_concurrent_records_get_distinct_ids` had been failing about one run in
seven, only under full-suite load, never in isolation, with id allocation as
the named suspect and the suspicion untested. An external reviewer ran five
writers ten times and reproduced nothing, which cleared nothing: that is the
same shape as the test that flakes.

What the ledger recorded as the standing suspicion, before any of this was
tested: **the first suspect was record-id allocation, whose
create-write-changelog sequence is not atomic and whose retry loop is bounded
at eight** (ADR-0068). Untested
against the flake so far, and an external run of five writers ten times
over did not reproduce it either -- which clears nothing, being the same
shape as the test that flakes.

The suspicion was right about the place and incomplete about the number of
problems. It was **two independent faults**. Both were found by reading the
code, and both were then measured rather than assumed.

**Fault 1 -- the allocation yields symmetrically.** Claiming an id was a
read-modify-write with no lock: scan for the highest number, then create the
file. Two writers computing the same number is expected, and the `O_EXCL`
loop existed to handle it. But two writers with *different titles* both
succeed at `O_EXCL` -- the filenames differ -- so both then run the clash
check, both see the other's file under their number, and **both unlink their
own and retry onto the same number**. A livelock. Eight attempts can exhaust.

Measured at 25 concurrent writers: **7 rounds in 8** produced at least one
`could not allocate a free adr id after 8 attempts`. Across every run, ids
stayed unique. This was never corruption -- it was a refusal to write.

**Fault 2 -- the lock silently stops being a lock.** `exclusive` waited on
`FileExistsError` and treated every other `OSError` as an unwritable
directory, breaking out to run the read-modify-write **unlocked**. On Windows
that assumption is wrong: a lock the previous holder has just unlinked sits
in a delete-pending state, and Windows answers `ERROR_ACCESS_DENIED` for it,
which Python raises as `PermissionError`, not `FileExistsError`.

Measured directly, twelve threads contending for four seconds:

| outcome | count |
| --- | --- |
| `FileExistsError` (waited correctly) | 8,804 |
| `PermissionError` (gave up, ran unlocked) | 490 |

**5.3% of contended acquisitions dropped the lock**, and with five writers
that is the one-in-seven that was being seen: two unlocked writers, one
`os.replace` onto a file the other holds open, `PermissionError` and a
changelog entry lost. The traceback the test was built to capture had been
pointing at `_write_atomic` all along; the cause was two frames up and in a
different function.

## Decision
**Allocate under the same kind of lock the changelog write uses.** Scanning
for the highest id and creating the file is one read-modify-write and is now
held as one. `_exclusive` becomes `exclusive`, public, because a second
module needs it.

**Treat a non-`FileExistsError` as contention, not as a verdict.** It is
retried until the deadline. The availability trade-off is kept -- when the
lock genuinely cannot be created, recording unlocked still beats refusing to
record -- but it is taken after the deadline has passed rather than on the
first unexpected errno.

**Retry `os.replace` briefly.** It is atomic, not unconditional: on Windows
it fails while any other handle holds the destination, and the holder need
not be another writer -- a reader, an indexer or a virus scanner will do. The
last attempt still raises, so a genuinely read-only target reports.

**Keep the symmetric yield as the unlocked fallback.** Deliberately. An
asymmetric tie-break -- lowest filename wins -- livelocks less, and
occasionally lets both writers keep their file when they scanned at different
moments and saw different sets, which puts two records under one id. Yielding
refuses to write; the tie-break would corrupt. When no lock can be taken,
refusing is the right failure.

## Reasoning
**Why reading beat running.** Five writers ten times reproduced nothing for
the reviewer, and 25 writers reproduced it 7 times in 8 on the first attempt.
The rate is a function of contention, so the reproduction had to be built to
raise contention rather than repeat the same test harder.

**Why `ids: 0` across every run was the most useful number.** It separated
the two faults. A livelock refuses to write; a lost lock corrupts a different
file. Had ids ever collided, fault 1 would have been a safety bug and the fix
a different one.

**Why the matrix in the suite is modest.** 12 writers, a stale lock, a held
lock and an unwritable target. The 10/25/50 runs were done by hand and were
clean; putting 50 subprocess writers in a suite that already runs 652 checks
buys a little confidence for a lot of seconds, and a slow suite gets run less
often, which costs more than it saves.

## Cost
- `exclusive` is public API now, so its behaviour is something other code can
  depend on.
- `os.replace` can take up to a second before reporting a genuinely read-only
  target. Acceptable: that path ends in an error message either way.
- The unlocked fallback still exists, and under it concurrent writers still
  refuse rather than corrupt. That is a choice, now recorded rather than
  merely implemented, which the review specifically asked for.
- The suite is slower by the 12-writer run.

## Re-evaluation trigger
A duplicate id in the wild -- then the unlocked fallback is not good enough
and the answer is to refuse to record without a lock, trading availability
for consistency, which is the opposite of the current choice.

Or this flaking again on a platform where `os.replace` behaves differently
again. macOS and Linux remain untested for this; the fix is written to
POSIX's stricter guarantees, so it should be no worse there, and that is a
reasoned expectation rather than a measurement.

## Conclusion & consequences
Five consecutive full-suite runs clean, where one in seven used to fail.
10, 25 and 50 concurrent writers clean, where 25 failed 7 rounds in 8.

The broader lesson is about the first fault, not the second. The `O_EXCL`
loop was written deliberately, with a comment explaining the race it was
there to prevent, and it did prevent that race -- it just resolved it in a
way that could not terminate. A guard can be correct about the danger it
names and still be the thing that fails.

## Diversions & Pivots

## User's own words

> "Please finish one-by-one which you are able to finish without stopping for
> confirmation from me. Also keep on pushing once they are tested and done
> during the development."
