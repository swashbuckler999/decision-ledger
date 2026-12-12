---
id: ADR-0063
type: decision
title: A mid-session install cannot be noticed from inside a hook
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: [ADR-0042, ADR-0025, ADR-0057]
tags: [install, hooks, limitation]
---

# ADR-0063: A mid-session install cannot be noticed from inside a hook

## Discussion

The install in the project that exposed the silent-install defect happened at
21:19:42 on 10 December, mid-session. The first hook ran at 10:57:42 the next
morning: thirteen hours and thirty-eight minutes later, because a mid-session
enable does not register and nothing says so.

For a user who installs a plugin and then watches for it to do something, the
first impression is thirteen hours of nothing. The release notes tell people
to restart. The product does not.

## Decision

Accept it as a limitation, say it where it lands, and record why nothing more
is possible.

**Why nothing more is possible.** A hook runs only when the harness invokes
it, and the harness reads its hook registrations when a session starts. A
plugin enabled after that point has no code running inside that session --
not a hook, not a skill, nothing. There is no process of ours to notice the
install, and no channel to speak on if there were. The gap is not something
the plugin can close from inside; it would have to be closed by
`claude plugin install` itself.

**What is done instead.** At the first session after an install, the notice
carries one line:

> "If the plugin looked inert after you switched it on: hooks are registered
> when a session starts, so a mid-session install does nothing until the next
> one. This is that next one."

Said once -- on first contact with the project, keyed by the same versioned
marker as the notice itself -- because after the first session it is no
longer news.

## Reasoning

The line is written to answer the question the user is actually left with,
which is not "should I restart" but "did this thing install correctly". It
explains an observation they have already made rather than giving an
instruction they can no longer act on.

Saying it every session was rejected as noise: by the second session the
install is working, so the explanation has nothing to explain.

Putting it only in the release notes was rejected as what was already being
done. ADR-0025 made the same mistake once -- a documentation fix for a
product defect -- and the install page now calls step 4 "the step people
miss" in bold, which is a product shipping a trap and annotating it.

## Cost

A user who installs mid-session still gets nothing until they start a new
one, and may conclude the plugin is broken before ever seeing the line that
explains it. This does not fix that; it limits it to one session, and only
for users who do start another.

## Re-evaluation trigger

Claude Code gaining a way for a plugin to register or announce itself at
install time, or an install-time hook of any kind. Then this stops being a
limitation and the line should be deleted rather than kept beside a real
mechanism.

## Conclusion & consequences

Recorded as a limitation with its reason, rather than left as an unexplained
thirteen-hour gap in the evidence for anyone auditing this next.

## Diversions & Pivots

Writing a marker at install time was considered and is not possible for the
same reason: there is no install-time code path of ours. Comparing the
install timestamp in Claude Code's `installed_plugins.json` against the
session start was considered and rejected -- it reads deeper into the
harness's internals than ADR-0045 was willing to go for a stronger signal,
and it would buy only a slightly better-worded version of the same sentence.

## User's own words

> "Say, at the first session after an install, that a restart was needed --
> or accept it as a documented limitation and record why nothing can be done
> from inside a hook."
