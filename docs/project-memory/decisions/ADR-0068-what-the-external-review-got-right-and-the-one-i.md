---
id: ADR-0068
type: decision
title: What the external review got right, and the one it got wrong
date: 2026-12-15
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0044, ADR-0045, ADR-0051, ADR-0057, ADR-0060, ADR-0065, REJ-0007]
tags: [security, review, triage, silent-failure, concurrency]
---

# ADR-0068: What the external review got right, and the one it got wrong

## Discussion
The owner commissioned a review of the published repository from an outside
model and supplied two documents: a technical and security review, and a
phased architecture blueprint. They are kept outside the repository and are
not tracked. The owner's framing was explicit -- enhance the system "without
compromising its existing simplicity, lightweight architecture, autonomy or
token efficiency", and treat the blueprint "as a phased product evolution
roadmap rather than an immediate implementation checklist".

A review is a set of claims, not a set of facts. Every checkable claim was
read against the source rather than accepted, which is the only reason this
record can say which ones hold. What follows is the triage, with the evidence,
because an unrecorded triage means the next session re-reads 60 pages to
reach the same place -- and, worse, inherits the review's own priority
ordering without knowing that one item in it does not survive contact with
the code.

Note on provenance, since it bears on how much weight the document carries:
it cites line numbers, separates what it observed from what it proposes,
restates its own evidence boundary, and **withdraws two claims from its own
earlier edition** -- a "privilege escalation" framing and an overly broad
"shell changes are invisible". It also caught the README check-count
discrepancy independently, which was real and has since been fixed twice
(ADR-0051, and the badge the pin was never reading).

## Decision
Each finding is accepted, reframed or rejected on the evidence, as below. The
review's severity ordering is **not** adopted as given.

**Confirmed, unchanged in the source as of this record:**

- **The opt-in leak.** `scripts/pre_compact.py` prints its instruction block
  at line 40 and only then tests `ledger_exists` at line 42. The plugin is
  installed per account, so *any* project being compacted -- ledger or not --
  receives instructions telling the agent to write records into
  `docs/project-memory/`. This contradicts the opt-in design directly. A
  two-line fix, and it wants a regression test, because nothing here would
  have noticed.
- **A scaffold reads as an approval.** `session_start.py:537` reads
  `.get("status", "accepted")`, and the ADR scaffold is created with
  `status: accepted`. A record with no status, or one still being drafted, is
  presented to every session under the accepted decisions in force. "A
  scaffold is not an approval" is a fair statement of it.

**Confirmed behaviourally, but reframed:**

- **Fail-open.** `guard()` swallowing everything and exiting 0 is deliberate
  and correct: a ledger hook must never break somebody's session. The defect
  is not that it fails open, it is that it fails open **silently**, which is
  this project's own named worst outcome. A health signal fixes it without
  touching the design. The review rates the behaviour; the behaviour is the
  feature.

**Accepted and sharpened -- the most valuable item in either document:**

- **Record-id allocation under contention.** The review is right that the
  sequence is not atomic, and understates what the code already does: it is
  not a bare `O_EXCL`, it re-scans for a different title claiming the same
  number, unlinks and retries. The genuine residual risks are the non-atomic
  create-then-write-then-changelog sequence and a retry loop bounded at
  eight. **This is the best candidate yet for the one-in-seven concurrency
  flake**, which seventeen full-suite runs on 2026-12-12 failed to reproduce
  and which the briefing still records with no candidate cause at all.

**Rejected as stated:**

- **Path containment, rated P0.** This does not match the source. The
  override *is* containment-checked; on failure it falls back to
  `root / DEFAULTS[key]`, a fixed relative path that cannot escape by
  construction. What actually remains is narrower and real: symlink and
  TOCTOU exposure at the default location, and an unsafe override **falling
  back silently rather than being rejected loudly**. The second is a good
  catch on this project's own terms. Neither is a P0 path escape.

**Not a bug, and the deepest question in the document:**

- **Ledger content as a persistent injection surface.** The plugin's entire
  function is injecting repository content into agent context, and that
  content is writable by anyone with commit access. For a solo local tool
  this is near-moot -- anyone who can edit your ledger can edit your code.
  It stops being moot the moment a ledger is shared, or an agent runs
  unattended. The honest move is to decide the threat model and write it
  down; most of the review's P0/P1 list follows from that one choice rather
  than standing on its own.

**On the blueprint.** Its sequencing is right -- harden, then a trustworthy
core, then the graph, then mapping, then enterprise concerns -- and it is
disciplined about labelling targets as proposed. Markdown-authoritative with
SQLite as a rebuildable projection is the correct shape and preserves
ADR-0002's cold-start guarantee.

## Reasoning
**Why the severity ordering is not adopted.** One P0 does not survive being
read against the source, and the two findings that would actually bite a user
today -- the opt-in leak and the scaffold-as-approval -- are not the ones
ranked highest. Adopting an ordering built partly on a misread would spend
the project's attention in the wrong place, and would do it with the
authority of a document nobody re-checked.

**Why the flake candidate outranks everything else here.** It is the one open
question in the briefing with no candidate cause. Every other item is a known
defect with a known fix; this is the only one where the review supplies
information the project did not have.

**The blueprint's reservation, stated plainly.** The project's actual
bottleneck is not retrieval or access control. The briefing's own first line
is "working skeleton, not yet exercised in anger", on a handful of live
sessions, and 0.2.0 exists because a feature that passed all its tests did
nothing in the field for two days. The blueprint's later phases build
substantial machinery for workflows nobody has validated. It is a menu to
revisit after real usage, not a plan to execute.

