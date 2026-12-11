---
id: ADR-0050
type: decision
title: A session-start copy of the briefing, so the orphan guard works without git
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: [ADR-0007, ADR-0047]
tags: [orphan-guard, briefing, no-git, data-loss]
---

# ADR-0050: A session-start copy of the briefing, so the orphan guard works without git

## Discussion
Found while writing the regression test for ADR-0047, and it is the finding of
this round rather than a footnote to it.

ADR-0047 made the orphan guard *run* in a project without git. The test for it
failed, and the reason was not the test:

```python
old = committed_version(state, cwd)
if old is None:
    return [], "no committed version to compare against"
```

`committed_version` is `git show HEAD:<path>`. Without git it returns `None`,
so `find_orphans` returned no orphans — every time, in silence, exactly as
designed in ADR-0007 when git was assumed.

So the reporter's concern was deeper than their own diagnosis. They wrote that
in a non-git project the guard "is off AND there is no git history to recover
from". Correct, and both halves were worse than that: making the warning run
changed nothing, because the comparison it performs is itself built on git.
Two independent git dependencies in the same protection, one behind the other.
Fixing the visible one would have produced a guard that ran, found nothing,
and reported nothing — indistinguishable from a working one.

The same reading found two messages that promised a recovery which does not
exist: the Stop hook's "The previous version remains in git until the working
tree is committed" and `check_state.py`'s "The previous version is still in
git: git show HEAD:…". Both printed unconditionally. The worst possible wrong
answer, about the one file that can lose content, in the one environment with
nothing to get it back from.

## Decision
SessionStart writes a verbatim copy of the briefing to `state_dir` as
`ledger-briefing-snapshot`. `find_orphans` falls back to it when there is no
committed version. Both messages now state the truth for the project they are
in.

Git stays the primary comparison where it exists. The snapshot is the fallback,
not a replacement.

## Reasoning
The briefing is capped at 150 lines by its own rule, so a verbatim copy is
free — a few kilobytes, once per session, outside the working tree. There is no
cheaper thing that would work: a fingerprint says a file changed, and the guard
needs to know *which lines left*.

Keeping git primary rather than always using the snapshot: the committed
version is the version that survives, and "removed since the last commit" is
the question ADR-0007 set out to answer. The snapshot answers a narrower
question — removed since this session started — which is the best available
where there is no commit to compare with, and is in fact the more precise
question about a single session. Where both exist, the stricter one wins.

## Cost
A copy of the briefing exists in the git directory, or in the activity cache
without git. Both are outside the working tree or ignored, so neither reaches
a commit. In a non-git project the guard can only see content dropped since
this session started; content dropped in an earlier session that nobody
noticed then is gone and stays unnoticed.

## Re-evaluation trigger
If a project adopts a briefing far larger than the cap, snapshot a hash per
line rather than the text.

## Conclusion & consequences
Four checks: the snapshot being written, it being the briefing verbatim, the
guard firing without git, and the message not promising a git recovery.

Worth stating plainly, because it is the lesson of the whole round: a
protection can fail twice over, and fixing the layer you can see does not tell
you whether the one underneath it works. The only reason this was caught is
that the regression test asserted the *warning text*, not that the function
returned without error. A test that had checked "exits 0" would have passed.

## Diversions & Pivots
ADR-0047 was written and committed to in this session claiming the orphan
guard now ran without git. True but useless, and this record exists because
the claim was tested rather than assumed. ADR-0047's own text has been left
as it was written, with its reference to this record added, rather than
tidied: the sequence is the point.
