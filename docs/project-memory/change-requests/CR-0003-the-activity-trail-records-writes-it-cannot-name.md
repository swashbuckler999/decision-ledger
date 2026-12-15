---
id: CR-0003
type: change-request
title: The activity trail records writes it cannot name
date: 2026-12-15
status: open
origin: observed
diverts_from: null
related: [ADR-0028, ADR-0043, ADR-0049]
tags: [activity-trail, plan-mode, noise]
---

# CR-0003: The activity trail records writes it cannot name

## Request

Stop writing an activity-trail entry for a tool call whose target is outside
the project. Either drop the entry, or decide deliberately that a contentless
entry is worth keeping and say why.

## Origin

Found on 2026-12-15 by the suite's own footprint guard, which failed with
"the suite wrote nothing into this project's own ledger" while nothing in
the suite had written anything. The writer was this repository's installed
plugin, exactly as the guard's docstring anticipated. Today's trail reads:

```
- 2026-12-15 06:34:31 +0530 Write `(a file outside the project)`
```

The write was a plan file under the user's `.claude` directory, made during
**Plan Mode**, which permits no other write. ADR-0043 keeps the outside path
out of the trail and does so correctly -- the placeholder is the redaction
working. What it does not do is decide whether the entry should exist.

## Discussion & reasoning

The entry carries nothing a reader can act on: not the file, not the project,
not whether it mattered. The activity trail exists to say what happened to
*this* project (ADR-0028), and this line says something happened somewhere
else. A reader six months from now learns only that a tool ran.

It also lands in the mode where no project work is possible, which is the
concern roadmap item 4's row 3 was written to test -- found in a different
hook from the one that row was watching. Row 3 watches the Stop gate; this is
PostToolUse.

Against dropping it: a trail that silently omits tool calls is a trail you
cannot reason about absence from, and ADR-0049 already treats the trail as
completed from the tree rather than trusted as a complete log. So the
omission costs less here than it would elsewhere.

Not decided, deliberately. The cheap fix is one early return. The question
worth answering first is whether anything reads these entries, and the answer
affects CR scope.

## Scope impact

`scripts/post_tool_use.py` only, plus a test. No ledger content changes and
no migration: existing entries stay, as everything in an append-only ledger
does. Risk is the inverse one -- an early return that is too broad would drop
entries for real project files reached by an absolute path.

## Conclusion

Open. Decide it with roadmap item 4, since the observation came from the same
place and the Plan Mode question is shared. A fix before the protocol runs
would remove the evidence the protocol is meant to collect.

## User's own words

n/a -- found by the suite, not requested.
