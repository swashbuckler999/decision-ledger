---
id: ADR-0048
type: decision
title: The Stop gate reports what each store received, not just whether anything did
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: [ADR-0008, ADR-0028, ADR-0047, REJ-0004]
tags: [stop-hook, adoption, real-install, noise-budget]
---

# ADR-0048: The Stop gate reports what each store received, not just whether anything did

## Discussion
The same reporter's second finding. The gate's condition is binary:

```python
ledger_touched = recorded_this_session(cwd, files, payload)
code_touched = [f for f in files if not L.is_ledger_path(f, payload)]
if not code_touched or ledger_touched:
    return
```

Recorded *anything* versus recorded *nothing*. It cannot notice a session that
recorded one kind of thing and missed another.

And it bites hardest in exactly the projects `ledger-adopt` exists for. Their
project had adopted an existing `DECISIONS.md` as its decisions store, so a
decision got written most sessions, so `ledger_touched` was almost always
true, so the gate was permanently satisfied. `rejections/`,
`change-requests/` and `CONSTRAINTS.md` were unguarded by construction.

Concretely, in their words: four decisions recorded over three days, three
rejections and one environment constraint missed, the gate silent throughout,
and they only caught it because they went looking.

The inversion is the part worth keeping: **the better maintained a project's
own decision file, the more reliably the warning is suppressed.** A plugin
whose protection weakens as the user gets better at using it has the incentive
backwards.

## Decision
A second, separate warning: when a session changed code *and* recorded
something, emit the per-store counts once.

```
Recorded this session: decisions 1, rejections 0, change requests 0, constraints 0, journey 0
```

Then four lines pointing each zero at what belongs in it, and an explicit
instruction to ignore it if the zeros are genuine.

Fires only where the nag is silent by construction — code changed AND
something was recorded — so the two can never both appear. Keyed on
`session_id`, so once per session rather than once per distinct change set:
this is a prompt to think, not a report about a particular file.

## Reasoning
The reporter asked for "even a crude per-store summary … and let the agent
judge", and that is the right division of labour. The hook cannot know whether
a session had anything to reject. It can know that nothing was written to
rejections, and that is information the agent has the context to act on.

The alternative — making the gate fire when some stores are empty — is
unworkable: most sessions legitimately produce one kind of record, so it would
fire on nearly every session with the full ten-line nag.

**One correction applied to this record's own first draft.** The summary was
written as a 25-line block explaining the inversion, the three-day example and
the reasoning. That fires on every productive session, which is precisely the
frequency at which a long message becomes the noise REJ-0004 exists to avoid —
the project's own rule, broken while fixing something else. Cut to two lines
and a count. The reasoning lives here, not in every session's context.

Deliberately **not** done: making the gate itself non-binary. Its firing
condition is load-bearing and has been corrected twice already (ADR-0028,
ADR-0035). A new warning beside it cannot regress it.

## Cost
Every session that changes code and records something now gets five words of
counts and four lines of prompt. That is a real addition to the noise budget,
paid on the good sessions rather than the bad ones. Judged worth it because
the thing it catches is invisible by construction and was found only by
someone auditing their own ledger by hand.

The counts are of *files touched per store*, not decisions made. A session
that amends an existing record shows it as a count. Crude, as asked for.

## Re-evaluation trigger
If a user reports the summary as noise, the first move is to fire it only when
the session changed three or more code files, rather than to shorten it
further — the zeros are the content.

## Conclusion & consequences
Nine checks: the counts appearing in a partly-recorded session, each store
shown at its real figure, the message staying within eight lines, once per
session, again in a new session, and never alongside the nag.

Two of the three findings in this round were about a protection that was off
rather than wrong. Both were invisible from inside this repository: one needed
a project without git, the other needed a project that had adopted its own
decision file and used it well.

## Diversions & Pivots
First draft of the message was long, and the project's own noise rule
(REJ-0004) ruled it out before it was committed. Shortened to the counts and
one instruction.

## User's own words
> Note the inversion -- the better-maintained the project's own decision file,
> the more reliably the warning is suppressed.
