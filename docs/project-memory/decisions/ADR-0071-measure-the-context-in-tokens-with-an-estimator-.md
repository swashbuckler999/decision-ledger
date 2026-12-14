---
id: ADR-0071
type: decision
title: Measure the context in tokens, with an estimator rather than a dependency
date: 2026-12-15
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0002, ADR-0005, ADR-0064, ADR-0066, ADR-0070]
tags: [token-efficiency, cold-start, hooks, measurement]
---

# ADR-0071: Measure the context in tokens, with an estimator rather than a dependency

## Discussion
The external review of v0.2.0 put it in one line: **a line limit is not a
token budget.** The briefing has been governed by a line count throughout --
capped at 160 in silence (ADR-0064), then uncapped with a 2000-line backstop
(ADR-0066), then checked for being rewritten rather than appended to
(ADR-0070). Every one of those is about the file's shape. None of them is
about what a session is charged, which is the quantity the user actually pays
and the only one that constrains how much can be injected.

The number was never measured. Measured now, on this repository: the
SessionStart injection is 18,486 characters, about **4,800 tokens, charged
before any work begins, every session**.

The breakdown is what makes it worth acting on:

| Source | Estimated tokens |
| --- | --- |
| the briefing | ~3,800 |
| decisions in force (67, one line each) | ~1,250 |
| settled rejections (11) | ~190 |
| constraints (headings only, 11) | ~180 |
| change requests (2) | ~36 |

The briefing dominates today. The decisions list is the one that does not
stop: it is one line per accepted decision and it grows monotonically with the
project, forever. At the current rate this repository alone reaches a
four-figure token cost in titles within months, and nothing in the design
prevents it.

## Decision
Measure the injection in tokens, report it, and let a project set a ceiling in
the same unit.

**The estimator.** `estimate_tokens()` in `_ledger.py`, stdlib only: count
words and punctuation marks as roughly a token each, compare against four
characters a token, and take the larger. It is arithmetic on the shapes that
drive a BPE tokenizer -- a path is counted as its dozen pieces rather than as
one word, and a long word costs more than its single piece.

**The measurement is taken where the truth is.** SessionStart records the
estimate of the text it actually assembled, into the per-project state
directory. Nothing else can know it; recomputing elsewhere would measure a
reconstruction.

**Reporting is on demand, not in the context.** `scripts/context_cost.py`
prints the recorded figure plus a breakdown by source. A line in the briefing
saying "this briefing cost N tokens" would itself cost tokens, tell the agent
nothing it can act on, and be wrong the moment it was written.

**The ceiling is opt-in.** `context_max_tokens` in `.ledger.json`, read
exactly like `state_max_lines`. Unset means no ceiling. The Stop gate reports
a session that passed a ceiling the project set, and says to bring it down by
compacting rather than by cutting -- a ceiling met by dropping a live
constraint costs more than it saves.

## Reasoning
**Why an estimate rather than a tokenizer.** A real tokenizer means a
dependency, and the plugin has none by design: it runs inside hooks with a
timeout, in whatever Python is on PATH, and ADR-0002's guarantee is that the
whole thing is readable and runnable with nothing installed. Being wrong by a
fifth in the right unit beats being exactly right in the wrong one. A line
count is not 20% wrong about tokens -- it is not a measure of tokens at all.

**Why not enforce a default ceiling.** ADR-0066 settled that argument and
changing the unit does not reopen it. A big project's context is legitimately
big; a limit nobody asked for cuts something a session needed.

**What this does not claim.** The review asks for per-session relevance
ranking, lazy loading by reference, and a net-token-savings benchmark against
a no-ledger baseline. None of that is here. This decision buys the
precondition for all three: you cannot rank by budget, or show a saving,
without first being able to count. The benchmark in particular needs a
baseline this project has never run.

## Cost
- A fourth warning on the Stop hook, which sharpens the noise question already
  open against it.
- An estimator that will be quoted as though it were exact. The docstring,
  the script's own header and the README all say it is not; someone will still
  screenshot a figure.
- `context_cost.py` computes its breakdown from the ledger as it stands, while
  the headline figure comes from the last real injection. The two can disagree
  when the ledger changed mid-session -- and do, for this very repository
  today. The script says so rather than hiding it, but it is a seam.
- One more key in `.ledger.json` and one more file in the state directory.

## Re-evaluation trigger
Anyone needing the figure to be exact rather than indicative -- a real
budget enforced against a provider's own count, or a benchmark published as
fact. At that point the estimator is not good enough and a tokenizer becomes
worth its dependency, as an optional import that degrades to the estimator
when absent.

Or evidence that the estimator is wrong by much more than a fifth on ordinary
briefings, which would mean the arithmetic is mismodelled rather than
imprecise.

## Conclusion & consequences
The project can now answer "what does this cost" in the unit it is charged in,
and a project that wants a ceiling can set one.

It also makes the next problem visible and dates it: the decisions-in-force
list grows forever and is injected whole. Nothing here fixes that. The honest
options -- rank by relevance, inject the recent and the load-bearing, lazy-load
the rest by reference -- all trade against the cold-start guarantee, because
a decision not injected is a decision the arriving agent does not know exists.
That trade belongs in its own record, and this one does not pre-empt it.

## Diversions & Pivots

## User's own words

> "Token Budget first and then the thread model"
