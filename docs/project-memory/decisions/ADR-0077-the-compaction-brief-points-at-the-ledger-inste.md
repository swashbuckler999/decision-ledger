---
id: ADR-0077
type: decision
title: The compaction brief points at the ledger instead of restating it
date: 2026-12-29
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0003, ADR-0027, ADR-0048, ADR-0046, ADR-0069, ADR-0071, ADR-0072, REJ-0004]
tags: [pre-compact, context-cost, external-review, silent-failure, hooks]
---

# ADR-0077: The compaction brief points at the ledger instead of restating it

## Discussion

An external defect report against 0.3.0 measured what the PreCompact hook
costs. A long session on a project with a ledger sat at 89% of its context
window immediately after a full compaction, and repeated compactions freed
nothing. The conclusion a user draws from that is that compaction is broken.
It was not. The summaries were the weight.

Three summaries from one session, measured from its transcript:

| Compaction | Summary size | Approx. tokens |
|---|---|---|
| 1st | 169,400 chars | ~42,000 |
| 2nd | 162,134 chars | ~40,000 |
| 3rd | 73,374 chars | ~18,000 |

That session's entire tool output -- every command, every file read, every
search result -- came to 56,955 characters. **The summaries were three times
the size of everything they were summarising.** Handed back 42,000 tokens
against roughly 181,000 of room, a session resumes three-quarters full.

The cause is in `INSTRUCTIONS`, which becomes the summary's brief on exit 0.
It said:

> Keep, in full and in the user's own words where possible:
> - every choice made and the argument that produced it, not just the conclusion
> - every option considered and discarded, and the reason it lost
> - every point where the user objected, corrected course, or changed scope
> - constraints discovered, and assumptions still unverified
> - anything agreed but not yet written to docs/project-memory/

The model did as instructed. Three properties made that unbounded:

1. **It asked for what is already on disk.** The plugin's premise is that
   reasoning lives in `docs/project-memory/`; the brief then asked for the
   same reasoning to be carried in context in full. Only the last of the five
   bullets drew the distinction, against four that did not. The better the
   ledger, the more of the summary is a second copy of it.
2. **It had no time bound.** "Every point where the user objected" is a list
   that only grows, and a summary is written from a context that already
   contains the previous summary -- so the lists are copied forward and added
   to. The three measurements are that compounding, visible.
3. **It had no ceiling.** "Keep, in full" with no target, on a mature
   project, reliably produces tens of thousands of tokens.

The `Drop freely` paragraph was working: tool output genuinely was dropped.
The whole defect was in what the hook asked to be **kept**.

What makes it worse than an ordinary performance bug is who it hits. The hook
fires on every project with a ledger, which at user scope is most of a
machine. The failure is invisible and misattributed. And the damage scales
with exactly the habit the plugin exists to encourage: the user who records
decisions, corrections and constraints diligently for months is the user whose
summaries grow largest. The plugin punished its own best users.

## Decision

The brief points at recorded reasoning and carries only what is not yet
recorded. Four changes, all in `INSTRUCTIONS`:

1. **Point, never restate.** Anything already in `docs/project-memory/` is
   carried as its record id and path and nothing else, never quoted,
   summarised or re-argued. An id costs a few tokens; the argument behind it
   costs hundreds, and the reader can open the file.
2. **Bound every "keep" to reasoning produced since the last compaction.**
   Anything older is either on disk, and therefore a pointer, or was lost
   before this hook could reach it. The brief says explicitly not to carry
   forward a previous summary's lists but to re-earn each item.
3. **Label the unrecorded, and flush it first.** Reasoning not yet on disk is
   marked `UNRECORDED` where the summary keeps it, and writing those records
   is the resumed session's first task, before other work -- stated before the
   next task rather than after it. Once in the ledger, reasoning survives
   every later compaction for the price of an id.
4. **State a target of ~15,000 characters, and say what overflow means.**
   Not that the summary should be squeezed, but that reasoning belonging in
   the ledger is still only in the conversation. The overflow is a signal, not
   a budget.

The hook also now reads the unrecorded set off disk rather than asking the
model to recall it: `unrecorded_hint()` reports how many files changed outside
the ledger and how many records were written, from the same session baseline
the Stop gate uses. A session that recorded nothing is told that this summary
is the only copy.

`changed_this_session()` moves from `stop_gate` into `_ledger` so both hooks
read one implementation. ADR-0046 is what a second copy of a rule looks like
six weeks later.

## Reasoning

