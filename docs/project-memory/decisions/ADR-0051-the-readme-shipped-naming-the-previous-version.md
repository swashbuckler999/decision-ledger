---
id: ADR-0051
type: decision
title: The README shipped naming the previous version
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: [ADR-0046, ADR-0050]
tags: [release, docs, drift, tests]
---

# ADR-0051: The README shipped naming the previous version

## Discussion

0.1.2 was tagged, pushed, and published as a GitHub Release. The README's
status block still opened:

> **v0.1.1 — early, and specific about why.**

Everything under that header had been rewritten for 0.1.2 — the no-git
paragraph, the 399-check count, the third install report. Only the version
number was stale, and it is the first line a reader sees.

The user found it, in the rendered page, after the release was out.

**Why it got through.** The version lives in two places: `plugin.json`, which
is what the plugin installs as and what `check_version.py` reports, and the
README's prose header, which is what a reader believes they are reading
about. The manifest was bumped as part of the release. The prose was edited
for content in the same session and its header was not re-read, because
nothing in the project reads it — the suite had no assertion that touched it,
and no human re-reads a paragraph they have just written.

This is the third instance of one fact written in two places drifting:

| | The two places | Caught by |
|---|---|---|
| ADR-0046 | `_ledger.DEFAULTS` / `scan_project.LEDGER_DEFAULTS` | an agent adopting into a real project |
| ADR-0050 | the briefing / `git show HEAD:<path>` | a regression test asserting the warning text |
| here | `plugin.json` / the README header | the user, reading the published page |

Each was found by a different accident. None was found by the thing that was
supposed to find it.

## Decision

`test_the_readme_names_the_shipped_version` in `tests/test_hooks.py` reads
`version` from `.claude-plugin/plugin.json`, finds the `> **vX.Y.Z` header in
`README.md`, and asserts there is exactly one and that it matches.

It was verified by breaking it: with the README reverted to `v0.1.1` the
suite reports `400 passed, 1 failed` naming this check, and with the README
correct it passes. Suite: 401 passed, 0 failed.

A troubleshooting row was added to `AGENT-INSTALL.md` in the same change: the
symptom "hooks never fire, and nothing is said" now has a second cause —
a pre-0.1.2 copy in a project with no git — because that is what someone
still on 0.1.1 will search for.

## Reasoning

A release checklist was the obvious alternative and is the weaker one. The
defect is not that the step was unknown; it is that nobody looked. A
checklist adds a step that must be remembered at exactly the moment
everything else is being remembered, and its failure mode is silent and
identical to this one.

The test is cheap, runs in the suite that already runs, and fails loudly
before a tag can be cut. It also follows the lesson of ADR-0050 directly:
assert the **text**, not that something ran without error. A check that only
confirmed a version header exists would have passed throughout this defect.

Why not drop the version from the README instead: the status block's whole
purpose is to tell a reader how early this is and in what specific way. "This
is v0.1.2 and here is what that does not cover" is the sentence. Removing the
number to avoid maintaining it removes the point of the paragraph.

Alternatives:

- **Generate the README header from `plugin.json`.** Rejected: it is one
  string in a hand-written document. A generator would put build plumbing
  into the one file every newcomer reads, to save editing six characters.
- **A release checklist in `docs/`.** Rejected as above — same failure mode
  as the defect it would address.
- **Leave it; a stale number harms nobody.** Rejected. The project's claim is
  that a cold reader can trust the documentation. A reader who sees v0.1.1
  on a page describing 0.1.2's fixes has no way to tell which parts are
  current, and the paragraph directly under it is about what is *not* covered
  — exactly the content where being out of date matters most.

## Cost

One more assertion coupled to the README's wording: changing the status
block's `> **vX.Y.Z` form breaks the suite until the regex is updated. That
is the intended behaviour and the cost is a few minutes at a format change.

It covers one header. Other prose in the README could still go stale — the
check counts, the number of live sessions — and nothing guards those.

## Re-evaluation trigger

A fourth instance of two-places drift, anywhere in the project. Three
different pairs, each caught by a different accident, already argue that the
pattern is structural rather than careless; a fourth would justify a general
pass over every fact stated in more than one place, rather than another
test on the single pair that just failed.

## Conclusion & consequences

- The version is asserted equal between `plugin.json` and the README header
  by the suite. A bump that forgets the README cannot pass.
- Prose that states a fact also held in code is not covered by the fact
  being correct in code. If it matters, assert it.
- The README was corrected to v0.1.2 and pushed after the release; the
  published 0.1.2 tag carries the stale header, and that is not rewritten.

## Diversions & Pivots

**2026-12-12 -- a sixth instance, in a phrasing the pin does not match.** The
test added here counts `**N checks**` and `N unit checks`. The README also said
`**23 more checks, across twelve turns of a replayed session**`, and the replay
had been running 24 for some time. The pin could not see it, so the count drift
this record set out to end simply continued in the sentence next door.

`tests/simulate_session.py` now makes the same self-counting assertion about
its own stated number, last and counting itself. Both counts are now pinned by
the suite that owns them rather than by a reader noticing.

The lesson is narrower than "pin the count": a pin that matches on wording
protects the wording it was written against. The next number stated in prose
and not asserted anywhere will drift too.
<!-- Append-only. Empty at creation. Never edit entries above this line. -->

**2026-12-12 - the tag was moved after all.**

The Conclusion above says the published tag carries the stale header and
"that is not rewritten". That was decided on the reasoning that moving a
published tag breaks anyone who already fetched it. The owner answered: "I
can assure you nobody fetched it."

Checked before acting rather than taking it on trust. Two things came back.
The repository's clone traffic is not nothing - 94 unique cloners over
fourteen days - but the API's daily rows stop two days short of today, so
the hours since the tag was cut are simply not reported, and the owner is
the one person positioned to know. The second fact decided it: `git diff
v0.1.2 40b944c -- scripts hooks skills .claude-plugin` is **empty**. The two
commits ship byte-identical plugin code. Everything that differs is the
README header, a troubleshooting row, a test and these records.

So the worst case for a holder of the old tag is a documentation difference
in code that behaves identically, not a divergent plugin. At that stake the
honest release wins over the immutable ref.

The tag was force-updated in place rather than deleted and recreated, so the
GitHub Release stayed attached to it: still published, still annotated, and
the four record permalinks in its notes - which are pinned to `v0.1.2` -
still resolve, now including ADR-0051 itself, which did not exist at the old
tag.

**What this does not change:** for anyone who did fetch, `git fetch` will not
move an existing tag without `--force`. They keep the old v0.1.2 silently and
no warning ever reaches them. That is the real cost of moving a published
tag, it was paid here deliberately, and it would not be acceptable for a tag
whose commits differed in behaviour.

## User's own words

> "Have you posted the version? If yes, it seems you have forgot to update
> the relevant documents!!!"

Sent with a screenshot of the rendered README, below the fold, where the
status block sits.
