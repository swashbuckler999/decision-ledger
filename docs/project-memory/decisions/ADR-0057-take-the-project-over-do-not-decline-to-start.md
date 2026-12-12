---
id: ADR-0057
type: decision
title: Take the project over, do not decline to start
date: 2026-12-12
status: accepted
supersedes: [ADR-0045]
superseded_by: null
related: [REJ-0009, REJ-0006, REJ-0011, ADR-0008, ADR-0009, ADR-0012, ADR-0059, ADR-0061]
tags: [install, hooks, ux, adoption]
---

# ADR-0057: Take the project over, do not decline to start

## Discussion

ADR-0045 said a project-scope enable is consent and the ledger is created on
the next session start -- *unless* the project already keeps notes, in which
case nothing is written and `ledger-adopt` is named once. That exception was
written as a safeguard. In practice it was the whole behaviour.

An audit on 2026-12-12 looked at six projects on this machine with the plugin
enabled at project scope. Automatic creation had fired **zero times**. No
ledger anywhere contained the stub briefing the plugin writes when it creates
one itself; every ledger that existed had been made by hand or by a skill
somebody asked for. Four of them acquired a ledger within minutes of the
install, in the same session, because a person was sitting there doing the
hook's job. In the one project where nobody did, nothing happened for two
days while eight decisions were taken and written by hand.

It cannot fire for this owner by construction. The exception triggers on
changelog, status, journey, decisions, rejections and constraints filenames;
their standing rules require four of those at the start of every project,
before any plugin is installed. The auto-create branch requires that list to
come back empty. The population it fails on is exactly the population that
installs a decision ledger.

Worse, the opted-in-with-notes case did not get its own path. It fell through
to the branch written for an account-wide install: speak once, remember it
forever, never speak again. Those are not the same situation. One is a user
who never asked for this repository to be covered. The other wrote the plugin
into this repository's own settings file and then got the treatment designed
for the first.

## Decision

Three changes in `session_start.py`, and one rule underneath them.

**The rule: "no duplicate" counts maintainers, not files.** What must never
exist is two live systems keeping the same knowledge. The way to honour that
is to take over, not to abstain.

**1. The opted-in-with-notes case gets its own path**, in
`opted_in_without_ledger()`. A project-scope install is consent, and consent
is not withdrawn by the project having a changelog.

**2. What happens depends on whether those notes are history** (ADR-0059
decides which):

- *No notes.* Create the ledger and say so. Unchanged.
- *Notes this session's own scaffolding wrote.* Create the ledger too. The
  originals are hours old, nothing is at risk, and leaving the hooks off is
  the larger harm. Offer the handover in the same breath.
- *Notes that are somebody's history.* Create nothing yet, and offer the
  handover. REJ-0011 records why creating first is wrong here.

**3. Keep saying it every session until a ledger exists.** The once-only
marker applies to the account-wide path only.

**4. The announcement is the plan, in the user's own channel.** It goes in
`systemMessage`, which reaches the user, rather than only in context asking
an agent to relay one line (D4: on 11 December the relayed line reached
nobody). Two shapes, because two situations:

> **New project.** "This project has no history to absorb. A ledger has been
> created and recording starts now."

> **Work in progress.** "This project already has history: *list*. From here
> I will maintain it -- I will keep writing the files that can take it, read
> the rest into records, and from then on those originals are frozen as the
> historical copy. Nothing will be moved, rewritten or deleted. Shall I take
> it over?"

The agent is told to put the offer and act on it **in that session**, not to
name a skill and leave it for somebody to remember.

## Reasoning

**Does REJ-0009's argument against repeating a message cover this case?**
Asked directly, because the brief required an answer either way. It does not.
REJ-0009 rejected silence and kept one guard: a plugin that announces itself
in every repository is a plugin people uninstall. That argument is about a
project the user never named. Its own re-evaluation trigger says the thing
that would **not** reverse it is "the notice being unwelcome once in a
project that genuinely has the plugin on". A project-scope enable is the
strongest signal available that the user wants this here, and the message is
not a nag but an unanswered question -- it stops the moment a ledger exists,
by the user saying yes or by the ledger being created. The nagging REJ-0009
guards against is a plugin that keeps asking after being told no. This keeps
asking because it has not been told anything.

**Why abstaining is not the conservative option.** Declining to create the
ledger does not avoid two maintainers; it avoids having one. The old files go
on being written by hand, the ledger never starts, and the longer that lasts
the larger the handover costs. In the project that exposed this it lasted two
days, and eight decisions had to be reconstructed afterwards instead of being
recorded as they were taken.

## Cost

A project whose owner enabled the plugin at project scope and then decided
against it is asked once a session until they answer. That is the direct
price of not muting, and it is bounded: answering no, or disabling the plugin
for the project, ends it. Repeating a question is a smaller failure than
going silent for two days, which is the failure this replaces.

The split also makes `session_start.py` carry two user-facing messages where
it carried one, and they can drift. Pinned by tests covering both shapes
across two consecutive sessions.

## Re-evaluation trigger

A report of the handover offer appearing in a project where the user did not
enable the plugin at project scope -- that would mean the scope signal is
unsound, and the whole structure rests on it. Or a user saying the repeated
offer is unwelcome *after* answering it, which would mean the stop condition
("until a ledger exists") is the wrong one.

## Conclusion & consequences

ADR-0045 is superseded. Its gate stands, its scope signal stands, and its
reading of "do not duplicate" does not.

`ledger-adopt` is now something the plugin offers to run at the moment it is
needed, rather than a name in a message.

## Diversions & Pivots

The first instinct was to make the detection smarter and leave the branch
structure alone. That would have fixed the owner's case and left the defect:
with better detection, a genuinely old project still falls through to
"speak once, then mute", which is where two days of silence came from.
Detection is the trigger (ADR-0059); it is not the fix.

## User's own words

> "When I said do not duplicate -- I didn't mean what you understood. I meant
> that there is no point create a duplicate - instead adopt, backfill, and
> keep maintaining under our skill instead of the old maintainer - and say it
> out-loud to the user about what we are going to do. ... But the initial
> maintainer will be a duplicate copy only, right till the skill pick it up."

And, on who installs this at all:

> a person who installs this after reading the documentation "is not
> installing it to waste some space in the hard disk"
