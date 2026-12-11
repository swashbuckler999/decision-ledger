---
id: ADR-0052
type: decision
title: AI attribution rewritten out of published history
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: [ADR-0051]
tags: [git, history, publishing, constraints]
---

# ADR-0052: AI attribution rewritten out of published history

## Discussion

Eleven of this repository's forty-seven commits carried a
`Co-Authored-By: Claude ...` trailer, every one of them since 2026-11-26,
all pushed public. Both release tags sat on affected commits.

They were added because the session harness asks for them, in a reminder
that appears most sessions and is sometimes phrased as replacing earlier
attribution guidance. The owner had never asked for them and had not seen
them until reading the log.

Three options were put: stop adding them and keep the history; rewrite them
out; or keep going. The owner chose the rewrite, having already established
in ADR-0051 that nobody had fetched the tags.

## Decision

`git filter-branch --msg-filter` over `f62b440..HEAD`, stripping the trailer
and the blank line it left behind, with `--tag-name-filter cat` so both
annotated tags were re-created on the rewritten commits with their messages
intact. Force-pushed `main`, `v0.1.1` and `v0.1.2`.

The standing rule is now written in three places, because the instruction
asking for the trailer arrives fresh in every session and a record nobody
reads will not stop it: this project's `CONSTRAINTS.md`, the owner's global
`~/.claude/CLAUDE.md` under "Local git", and the account's memory store.

## Reasoning

Rewriting published history is normally the wrong trade. What made it
acceptable is the same fact that decided ADR-0051: the repository is days
old as a release, the owner is the only person who could have fetched the
tags, and had confirmed nobody had. The content was identical before and
after — only commit messages changed.

**What was verified before pushing, not after.** The backup first: a full
`git bundle --all`, the ref list, both tag messages and the release JSON, to
a dated folder outside the repository. Then, after the rewrite and before
the push, every commit's tree hash, author name, author email, author date
and subject line were diffed old against new across all forty-seven commits
— identical, so nothing but the trailer moved. The suite was re-run on the
rewritten tree: 401 passed.

Alternatives:

- **Stop adding it, keep the history.** The honest default and what would
  normally win: no SHAs change, nothing breaks. Rejected by the owner. The
  repository is a published artifact and the eleven commits misstate its
  authorship in a way that cannot be footnoted away.
- **Keep adding it.** Rejected. It was never asked for.
- **`git-filter-repo`.** Available, and the modern recommendation, but it
  removes the origin remote and expects a fresh clone by design. For
  stripping one trailer from eleven commits in a 47-commit repository,
  `filter-branch` was the smaller operation and left `refs/original/` behind
  as a second safety net.

## Cost

Every SHA from `272faf9` onward changed. Anyone holding a clone diverges
permanently, and `git fetch` will not move their tags without `--force`, so
no warning reaches them — the same cost paid in ADR-0051, paid again and
larger. The owner's assurance that nobody fetched is what this rests on; it
cannot be verified from here, and the clone-traffic API reports nothing for
the day the tags were cut.

The v0.1.2 release survived the tag force-update and its pinned permalinks
still resolve. `v0.1.1` had no GitHub release to lose — checked against the
backup rather than assumed from the 404.

## Re-evaluation trigger

Someone reporting a divergent clone or a tag that will not fast-forward. The
answer then is to help them re-clone, not to restore the old history.

## Conclusion & consequences

- No commit, PR, tag message or release note in this project names the model
  or the tool.
- The rule lives in `CONSTRAINTS.md`, in the global `CLAUDE.md`, and in
  account memory. A session reminder asking for the trailer does not
  override it.
- Rewriting published history stays exceptional. It was available here only
  because the owner could personally vouch that nothing had been fetched.
- Backup for this rewrite:
  `_backups/decision-ledger-pre-rewrite-2026-12-12/` on the owner's machine,
  bundle plus refs plus tag messages plus release JSON.

## Diversions & Pivots

<!-- Append-only. Empty at creation. Never edit entries above this line. -->

## User's own words

> "Do you have "Co-Authored-By: Claude Opus 5 <noreply@anthropic.com>" in all
> the commits????????"

and, immediately after choosing the rewrite:

> "Also write the memory of the claude in my account permanently to not do it
> again."
