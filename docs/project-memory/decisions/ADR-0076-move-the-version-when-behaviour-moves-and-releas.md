---
id: ADR-0076
type: decision
title: Move the version when behaviour moves, and release it
date: 2026-12-15
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0040, ADR-0060, ADR-0075]
tags: [release, versioning, upgrade]
---

# ADR-0076: Move the version when behaviour moves, and release it

## Discussion

ADR-0075 established that the installed copy had sat fourteen commits behind
while four features shipped, and concluded that live observations must record
the commit sha. The owner read that and named the actual fault: **"It can't
be v0.2.0. Either v0.2.1 or v0.3.0 - if significant changes happened."**

That is right, and ADR-0075 argued past it. Its reasoning rejected "cut a
release per commit" -- a fair rejection of a question nobody had asked. The
question that mattered was whether a version may stay still while behaviour
moves. Since the v0.2.0 tag, `main` gained token measurement with a new
`context_max_tokens` key (ADR-0071), the provenance line (ADR-0072), secret
redaction with a new `never_read` key (ADR-0073) and the concurrency fix
(ADR-0074). Four behaviours and two configuration keys, all under the label
0.2.0.

Everything downstream then followed from the frozen label, not from any bug
in the checks. `check_version.py` compares version strings and so does
`claude plugin update`, which answered "already at the latest version
(0.2.0)" and declined to move an install from `1cfb6c9` to `98fe599` -- the
behaviour recorded in ADR-0075's diversion, which was read there as an
accepted gap and is better read as this.

## Decision

The version in `.claude-plugin/plugin.json` moves whenever the plugin's
behaviour moves, before the work is pushed, and a tagged release follows:
patch for a fix alone, minor for a new behaviour or a new configuration key.
This release is **0.3.0**. Recording the commit sha (ADR-0075) stands, but as
a diagnostic for developers, not as the remedy for users.

## Reasoning

A version number is the only handle every upgrade path has. The marketplace
clone tracks `main` and the CLI compares labels, so a label that does not
move makes `plugin update` a no-op for everyone -- the author included, as
measured. Recording a sha fixes that for the one person who can read
`installed_plugins.json`.

Alternatives, each of which lost:

- **Leave it at 0.2.0 and rely on sha-recording.** Rejected: it asks every
  user to do what only a developer can, and ADR-0075 already proved the
  developer forgets.
- **0.2.1.** Rejected: a patch says "nothing you can observe has changed".
  Two new configuration keys are observable, and a user reading release notes
  for a patch would not expect to find them.
- **Release per commit.** Still rejected, for ADR-0075's reason: ten releases
  in three days tells a user nothing they can act on. The trigger is a change
  in behaviour, not a push.
- **Bump at the end of a phase rather than per change.** Rejected: that is
  what just happened. The phase ran four days and the label never moved.

## Cost

A version bump and a release note become part of finishing a behavioural
change, not a separate chore -- which is a cost precisely because it is easy
to skip when the work itself feels done. Release notes will outnumber the
changes some readers care about.

## Re-evaluation trigger

A release mechanism that no longer keys on the version string -- content
addressing, or an install that tracks a branch and reports its commit. Then
the label is documentation rather than plumbing and may move more slowly.

## Conclusion & consequences

Version 0.3.0 ships ADR-0071 through ADR-0075. From here, a change to
behaviour is not finished until the version has moved and the release notes
name it, in the same commit as the work -- the same rule this project already
applies to documentation.

ADR-0075 is not reversed. It diagnosed the skew correctly and its row 0 stays
in the item 4 protocol; it simply proposed a developer's remedy for a user's
problem. This is the user's remedy, and it was the owner who said so.

## Diversions & Pivots

**The position this withdrew, in its own words.** ADR-0075 and the briefing
had said, of the version label:

> says 0.2.0 at both points. Accepted rather than closed (ADR-0075): keying
> the notice on a commit sha would speak on every push, and cutting a release
> per commit tells users nothing they can act on. It means a developer's
> installed copy can only be trusted if its sha was checked.

Both halves of that are still true in isolation. What it missed is that the
label itself was the variable, so the choice was never between sha-keying and
per-commit releases.

And of the other five projects, before the owner corrected it:

> project's install is now at HEAD; the other five are deliberately left on
> 0.1.x as the only field evidence of how that version behaves. The rows need
> four short sessions in two scratch projects, and the permission
> counts in rows 5 and 6 can only be observed by the owner.

## User's own words

> Whatever we are working on will be advancement of v0.2.0, right? All will be
> preogression from there.

> Yes and no. It can't be v.0.2.0. Either v0.2.1 or v0.3.0 - if significant
> changes happened!!!!
