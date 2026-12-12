---
id: ADR-0061
type: decision
title: Every file ends the adoption in exactly one of three states
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: [ADR-0009, ADR-0012, ADR-0057, REJ-0006, ADR-0003, ADR-0039]
tags: [adoption, config, handover]
---

# ADR-0061: Every file ends the adoption in exactly one of three states

## Discussion

Found on 2026-12-12 while fixing the silent install, in the same project, and
it is the same shape of defect one layer down.

`.ledger.json` has `adopted`, and everything else is implicit. That one flag
hides two completely different outcomes: "we read its content into records
and it is now closed", and "we never touched it and it is still being written
by hand". The config cannot tell them apart, and neither can a later session
reading it. A file that falls through ends up live beside the ledger **by
default**, and the skill reports the adoption finished.

What happened: the adoption mapped `changelog` onto `CHANGELOG.md` and
`journey` onto `docs/JOURNEY.md`, and correctly declined to map `briefing`
onto a 6.8 KB `STATUS.md` -- different lifecycles, since the briefing is
capped, injected every session and rewritten in place, while the status file
was an append-only log. But "cannot be the briefing" came out as "stays as it
is". `status` is not a key in the written config at all, so the file fell out
of the ledger's model of the project while remaining live. For the rest of
that day the briefing and `STATUS.md` were both maintained by hand, in the
same session, holding the same information in two places.

**A correction that decides where the fix goes.** No ledger script ever wrote
to that file. `status` is not a key the scripts know, the file was never in
`adopted`, and nothing in `scripts/` could have touched it. The entries were
written by hand by the agent doing the work, following the project's own
convention. The scripts behaved correctly throughout: the defect is in what
`skills/ledger-adopt/SKILL.md` tells an agent to do, and in what the config
can express. Looking for a bad write in the Python finds nothing.

The line that produced it, in step 2: create a new briefing file and have it
**point at** the existing status file. "Point at" leaves the old file live
and says nothing about who writes it from then on.

## Decision

Three states, one per file, and an adoption that cannot classify a file asks
rather than finishes.

| State | Meaning | Afterwards |
|---|---|---|
| `adopted` | fills a ledger role nothing else fills | the ledger appends to it, in the file's own style |
| `backfilled` | holds content the ledger needs, in the wrong shape | read into records by `ledger-backfill`, then frozen |
| `frozen` | the ledger already fills its role with something else | never written to again; kept as the historical copy |

**The deciding rule.** A file is adopted when it fills a ledger role that is
otherwise empty. A file is frozen when the ledger already fills that role
with something else. No case-by-case judgement, and no file can be left out,
because every file either fills an empty role or does not.

Six changes, all shipped together:

1. `.ledger.json` carries `backfilled` and `frozen` beside `adopted`. The
   first lists roles; the other two list paths, because they are statements
   about files rather than about roles.
2. `scan_project.py --propose` places every file it discovers, and names any
   it cannot under `unclassified`, with a review line saying the adoption may
   not be reported finished while that key exists.
3. `skills/ledger-adopt/SKILL.md` step 2 is rewritten around the three
   states. "Point at" becomes a freeze plus a redirect.
4. The classification is said out loud at adoption time, per file, in the
   same announcement that distinguishes a new project from one in progress.
5. A frozen file is **not modified** -- no banner inside it saying it is
   frozen. The redirect goes in the briefing and the README's reading order.
6. The briefing gains a "Where new work is recorded" section naming each role
   and its file, so the next session cannot guess wrong.

Beyond the six, one addition: the **Stop hook warns when a session writes to
anything in `frozen`**. ADR-0003 is the reason -- this plugin's own rule is
that a protection which depends on an agent remembering a sentence is the one
that fails, which is exactly how this defect happened.

## Reasoning

**Why a status log is frozen and not "left alone".** Look at what one of its
entries holds: Done, Open, waiting on, next, and a quote. That is a snapshot
of the briefing with a date on it, which makes the file a log of past
briefings. Each of those jobs already has a home -- Done in the changelog,
Open in the briefing itself, why it shifted in the journey. It fills no empty
role, so by the deciding rule it is frozen. Nothing becomes homeless and no
new file is created, which is the point of freezing rather than renaming.

**Why this is not REJ-0006 returning.** REJ-0006 rejected parsing somebody's
prose into records as part of adoption, and it stands: nothing here reads a
file, splits it, or rewrites it. Freezing changes no byte. Backfilling is the
existing `ledger-backfill` skill, invoked deliberately, one document at a
time, on a source whose author already drew the boundaries (ADR-0039). What
is new is that the state is written down instead of being left to inference.

**Why the config and not just the skill text.** Skill text is read once, by
one agent, at adoption time. The config is read by every session afterwards.
A rule that exists only in the skill cannot answer the question a session has
six months later -- "am I allowed to write to this file" -- which is the
question that was answered wrongly by default.

## Cost

Three keys to keep in step instead of one, and a config shape that older
copies of the plugin will not understand. An older copy ignores unknown keys
and behaves exactly as it does today, so the degradation is to the previous
behaviour rather than to an error.

`frozen` is a statement of intent and not a lock. Nothing stops a user or an
agent editing a frozen file; the Stop hook notices afterwards. A lock was not
considered -- the files belong to the project, not to this plugin.

## Re-evaluation trigger

A project where the deciding rule produces an answer its owner disagrees
with -- a file frozen that they consider live. One occurrence means the rule
is too mechanical for real projects and the skill should ask rather than
propose.

## Conclusion & consequences

Amends ADR-0009, which established adoption and the two-state flag: adopt
what exists, own only the briefing. That is still right about what the ledger
owns. What it did not say is what happens to everything it does not own, and
the absence read as "nothing".

## Diversions & Pivots

The first version of this fix was going to be skill text alone, on the
grounds that the defect was in the skill text. That is where the defect was
and it is not where the fix belongs: the next session reads the config, not
the skill.

## User's own words

> "no ledger script ever wrote to the file in question. The scripts behaved
> correctly throughout. The defect is in what skills/ledger-adopt/SKILL.md
> tells an agent to do and in what the config can express. Do not go hunting
> for a stray write in scripts/."

And the principle the three states encode:

> "there is no point create a duplicate - instead adopt, backfill, and keep
> maintaining under our skill instead of the old maintainer ... But the
> initial maintainer will be a duplicate copy only, right till the skill pick
> it up."