**The tension the blueprint does not name.** "Enterprise-grade" and "readable
with nothing installed" pull against each other. Every approval state, policy
rule and typed edge is one more thing that means nothing in plain markdown to
a person who arrives cold -- which is the entire promise. That trade-off
needs its own record before any of it is built, not after.

## Cost
Rejecting a P0 from a careful external reviewer on our own reading is a claim
that can be wrong, and if the containment analysis here is mistaken the
consequence is a real path escape left open because this record talked the
project out of looking. The reasoning is written out above in full precisely
so it can be checked rather than trusted.

Accepting the triage also means the review is now *partly* absorbed: three
confirmed defects are recorded and unfixed. A finding that is known and open
is worse than one nobody has read, if it stays that way.

## Re-evaluation trigger
A reproduction of the concurrency flake that is **not** id allocation -- that
would mean the leading candidate recorded here sent the search the wrong way,
and the briefing's "no candidate cause" was the more honest statement.

Or any evidence that a containment override can in fact escape the project
root. One worked example reverses the rejection above.

Or a second reader reaching a different conclusion on the P0: two independent
readings disagreeing about what the code does is itself the finding.

## Conclusion & consequences
The review's confirmed findings are the project's findings now, and its
severity ordering is not. Three defects stand recorded and open: the opt-in
leak in compaction, the scaffold presented as an accepted decision, and the
silent fallback on an unsafe override. The fail-open behaviour is kept by
design and wants a health signal, not a redesign.

Id allocation is now the named first suspect for the one-in-seven flake, and
the briefing's open question should say so rather than saying nothing.

The threat model is the upstream question and is not answered here. Until it
is, any further security work is being prioritised against an unstated
assumption about who can write to a ledger.

## Diversions & Pivots

### 2026-12-15 -- the rejection above is wrong on its second half

Two further documents arrived the same day, reviewing v0.2.0 specifically
rather than the earlier source. They are better: they state the snapshot they
read, separate reproduced findings from proposed capability, decline to claim
a full-suite pass they did not get, and explicitly withdraw the permission-
model complaint, calling `Bash(python *)` an intentional low-friction feature
that should be kept.

**SEC-01 is reproduced, and this record's rejection of it does not survive.**
The reasoning above was right that a configured *override* cannot escape --
it is resolved and containment-checked. It was wrong to carry that conclusion
across to the whole finding. `path_for()` ends `return root / DEFAULTS[key]`
with no check at all, so a symlink at the default ledger location redirects
every write. Reproduced here on Windows with a directory junction, which
needs no administrator rights:

    path_for('briefing') returned  <project>/docs/project-memory/00-PROJECT-STATE.md
    resolved to                    <elsewhere>/00-PROJECT-STATE.md
    inside project?                False
    outside file created?          True

Hooks and scripts trust that path for the briefing, the activity trail, the
index and every record. This record's own trigger -- "one worked example
reverses the rejection" -- has fired, and it fired the same day it was
written. The lesson is narrow and worth keeping: the analysis checked the code
path the review named and did not check the one it did not name. Reading the
source is not the same as running it.

**SEC-02 is real, and both the review's account and a first reading here
overstate different parts of it.** A record title is joined from argv and
dropped straight into YAML frontmatter, so newlines inject keys. Verified.
But the scaffold writes every key it cares about *after* the title, and this
parser takes last-wins, so the injected values are overwritten: an injected
`status: superseded` ends as `accepted`, and an injected `reversed_by` into a
rejection ends as `null` because the rejection scaffold emits that key too.
What is left today is a malformed file with duplicate keys that this parser
tolerates. It becomes a live forgery the moment any of three things change:
the scaffold stops emitting a key, a real YAML parser replaces the flat one,
or a field is added that the scaffold does not also write. That invariant is
load-bearing and written down nowhere, which is this project's own named
failure mode.

**Two results of mine in reaching that were invalid, and are recorded because
the conclusions were briefly wrong.** `frontmatter()` takes a `Path` and I
passed strings; the `except` returned `{}`, and I read that as (1) every one
of the 79 records in this ledger being unparseable and (2) an ordinary colon
in a title breaking frontmatter. Both were artefacts of the bad call. Checked
again with `Path`: all 79 records parse, and a colon is harmless because the
parser partitions on the first one. A fail-closed parser would have made the
mistake impossible to miss -- which is the same argument this record makes
about silent fallback, arriving from the other direction.

**The concurrency note is weakened, not refuted.** The new review ran five
writers ten times with no duplicate ids, no lost changelog entries and no
leftover temp files. That is the same shape as the test that flakes here one
run in seven, so it neither reproduces the flake nor clears id allocation. The
briefing keeps the suspect and should say the suspicion is untested.

**On the blueprint's second edition.** Better framed: four deployment
profiles around one core rather than four products, and proposed capability
labelled as proposed throughout. The reservation above stands unchanged, and
so does the tension -- every typed edge, approval state and policy rule is one
more thing that means nothing to someone reading the directory cold.

## User's own words
> The said two PDFs are saved under 'audit' folder. ... Please note the audit
> folder and all its content will be gitignored.

And on how the blueprint is to be read:

> treat the enterprise blueprint as a phased product evolution roadmap rather
> than an immediate implementation checklist