The two premises were in direct contradiction and only one can hold: either
the ledger is the durable copy of reasoning, in which case the summary should
reference it, or the summary is, in which case the ledger is decoration.
ADR-0003 settled that years of this project's design rests on the first, so
the brief was the thing that was wrong.

Alternatives, each of which lost:

- **Weaken reasoning preservation -- drop a bullet, or ask for conclusions
  rather than arguments.** Rejected outright. The first two bullets are the
  plugin's reason to exist; a summary that keeps conclusions and drops the
  arguments is precisely the failure this hook was written to prevent. The
  defect was never that too much reasoning was kept, only that reasoning
  already on disk was kept twice.
- **Cap the summary by squeezing it.** Rejected: a hard "summarise in under N
  characters" trades the defect for the one above, silently. Under pressure a
  model drops arguments before it drops lists. The cap is a target whose
  overflow means *record more*, not *say less*.
- **Drop the brief entirely and let the harness summarise.** Rejected: that
  is the no-plugin baseline, where the conclusion survives and the argument
  does not. The measurements say the brief is too expensive, not that it is
  worthless.
- **Compute the unrecorded set and inject only that, with no instructions.**
  Rejected for now: the hint is a count, not a judgement about which
  discussions mattered, and a brief that names no priorities leaves the
  summary's shape to chance.
- **Report summary sizes back to the user from `context_cost.py`.** Not
  rejected, deferred. It makes this class of defect self-reporting rather than
  needing a transcript audit, but a hook cannot see a summary's size -- only
  the transcript can -- so it is a separate piece of work.

## Cost

The brief is longer than it was: about 2,400 characters against 900. That is
paid once per compaction and bounded, against summaries measured in tens of
thousands, so the trade is heavily favourable -- but it is still a larger
fixed cost on every compaction in every project.

The summary now depends on record ids being resolvable. A session that reads
`ADR-0031` and does not open the file knows a decision exists and not what it
said. That is the intended trade (ADR-0002's cold-start guarantee is served by
the briefing, not by the summary) and it is a real loss of immediacy.

`unrecorded_hint()` is a count, and a count of changed files is a crude proxy
for whether anything worth recording happened. A session that renames twenty
files and decides nothing is told it has twenty unrecorded changes.

## Re-evaluation trigger

Measured summaries that still grow compaction over compaction after this
change. The mechanism named above would then not be the whole cause, and the
next suspect is the model's own tendency to restate its prior summary
regardless of instruction -- which no wording in a brief can fix and which
would need the hook to say what the *previous* summary already covered.

Also: any evidence that pointing by id loses reasoning in practice -- a
session that cites a record it never opens and then re-decides what the record
settled. That would mean the summary needs a one-line gist per id rather than
an id alone.

## Conclusion & consequences

Released as **0.4.0**: behaviour moved, so the version moves with it
(ADR-0076).

What a unit test can prove here is only that the brief says the right things;
nine assertions cover the four changes and two more cover the on-disk hint.
Whether summaries actually stop growing is observable only by running a
project to two compactions and measuring both from the transcript. The bar the
report set, and the one adopted here, is that **the second summary must not be
larger than the first**. Under 0.3.0 it reliably was.

That verification has not been run yet. Until it has, this record is a fix
with a mechanism and measurements behind the diagnosis, not a fix with
evidence behind the remedy.

## Diversions & Pivots

**A brief cannot instruct a flush it has no hands for.** The report's second
change, taken literally, is to flush unrecorded reasoning to the ledger
*before* summarising, because that is what lets the summary be short. The
session that writes the summary cannot call tools, so at the moment the brief
is read there is nobody who can write a file. Implemented as the nearest thing
that does hold: the summary *labels* what is unrecorded, the resumed session
writes those records as its first task, and the hook itself supplies the count
from disk so the labelling does not depend on recall. The report's intent --
that reasoning reaches the summary once, and is an id thereafter -- is what
the labelling buys; the literal ordering is not available to a brief.

**The report measured one project, one model, one session.** It says so. The
mechanism is legible in the source and does not depend on the project, which
is why it was acted on without a second measurement, but the sizes will vary
with project age and with how much the user corrects course. Nothing in the
report was tested against a patched version.

## User's own words

The constraint that shaped the fix, before any of it was written:

> Do NOT weaken reasoning preservation. The first two "keep" bullets are
> sound and are the plugin's reason to exist. The "Drop freely" paragraph
> already works -- tool output genuinely was dropped. The defect is entirely
> in what is kept.

And on what counts as done:

> reading the new instruction text proves nothing. Run a real project to two
> compactions and measure both summaries from the session transcript. The fix
> holds only if the second summary is not larger than the first.
