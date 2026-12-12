---
id: ADR-0056
type: decision
title: Pin the accepted validator warning instead of dropping strict
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: []
tags: []
---

# ADR-0056: Pin the accepted validator warning instead of dropping strict

## Discussion

ADR-0054 put the continuity note at this repository's root, in `CLAUDE.md`,
because that is the only file an account with nothing installed reads. This
repository's root is also the plugin root. The validator therefore warns:

> `root: CLAUDE.md at the plugin root is not loaded as project context. To ship
> context with your plugin, use a skill (skills/<name>/SKILL.md) instead.`

The warning is right about plugin *consumers* -- a root `CLAUDE.md` is not
loaded for them -- and irrelevant to this repository's own contributors, who
are exactly who the note is for. It cannot be removed while the project root
and the plugin root are the same directory.

ADR-0001 made `claude plugin validate --strict .` a gate before any commit
touching the manifests, so that gate now fails for a reason that is not a
defect. Three ways out were on the table: move this repository's own note
somewhere the validator does not object; drop `--strict`; or keep the note and
pin the warning.

One fact settled the risk. `claude plugin validate . --profile directory`
**exits 0** -- that is the option whose documented purpose is to fail when the
plugin directory would refuse a submission. So this warning does not block
publication. It was never a submission blocker, only a broken gate.

## Decision

Keep the note. Replace bare `--strict` with `tests/check_manifest_warnings.py`,
which asserts there are no errors, that the set of warnings equals exactly the
set this repository has accepted, and that `--profile directory` exits 0.

## Reasoning

Moving the note lost on principle: `decision-ledger`'s own repository would
then be the one project not practising ADR-0054, and the mechanism's whole
claim is that it is what you do in a repository people arrive at cold.

Dropping `--strict` lost because it leaves nothing watching for a *new*
warning. The defect this project most fears is a protection that quietly does
nothing, and "we stopped asserting because one assertion became inconvenient"
is precisely that. The easy fix for a false positive is to stop looking, and it
trades a visible annoyance for an invisible gap.

Pinning keeps the gate and makes it narrower rather than weaker. It is also
**stricter than what it replaces** in two ways `--strict` never covered:

- `--profile directory` exit 0 -- whether the directory would refuse a
  submission, which is the question that actually matters for publishing and
  which `--strict` does not ask.
- No `errors` anywhere, across the marketplace manifest and every plugin in it.

And the pin fails in both directions. A new warning fails. An accepted warning
that *disappears* also fails, because the file would then be claiming an
exception that no longer exists -- a stale exception is how a pinned list rots
into a blanket permission.

It is a separate script rather than a check in `tests/test_hooks.py` because
that suite is dependency-free and runs anywhere; this one needs the `claude`
CLI. Where the CLI is absent it exits 2 and says "Nothing was verified -- do
not read this as a pass", rather than skipping quietly, which would reintroduce
the silent pass by another route.

Warnings are matched on the file's **base name**, never its absolute path. The
validator reports absolute paths and this repository must carry no reference to
the author's machine.

## Cost

An accepted-warnings list is a thing that can grow. Nothing stops a future
session appending to it rather than fixing the cause, and at that point the
gate is theatre. The two guards against it: each entry must carry the reason it
is accepted, and a vanished entry fails rather than passing silently.

The gate also needs the `claude` CLI now, so a contributor without it cannot
run it. The unit suite stays dependency-free, so that cost falls only on the
manifest gate.

## Re-evaluation trigger

Any of:

- `--profile directory` starts exiting non-zero on this warning -- then it is a
  publication blocker and the note's placement has to be reconsidered properly.
- The accepted list reaches a second entry that is not a root-`CLAUDE.md`
  artefact of this repository being its own plugin. Two unrelated exceptions
  means the gate is being managed rather than enforced.
- Claude Code gains a way for a plugin root to carry project context, which
  removes the conflict at its source.

## Conclusion & consequences

ADR-0001's rule is amended, not dropped: the gate before any commit touching
the manifests is now `python tests/check_manifest_warnings.py`, which must exit
0. Recorded as a Diversion on ADR-0001 so the original rule is not edited.

Bare `claude plugin validate --strict .` is expected to fail in this repository
and is no longer the gate. Anyone reading ADR-0001 alone would otherwise think
the build was broken.

## Diversions & Pivots

**The gate crashed the first time it had something to report.** Writing a
failure whose message contained an arrow raised `UnicodeEncodeError` from the
Windows console codec, so the script died mid-report instead of naming the new
warning. The same codec had already truncated the validator's own output in a
reader thread. Both fixed -- UTF-8 on the way in, UTF-8 with replacement on the
way out -- and it was found only by deliberately breaking the manifest to watch
the failure path, not by reading the code.

Also: `subprocess` could not exec `claude` by bare name on Windows, where it is
a shim; it needs the path `shutil.which` returns.

All four paths are verified rather than assumed: all clear (0), a new warning
(1, named), an accepted warning that vanished (1, stale pin), and no CLI on
`PATH` (2, refusing to look like a pass).

## User's own words

> "Keep and pin"

Asked to choose between keeping the root `CLAUDE.md` with the accepted warning
pinned, or moving this repository's own note so the validator stops objecting.
