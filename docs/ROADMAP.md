# Roadmap

**Proposed 2026-12-15, against the v0.2.0 reviews. Not yet decided** -- the
product-direction choices below are the owner's to make, and no record commits
the project to them. When one is chosen it becomes an ADR and this file points
at it.

The reviews' own phasing is Phase 0 through 5 (stabilise, safe autonomy,
decision model, local intelligence, duo/team, enterprise). This file keeps
their numbering where it is useful and departs from it where the evidence on
this machine says something different.

## Where the reviews leave us

**Shipped as v0.3.0 on 2026-12-15:** items 1, 2, 3 and 5 below, plus the
versioning rule that got them onto a machine (ADR-0076) — for four days the
label had not moved while all four landed, so every upgrade path reported
installs current. Items 4 and 6 remain, and item 4 now opens with a row 0
that records the running commit.


**v0.4.0, released 2026-12-29,** shipped none of the items below. Its three
defects and its one new capability came from external audit reports written
against 0.3.0, not from this roadmap: the adoption routing conflict, the
compaction context leak, `ledger-takeover`, the `paths:` field and the
manifest built on it (ADR-0077 to ADR-0083). Items 4 and 6 are still open and
are still the next things here.

**Phase 0 closed on 2026-12-15.** Both reproduced findings are fixed with a
regression test each, PreCompact scope is settled, and the suite is 602 checks
(ADR-0069). Nothing in either review's P0 remains open.

The reviews are accurate and the v0.2.0 pair is markedly better than the
December 12 pair: they state the exact archive they read, separate reproduced
findings from proposed capability, decline to claim a full-suite pass they did
not get, and explicitly withdraw the earlier permission-model complaint. Their
roadmap is sound as far as it goes.

## What the reviews did not name

The reviews looked at the plugin. This is about the plugin *plus* this
repository, and it is a chain of three things each of which is fine alone.

1. `.claude/settings.json` is **tracked and public**. It declares the plugin
   enabled at project scope and registers the marketplace it comes from.
   **Checked against the documentation on 2026-12-15, and it is not a silent
   enablement**: committing the entry turns the plugin on for collaborators
   but does not download it, and each one installs it themselves once per
   clone, behind Claude Code's own trust warning about plugins running code.
   A clone of this repository therefore reports the plugin as enabled but not
   installed, and does nothing until someone chooses to install it. This link
   of the chain is answered and closed.
2. The SessionStart hook injects `docs/project-memory/` content into the
   agent's context at every session start -- 18,516 bytes in this repository
   today.
3. **Nothing marks that text as data.** It is injected as prose, and it opens
   with the imperative "Read this first". An agent has no way to tell the
   project's own briefing from a paragraph someone added to it.

What remains, and does not depend on link 1, is this: in any repository where
the plugin *is* installed and enabled, anyone who can land a markdown file in
`docs/project-memory/` can put text into every future session's context. The
documentation sharpens rather than softens it -- project scope exists so a
plugin is "enabled for everyone who works in this repository", so a ledger
with several authors is the designed case, not an edge one. SEC-01 needed a
hostile symlink; this needs a merged pull request.

The blueprint states the principle in one line in section 9 -- "treat
repository ledger content as data, not privileged instructions; contributors
can edit Markdown records" -- and then files it under enterprise data
protection. It is not an enterprise concern. It is the threat model, and it is
the question every other security item depends on: **who may write to a ledger,
and what is the agent entitled to believe from it?** Until that is answered,
"not for use in untrusted repositories" is the honest status, and no amount of
graph or governance work changes it.

## What is actually known about use

Measured on this machine, 2026-12-15, read-only:

| Project | decisions | rejections | change requests | last record |
|---|---|---|---|---|
| Skill Development (the plugin) | 70 | 11 | 2 | 2026-12-15 |
| 3 Candles Entry EA | 16 | 5 | 0 | 2026-12-14 |
| Freelancing Research | 10 | 3 | 3 | 2026-12-09 |
| Market SMC Scanner | 8 | 4 | 1 | 2026-12-10 |
| Volume Footprint Indicator | 4 | 3 | 1 | 2026-12-09 |
| 530 Marking | 0 | 6 | 2 | 2026-12-12 |

149 records across six projects. Two readings of this matter.

**It is genuinely used.** 68 of those records are in projects other than the
plugin's own. The briefing's "working skeleton, not yet exercised in anger" is
now too modest and should be retired.

