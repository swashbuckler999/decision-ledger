---
id: ADR-0047
type: decision
title: Change detection stops depending on git
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: [ADR-0018, ADR-0028, ADR-0033, ADR-0035, ADR-0050, REJ-0004, REJ-0010]
tags: [stop-hook, change-detection, no-git, real-install, silent-failure]
---

# ADR-0047: Change detection stops depending on git

## Discussion
A third real installation — a research project where most edits go through the
shell rather than Edit/Write — reported three defects at once and, unusually,
diagnosed the shared cause before reporting them.

The first: **in a project without git, every Stop-hook protection was silently
off.**

```python
files = changed_files(cwd)
if files is None:
    return  # not a git repo, or git unavailable: stay quiet
```

`changed_files` returned `None` whenever `dirty_paths` did, and `dirty_paths`
returned `None` whenever `git status --porcelain` could not run. All three
warnings were computed *after* that check. So in a non-git project the hook
emitted nothing: not the unrecorded-work nag, not the missing-briefing
warning, and not the orphan guard.

The reporter put the consequence better than this file had:

> `orphan_warning` is the one that worries me. It guards
> `00-PROJECT-STATE.md` — by your own documentation the only mutable file in
> the ledger, and therefore the only place content can be lost outright. In a
> non-git project that guard is off AND there is no git history to recover
> from. The single file that can lose content, in the one environment with no
> recovery, with its only guard disabled and no notice to the user.

They also caught the code contradicting its own docstring. `changed_files`
says over-reporting is the safe direction when the hook cannot tell — and that
held for the missing-baseline path, which reports everything. The no-git path
did the opposite and went quiet. Their reading was right: the docstring
described the intent and the code had diverged from it.

Reproduced directly. Two projects identical but for `git init`: the one with
git reported the missing briefing, the one without printed nothing at all.
`already_reported` had the same shape of bug one layer down — it resolved the
marker through `git_dir`, which is `None` without git, so de-duplication
degraded too and the same reminder would repeat every turn, in precisely the
case where the reminders were not firing at all.

And a sequencing problem they named that nothing here had considered: a
project that starts without git and gets `git init` later has these
protections switch on at an arbitrary moment, and the unguarded stretch before
it is indistinguishable afterwards from a stretch where nothing happened.

## Decision
Detection no longer goes through git alone. `L.changed_paths()` returns
`(paths, source)` where source is `"git"`, `"walk"`, `"partial-walk"` or
`"none"`:

- **git**, where it exists — still the fast path, and more than an
  optimisation: it honours `.gitignore` exactly and it reports deletions.
- **walk**, otherwise — `tree_paths()` fingerprints every file by size and
  mtime, skipping dependency trees, build output and caches, bounded by
  20,000 files and five seconds.

Three consequences:

1. **The two ledger-reading warnings run unconditionally.** The orphan guard
   and the missing-briefing warning never needed the tree at all; they now sit
   before any detection and cannot be switched off by it.
2. **Hook state moves off the git directory.** `L.state_dir()` is the git
   directory where there is one — outside the working tree, nothing in the
   user's diff, already correct in a worktree since ADR-0018 — and otherwise a
   `.cache` folder inside the activity trail, which ignores everything but its
   own `.gitignore`.
3. **The source is stored in the baseline**, and a baseline from a different
   source reads as absent. git lists only dirty paths; a walk lists all of
   them. Diffing one against the other would call almost everything changed.
   A project that gains git mid-session over-reports for one turn and says so,
   which is the stated safe direction, instead of comparing two incompatible
   sets in silence.

And SessionStart now says, in one line, when detection is anything weaker than
git. That line is the part the reporter asked for and the part that matters
most: it is what would have told them about all three defects on day one.

One of the three consequences above turned out to be insufficient on its own.
Making the orphan guard run is not the same as making it work, because its
comparison was built on git too — see ADR-0050, which was found by testing
this record's own claim.

## Reasoning
The reporter proposed replacing per-tool-call detection with a per-session
tree diff outright, and the argument for it was good: git-independent, no
command parsing, answers the noise objection completely, one walk per Stop
instead of a subprocess per tool call, and strictly more accurate than tool
matching because it sees changes made outside Claude's tools at all.

Most of that is adopted. One part of their premise needed correcting, and it
changed the shape of the fix: **`git status` already sees shell edits.** It
does not care which tool wrote a file. Verified directly — a file appended to
with a shell redirect was named by the Stop gate on the next turn. So the Stop
gate was never blind to heredocs and `sed -i` in a git project; only the
activity trail was, which is a separate hook and a separate decision
(ADR-0049).

That makes the walk a *fallback* rather than a *replacement*. Keeping git as
the primary source is not inertia: it is the only one of the two that can see
a deletion, and deletion is the failure mode this plugin cares most about.
Replacing it with a walk everywhere would have traded a real capability for
uniformity.

What the reporter's framing got exactly right, and what this change actually
turns on, is that the *answer* must not depend on `git init`. It no longer
does.

## Cost
- A walk cannot see deletions. Stated plainly at session start rather than
  papered over.
- No `.gitignore` parsing — see REJ-0010.
- A project that gains git mid-session loses its de-dup markers, because
  `state_dir` moves, so one warning may repeat once. The alternative is
  checking two locations on every call forever.
- Roughly 20,000 `stat` calls at SessionStart and again at Stop in a non-git
  project. Measured at well under a second on this machine; capped by a clock
  as well as a count, so a pathological tree degrades to partial rather than
  hanging a session.

## Re-evaluation trigger
If the walk is reported as slow on a real project, or if a partial scan misses
something that mattered, the next step is a persistent index keyed on
directory mtimes rather than a bigger cap. If deletions start mattering in
non-git projects, the baseline already holds the full listing: diffing for
absent keys is a small addition.

## Conclusion & consequences
Twenty-one new checks across five tests: the protections firing without git,
de-duplication working without git, the orphan guard firing without git, the
walk's skip list and both its bounds, and `git init` mid-session.

The pattern from ADR-0043 repeats without exception. Every environment this
plugin had not been run in has had something to say, and this one had the most
to say so far — three defects, one shared cause, from a reader who went
looking at the source rather than filing a symptom.

## Diversions & Pivots
The reporter's own first proposal, recorded because they rejected it
themselves and the reasoning is worth keeping: match `Bash` as well and diff
`git status --porcelain` around each call. They dropped it on realising it
"just moves the git dependency somewhere new: it does nothing in a non-git
project, and it starts working at a different time than the rest of the
plugin if someone runs `git init` later." That is the same objection this
record is built on, and they got there first.

## User's own words
> Finally, whatever you decide on detection: please make the plugin say so
> once when it cannot detect changes, instead of `return  # stay quiet`.
> Silent failure of a protection mechanism is the worst mode, because the user
> believes the ledger is guarding them.
