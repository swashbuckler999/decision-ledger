---
id: ADR-0075
type: decision
title: Name the copy that is running, or the observation is about nothing
date: 2026-12-15
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0040, ADR-0058, ADR-0060, ADR-0074]
tags: [tooling, verification, upgrade]
---

# ADR-0075: Name the copy that is running, or the observation is about nothing

## Discussion

The owner asked how to run roadmap item 4, the eight-row Plan Mode protocol.
Before planning the rows, the installed plugin was checked. It was fourteen
commits behind.

| | |
|---|---|
| Repository HEAD | 0.2.0, `1cfb6c9` |
| Installed for this project | 0.2.0 label, **commit `e3c153e`**, 26 Nov |
| Marketplace clone on this machine | `1736eb2`, 12 Dec |
| Other five projects | `6688f72` or `1736eb2` |

Verified in the installed copy's own `scripts/` directory: `PROVENANCE`,
`SECRET_PATTERNS` and `REPLACE_ATTEMPTS` all absent, and `context_cost.py`
not present at all. ADR-0071 through ADR-0074 -- the four items finished the
same day -- were running nowhere.

Row 1 of the protocol watches for the provenance line ADR-0072 added. Run as
written, it would have reported the line missing. That report would have been
true of the thing observed and false of the thing under test, and it would
have gone into a record and been believed. The briefing injected into this
very session has no provenance line for exactly this reason.

**Two mechanisms were supposed to prevent this, and the measurement says why
neither did.**

`check_version.py` answers "is a newer version already on this disk". It
fired once, on 12 Dec at 22:52, announcing 0.1.2 -- the stamp file records
the time and the version. It then muted itself for seven days, keyed on the
version it had announced. 0.2.0 was never downloaded, so the newest version
on disk stayed 0.1.2, the key never changed, and the mute held. **The mute
could only lift once the user had done the thing the notice was asking for.**
Downloading was both the advice and the only release from the silence.

`update_check.py` asks GitHub for the latest published release and would have
seen v0.2.0, published 12 Dec. It exists only in 0.2.0. The fix shipped
inside the version the broken check could not tell anyone about.

A third gap is open and is nobody's bug. `main` is ten commits past the
v0.2.0 tag and `plugin.json` says 0.2.0 at both points. A machine on the
v0.2.0 release is ten commits behind and both checks correctly report it
current, because by their own units it is. The marketplace clone tracks
`main`, so installing from it yields commit `1cfb6c9` still labelled 0.2.0 --
indistinguishable, to either check, from the release.

And the skew was never hidden. The briefing prints the plugin root in every
session, and it read `/0.1.1/scripts` all day. It sat in context through the
work that built all four features and no agent read it as a signal.

## Decision

Any live-session observation of this plugin records the running copy's
version **and commit sha** beside the result, and the installed copy is
brought to the commit under test before the first observation. The item 4
protocol gains a row 0 that establishes both and fails the run if they do not
match.

## Reasoning

The version string is not evidence and this is measured, not argued: it has
not moved across ten commits, four of which changed hook behaviour. Anything
keyed to it inherits that blindness, including both existing checks.

Alternatives, each of which lost:

- **Trust the version label.** Rejected by the measurement above.
- **Make the plugin warn when the ledger it records for is its own source
  and is ahead of the running copy.** Rejected: it helps exactly one
  repository on one machine, and a check that only fires for the author is
  not a feature, it is a note to self with tests attached.
- **Cut a release per commit so the published check catches everything.**
  Rejected: releases are for users, and ten releases in three days tells a
  user nothing they can act on.
- **Key the mute on the commit sha instead of the version.** Considered
  seriously and rejected for now. It closes the trap, but it would speak on
  every commit to `main`, which on a day like this one is five times --
  REJ-0004's failure bought to fix a problem 0.2.0's published-release check
  has already closed for everyone who is not developing the plugin.
- **Read the source in the repository instead of running sessions.**
  Rejected: that is what item 4 exists to stop doing. Reading
  `stop_gate.py` says nothing reads the permission mode; only a live session
  says whether the gate fires in Plan Mode at all.

## Cost

One manual step before any live validation, and it is a step that is easy to
skip precisely because the plugin reports itself healthy while it is skipped.
The briefing still cannot tell a developer that the installed copy is behind
`main`; that gap is accepted, not closed.

## Re-evaluation trigger

A second machine or a second person working on the plugin, which makes "ask
the author which commit was running" stop working. Or any live observation
that contradicts what the source in the repository says -- the first thing to
check then is which copy answered.

## Conclusion & consequences

A behavioural observation carries the identity of the code that produced it
or it is not an observation. The two staleness checks are not wrong and
neither is being changed; they answer "is a newer version on this disk" and
"has one been published", and this machine needed a third question nobody had
asked: **is the code running here the code I am editing?**

The wider shape is worth keeping. Both checks were deliberate, tested and
correct about the danger they named. The mute was deliberate too, added so a
line about upgrading would not open every session -- and it is the mute that
held the machine on November code through the week the plugin changed most.
ADR-0074 ended on the same note from a different direction: a guard can be
correct about the danger it names and still be the thing that fails.

## Diversions & Pivots

**2026-12-15, within minutes of writing this.** The accepted gap confirmed
itself. After committing this record, `claude plugin marketplace update`
fetched the new commit and `claude plugin update --scope project` answered
"already at the latest version (0.2.0)", declining to move the install from
`1cfb6c9` to `98fe599`. It compares version strings, and the string had not
moved. Harmless this time -- the new commit changes only documentation -- but
it is the predicted behaviour arriving unprompted, and the two scratch
projects created for the protocol are now on `98fe599` while the plugin's own
repository runs `1cfb6c9`. Three installs, two commits, one version number.
That is precisely why row 0 records the sha.

**2026-12-15, the owner's correction.** This record treated the frozen version
label as an accepted gap and answered it with sha-recording. The owner named
the actual fault: a version may not stay still while behaviour moves. See
ADR-0076, which bumps to 0.3.0 and makes the release part of finishing the
work. Row 0 and the sha-recording stand; they are a developer's diagnostic,
not the remedy for users, and this record read them as both.

## User's own words

> How to run it? Should I change this thread in plan more and then you run it?

The question that produced this record. Both answers were no, and the second
reason mattered more than the first.