**It has exactly one user.** Six projects, one person, one machine. There is
no second human, no shared repository, no second machine and no merge conflict
anywhere in the evidence. Every record was written by agents working for one
owner.

Also worth noting: the 0.2.0 handover (ADR-0057) still has not fired anywhere.
Not because it is unreachable this time -- the ADR-0045 condition that made it
dead code is gone -- but because all six projects already had a ledger before
0.2.0 shipped. The feature that 0.2.0 exists for remains untested in the
field, and the next new project is the test.

## Proposed order

Each item says what would show it is done, because a phase without an exit
condition is a wish.

### 1. Answer the threat model -- done 2026-12-15 (ADR-0072) -- and label the injection

The question first, in a record: who may write to a ledger, and what may the
agent treat as authoritative? Then the cheap part of the answer, which is
independent of whichever way it goes: frame the injected briefing so its
provenance is visible, rather than presenting repository text as instructions.
Decide separately whether `.claude/settings.json` should stay tracked.

*Done when:* a record answers the question; injected content carries its
provenance; the README says plainly what a clone of a ledger repository does.

### 2. Make the context cost measurable -- done 2026-12-15 (ADR-0071)

The review's "a line limit is not a token budget" is correct and now has a
number: 18,516 bytes a session, which only grows with the project. ADR-0070
added a check that the briefing is being *rewritten*; nothing measures what it
*costs*. Count tokens, report them, and make the ceiling configurable in
tokens rather than lines.

*Done when:* the injected size is measured and reported in the units that are
billed, with a ceiling expressed in the same units. **Met.** The figure is
~4,800 tokens a session here, `context_cost.py` breaks it down, and
`context_max_tokens` sets a ceiling. What it exposed is the next problem: the
decisions-in-force list is injected whole and grows monotonically, which is
item 6 below rather than part of this one.

### 3. Finish the concurrency question -- done 2026-12-15 (ADR-0074)

There is a live intermittent failure in
`test_concurrent_records_get_distinct_ids`, roughly one run in seven, with id
allocation as the first suspect and the suspicion untested. The external
review's five-writer runs did not reproduce it, which clears nothing, being
the same shape as the test that flakes. The review's wider matrix -- 10/25/50
writers, stale locks, a crash mid-write, a paused process -- is the right
scope, and the flake should be caught by it rather than hunted separately.
Note the deliberate availability trade-off the review quotes: when the lock
cannot be created, the plugin records anyway. That is a choice, and it should
be a recorded one.

*Done when:* the flake is reproduced with its cause named, and the matrix runs
in the suite. **Met, and it was two faults, not one.** Allocation livelocked
because its collision resolution was symmetric (7 rounds in 8 at 25 writers;
ids never collided, so it refused to write rather than corrupting). And
`exclusive` treated a Windows delete-pending `PermissionError` as an
unwritable directory and ran unlocked -- 5.3% of contended acquisitions,
measured, which is the one-in-seven. Allocation is now locked, contention is
retried instead of conceded, `os.replace` retries briefly, and the matrix is
in the suite. Five consecutive clean full-suite runs; 10/25/50 writers clean
by hand. The availability trade-off is kept and is now recorded.

### 4. Validate Plan Mode and count the prompts

Both documents ask for this and neither could do it: it needs a live Claude
Code session, which only the owner can run. It is also the cheapest item here,
and it tests the one design choice both reviews went out of their way to
defend.

*Done when:* the mode matrix is run once and the prompt counts are recorded,
whatever they show.

**The protocol, so it takes minutes.** Everything below is observation; none
of it changes a file. Run each row in a scratch project with the plugin
installed at project scope, and write what you see into a record -- including
a row that shows nothing, which is itself the result.

