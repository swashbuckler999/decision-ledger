---
id: ADR-0049
type: decision
title: The activity trail is completed from the tree, not by matching Bash
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: [ADR-0024, ADR-0028, ADR-0043, ADR-0047, REJ-0003]
tags: [activity-trail, post-tool-use, bypass-mode, real-install]
---

# ADR-0049: The activity trail is completed from the tree, not by matching Bash

## Discussion
The reporter's third finding, and the one they said they would fix first,
because one change closes all three.

`post_tool_use.py` matches `Edit|Write|NotebookEdit`. Its own docstring has
said since ADR-0024 that a file changed through the shell leaves no entry, and
that in permission modes which encourage the shell the under-recording is the
normal case. The reporter accepted the trade-off as stated and then showed the
docstring understates the result:

> In bypass-permissions mode it isn't under-recording, it's near-total
> blindness: my activity file for a full day of substantial work contains one
> line, the compaction checkpoint. Everything else went through heredocs and
> sed.

One line. For a day of real work. That is not a hint with gaps; it is an empty
file with a timestamp in it.

## Decision
`REJ-0003` stands: the PostToolUse hook still does not match `Bash`. Instead
the Stop hook fills the trail in from what ADR-0047's detection already
computed — one line per changed file per day, skipping any file a tool call
has already explained:

```
- 2026-12-12 00:40:09 +0530 changed `feed.py`
```

Written after the warnings are computed, never before, because the activity
folder is deliberately not evidence that anything was recorded (ADR-0028).

## Reasoning
This is the reporter's own argument and it is better than the one REJ-0003
rejected. Matching `Bash` would log every `ls` and `git status` and still
could not say which commands wrote anything. A tree diff logs nothing for
either, because neither moves an mtime. No command parsing, no guessing.

It is also strictly more complete than tool matching could ever be: it catches
a build step, an external editor, a `git checkout` — anything that changed a
file, regardless of what did it.

One premise needed correcting and it narrows this record rather than the
reporter's conclusion. They wrote that the fix also solves findings 1 and 2.
It solves 1 through ADR-0047's detection work, and it hands 2 the data it
needs. But the Stop *gate* was never blind to shell edits where git exists:
`git status` does not care which tool wrote a file, verified directly here. So
the blindness was confined to this one file — the trail — which is also why it
went unnoticed for so long. Nothing the plugin promises rests on the trail,
so nothing broke visibly. It was simply useless in the mode the reporter
works in, and `wrap-session` reads it.

## Cost
A Stop-hook read of today's trail and up to 200 appended lines per session.
The trail no longer says *what* changed a file in these entries, only that it
changed — `changed` rather than `Write`. That is honest: the tree cannot say
who did it, and inventing an attribution would be worse than omitting one.

Files changed outside Claude entirely now appear in the trail. Correct for
reconstruction, mildly surprising on first read, and the wording is chosen to
make the distinction visible.

## Re-evaluation trigger
If a wrap-up ever misreads a `changed` line as something the session did when
it was an external edit, the entry needs a clearer marker, not removal.

## Conclusion & consequences
Four checks: a shell-written file reaching the trail, a tool-written file
appearing once rather than twice, the ledger's own files staying out, and a
second Stop not duplicating an entry.

ADR-0024 called the trail "a hint, never evidence". It is still a hint. It is
now a hint that exists.

## Diversions & Pivots
None. The reporter proposed the direction and the only change was narrowing
the claim about what it fixes.

## User's own words
> It is strictly MORE accurate than PostToolUse matching, which cannot see
> changes made outside Claude's tools at all.
