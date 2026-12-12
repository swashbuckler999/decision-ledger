---
id: ADR-0065
type: decision
title: Reversing a rejection is two linked statements
date: 2026-12-13
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0004, ADR-0009, ADR-0061, REJ-0009]
tags: [schema, cold-start, hooks, silent-failure]
---

# ADR-0065: Reversing a rejection is two linked statements

## Discussion
The user asked what happens when a rejected idea is later adopted:

> We pull back something which has been rejected earlier - make proper
> documentation - and update the briefing - in fact this also something we
> might have not consider - we need to have a proper note and marking and
> documentation when a rejection has been pulled and put into mainstream -
> which is no more a rejected thought.

Nothing had been considered. Checked before answering, and it was worse than
suspected on both counts.

`session_start.py` injected rejections under the heading **"Settled
rejections -- do not re-propose these"** with **no status filter at all**.
Decisions filtered `superseded` out; rejections filtered nothing. And no
vocabulary existed that could have expressed a reversal: across 75 records the
only relational keys in use were `supersedes`, `superseded_by` and `related`.

So the day a project reversed a rejection, every subsequent session would be
told not to propose the thing the project had just adopted -- and handed a
record id to cite as proof. The ledger would state the opposite of the truth,
confidently, forever, and the mechanism that made it convincing is the
mechanism this plugin exists to provide.

## Decision
A reversal is two statements that must agree, and the ledger checks them.

1. The deciding record declares `reverses: [REJ-00XX]`.
2. The rejection gets `status: reversed` and `reversed_by: ADR-00XX`, plus a
   dated amendment note at its end. **Not one word of the original argument is
   edited.**
3. `session_start.py` removes reversed rejections from the do-not-propose list
   and prints them in their own section, **"Rejections since overturned --
   argued both ways"**, naming what overturned each, with instructions neither
   to cite them as objections nor to re-reject the idea.
4. `check_state.py` gains `find_broken_reversals()`, and the Stop gate reports
   a half-written reversal until both halves exist.
5. `INDEX.md` spells the status out in the table (`-> REVERSED by ADR-00XX`,
   `(reverses REJ-00XX)`) rather than leaving a reversed rejection reading as
   "rejected".
6. The record templates carry `reverses: []` and `reversed_by: null`, and the
   rejection template's re-evaluation trigger says what to do when it fires.

## Reasoning
The rejection is kept, unedited, because the case against it was real when it
was made. A cold session that sees only the decision will hit the original
objection again and have to rediscover why it was overcome -- and the project
that reversed a rejection has, by definition, already had that argument twice.
Deleting the loser's case is how a settled argument gets reopened.

A separate section rather than silence, for the symmetrical failure: drop
reversed rejections entirely and the next session sees no objection at all,
re-proposes nothing, and has no idea the question was ever contested. Knowing
that something was rejected **and then adopted** is worth more than either
half on its own.

Two-sided links, checked rather than trusted, because they are written by
hand, in sequence, and the second is the one that gets forgotten -- the same
reasoning as ADR-0003. Either half alone is actively misleading: a rejection
marked `reversed` naming nothing vanishes from the briefing leaving no trace
of why, and a decision claiming `reverses` against a live rejection makes the
briefing assert both at once. The check costs one pass over the frontmatter
already being read.

Why `status: reversed` and not deletion or an edit: ADR-0009's append-only
rule, and the same argument as ADR-0061. A record's state has to be expressible
in the data, or it gets decided by default -- and the default here was "still
settled against", which is the wrong answer in the one case that matters.

## Cost
- Two more frontmatter keys, and a procedure with three steps that a hurried
  session can still half-do. Mitigated by the check, not by the instruction.
- The briefing gains a section, so a project with many reversals pays lines
  for it. Acceptable: that section is high-value per line for a cold start.
- Nothing migrates old records. Existing rejections have no `reversed_by`,
  which reads as absent, which is correct for every one of them.

## Re-evaluation trigger
If a project accumulates reversals faster than decisions, the rejection record
is being used for things that were never settled -- the fix is upstream, in
what gets recorded as a rejection at all, not here.

If a reversal ever needs to be reversed again -- adopted, dropped, adopted --
this schema says nothing useful, because `reversed_by` is a scalar. At that
point it wants a dated list, not a field.

## Conclusion & consequences
One mechanism, two directions: a decision that is abandoned gets `superseded`
and `superseded_by` with the new record declaring `supersedes`; a rejection
that is adopted gets `reversed` and `reversed_by` with the new record
declaring `reverses`. Both are append-only, both are two-sided, both are
checked.

The fourth defect of one family, after ADR-0057, ADR-0061 and ADR-0064:
nothing crashed, nothing was logged, and the system stated an untruth because
no field existed in which the truth could be written.

## Diversions & Pivots
Considered and rejected: **moving the rejection into the decisions folder**
when it is overturned. It changes an id's namespace, breaks every existing
link to it, and loses the fact that it was argued as a rejection first --
which is the one thing worth keeping.

Considered and rejected: **deleting the rejection**. Append-only forbids it
(ADR-0009), and it produces the symmetrical bug above.

Considered and **not** done: inferring a reversal from an ADR's prose, without
frontmatter. It would make the status unfalsifiable and the check impossible,
which is the state this record exists to leave.

## User's own words
> We pull back something which has been rejected earlier - make proper
> documentation - and update the briefing - in fact this also something we
> might have not consider - we need to have a proper note and marking and
> documentation when a rejection has been pulled and put into mainstream -
> which is no more a rejected thought.
