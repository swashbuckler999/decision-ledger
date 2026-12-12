---
id: ADR-0062
type: decision
title: The Stop gate speaks where the ledger is missing
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: [REJ-0009, REJ-0004, ADR-0047, ADR-0057]
tags: [hooks, stop-gate]
---

# ADR-0062: The Stop gate speaks where the ledger is missing

## Discussion

Every hook opened with the same two lines:

```python
if not L.ledger_exists(payload):
    return
```

ADR-0047 had already found one version of this problem -- protections that
switched themselves off silently -- and fixed it for the case where change
detection fails. The outer gate was left alone.

It has the same shape and it is worse. Every protection in the plugin was
conditional on the ledger existing, so a failure to create one removed all of
them at once, and nothing independent remained that could have noticed. The
Stop gate exists to catch work finishing with the reasoning unrecorded. A
project with no ledger is the strongest possible case of that, and it is the
one case the gate was built to ignore.

## Decision

In `stop_gate.py`, `if not ledger_exists` calls `no_ledger_warning()` instead
of returning. It speaks only where `project_scope_enabled()` is true -- the
project asked for this -- and once per session, remembered in the plugin's
data directory under the session id.

What it says: nothing this session decided has been recorded anywhere, here
is the way in (`ledger-adopt` where the project keeps notes, the
`decision-ledger` skill where it does not), say so to the user before the
session ends.

## Reasoning

Only in a project that asked, because a reminder at the end of every turn in
a repository the user never named is exactly the noise REJ-0004 exists to
avoid. Once per session rather than once per distinct change, because unlike
the other warnings this is not about a specific file -- the situation does not
change within a session, so repeating it adds nothing.

The marker goes in the plugin's data directory rather than the usual state
directory, because the usual one is `activity_dir()`, and asking for it would
create `docs/project-memory/activity/` -- the very directory whose absence is
the subject. Nowhere to remember means saying it anyway, for REJ-0009's
reason.

It is a reminder, not a block, even under `LEDGER_STRICT`. Blocking a session
in a project with no ledger would make the plugin impossible to ignore, which
is a different failure from the one being fixed.

## Cost

A second voice saying what SessionStart already said at the start of the same
session. That is deliberate -- one is before the work and one is after it,
and the one after it knows that work happened -- but in a short session the
two are close together and could read as nagging.

## Re-evaluation trigger

A user reporting both messages in one short session as noise. The fix then is
to suppress the Stop message when SessionStart spoke and nothing was changed,
not to restore the silent return.

## Conclusion & consequences

No protection in this plugin is now conditional on the thing whose absence it
is supposed to notice.

## Diversions & Pivots

## User's own words

> "Let the Stop gate speak in an opted-in project with no ledger, instead of
> returning."