| # | Do this | Watch for |
| --- | --- | --- |
| 0 | Before anything: `claude plugin update decision-ledger@sayan-skills --scope project`, restart, then confirm the installed entry names the commit under test | The version label alone is not enough -- it did not move across ten commits (ADR-0075). Record the sha beside every row below |
| 1 | Start a session in a project that has a ledger | The briefing arrives, opening with the provenance line (ADR-0072) |
| 2 | Start a session in a project with **no** ledger | The Stop gate still speaks (ADR-0062), and nothing is created unasked |
| 3 | Switch to Plan Mode, then edit nothing and end the turn | Whether the Stop gate fires at all, and whether it nags about unrecorded work that Plan Mode forbade making |
| 4 | In Plan Mode, accept a plan, then let the work run | Whether the briefing or the gate behaves differently either side of the acceptance |
| 5 | In default mode, make one edit and end the turn | How many permission prompts the five hooks cause -- expected zero, since a hook command is not a tool call |
| 6 | Repeat 5 with `acceptEdits` | Same count, or a different one |
| 7 | Run `/compact` in a session with a ledger | The PreCompact instructions arrive (ADR-0057's consent rule applies) |
| 8 | End a session with uncommitted edits and no record | The unrecorded-work warning, once, not once per turn |

Row 0 is not ceremony. The first attempt at this protocol found the
installed plugin fourteen commits behind, with none of ADR-0071 through
ADR-0074 in it: row 1 would have reported the provenance line missing,
truly of the copy observed and falsely of the copy under test (ADR-0075).

Row 3 is the one that matters. Plan Mode forbids edits, so a gate that nags
about unrecorded work in Plan Mode is nagging about work the mode made
impossible -- the REJ-0004 failure in a mode nobody tested. Rows 5 and 6
settle the prompt-count question both reviews defended: the hooks are
`command` hooks run by Claude Code itself, not tool calls, so the expected
answer is zero prompts, and the point of counting is to find out whether the
expectation is true.

The five hooks are SessionStart (`startup|clear|compact|fork`), PreCompact,
PostToolUse (`Edit|Write|NotebookEdit`, async), Stop and UserPromptSubmit.

### 5. Secret redaction before storage -- done 2026-12-15 (ADR-0073)

Listed P1 in the review and unaddressed. The activity trail and the mining
path both read files the user did not choose one by one.

*Done when:* a redaction pass and configurable exclusions exist, with tests
that a planted secret does not reach a record. **Met, with one correction to
the premise.** No hook sees a record's body -- `new_record.py` scaffolds a
title and the agent writes the body itself -- so redaction runs where the
plugin reads (mined commits, scanned documents) and a Stop-gate check covers
the path that cannot be filtered. `never_read` takes globs.

### 6. Decide what the arriving agent is owed

Measuring the context (item 2) made the next question concrete rather than
theoretical: the decisions-in-force list is one line per accepted decision,
injected whole, growing forever -- ~1,250 tokens for 67 records here. Ranking
by relevance, injecting only the recent and the load-bearing, or lazy-loading
by reference all reduce it, and all trade against ADR-0002's guarantee,
because a decision that is not injected is one the arriving agent does not
know exists. That is the cold-start promise itself, so it is a decision for
the owner, not an optimisation.

*Done when:* a record settles what an arriving agent is owed, and the
injection matches it.

## What is proposed and should not be built yet

Not rejected -- the reasoning is good and the day may come. Deferred, with
what would change it.

| Capability | Why not now | What would reverse it |
|---|---|---|
| Typed knowledge graph, SQLite index, FTS5 | The index already answers the questions actually being asked, and every typed node and edge is one more thing that means nothing in plain markdown to someone arriving cold | A retrieval failure that the current index demonstrably cannot fix |
| Decision tree mapping | The record template already carries alternatives, criteria, evidence, the trade-off and the re-evaluation trigger as prose. The gap is structure, and structure is only worth its cost once something traverses it | A second consumer that needs to traverse rather than read |
| Duo / team collaboration | Zero evidence: one person, one machine, no shared repository, no merge conflict in 149 records | One other person using it on one shared repository |
| SSO, RBAC, approvals, central service | Several layers past the first absent user | A team asking for it |
| Impact propagation | Depends on the graph above | As above |

**The tension neither document names.** "Enterprise-grade" and "readable with
nothing installed" pull against each other. ADR-0002 made the ledger plain
visible markdown so that a person or an agent with nothing installed can read
the whole thing; that guarantee is the product, not a presentation choice.
Typed edges, approval states, policy rules and a SQLite index each add
something that is inert in a plain file, and the honest cost of the blueprint's
middle phases is paid in cold-start legibility. That trade-off deserves its own
record before any of it is built, whichever way it is settled.

**On positioning.** The blueprint's "vendor-independent, token-efficient
decision intelligence and governance layer" is a fair description of the
destination. It is not a description of what exists, and adopting the language
before the capability is how a working tool acquires a roadmap it cannot pay
for.
