---
id: ADR-0046
type: decision
title: Two defaults tables drifted on the briefing path
date: 2026-12-05
status: accepted
supersedes: []
superseded_by: null
related: [ADR-0019, ADR-0041]
tags: [scanner, config, install, drift]
---

# ADR-0046: Two defaults tables drifted on the briefing path

## Discussion

`scripts/_ledger.py` and `scripts/scan_project.py` each hold a full table of
the ledger's default paths. Eight of the nine keys matched. The ninth did not:

| | `_ledger.DEFAULTS` | `scan_project.LEDGER_DEFAULTS` |
|---|---|---|
| `briefing` | `docs/project-memory/00-PROJECT-STATE.md` | `docs/project-memory/00-BRIEFING.md` |

Everything else in the project agrees with `_ledger.py`: `STATE_FILE`,
`AGENT-INSTALL.md`, and `INSTALL.md` all say `00-PROJECT-STATE.md`. The
scanner was the lone outlier — but the scanner is what writes `.ledger.json`
during adoption, so its value is the one that ends up configured.

**The failure that follows is silent.** An agent runs the scanner, writes the
config it printed (`briefing: 00-BRIEFING.md`), then reaches step 5, which
said in so many words: *"Create `docs/project-memory/00-PROJECT-STATE.md`."*
Do both and the briefing exists at a path the hooks never read. `stop_gate`
warns about a missing briefing on every turn, forever, with a perfectly good
file sitting beside it — and nothing anywhere says the two names differ.

Found adopting into a real project. That install survived it only because the
agent trusted the scanner's output over the page's hard-coded filename; the
other choice was equally available and would have been quietly wrong.

## Decision

The scanner's `briefing` default becomes `00-PROJECT-STATE.md`, so both
tables agree, with a comment naming the mirror, saying why the import is not
possible, and pointing here.

**And step 5 stops naming a filename.** It now says to create the file
`paths.briefing` names *in the config you just wrote*, gives the default only
as an aside, and says why: the hooks read the configured path, so a briefing
anywhere else is invisible to them.

## Reasoning

Changing the string alone would fix this instance and leave the mechanism.
The durable half is step 5: once the page tells the reader to read the path
out of the config, a future drift in either table cannot produce a briefing
the hooks ignore — the config and the file agree by construction, whatever
the defaults say.

Why `_ledger.py`'s value won: it is what the hooks actually read at runtime,
and three of the four sources already matched it. Changing one scanner string
is smaller than changing a runtime default, `STATE_FILE`, and two install
pages.

Alternatives:

- **Import `_ledger` into the scanner.** Rejected: the scanner is documented
  as standalone and read-only and runs before a ledger exists. Coupling it to
  the runtime module to save nine lines trades a real property for a small
  one.
- **Generate both tables from one file.** Rejected as over-built for nine
  keys that change rarely; the comment plus this record is proportionate.
- **Leave it and document the difference.** Rejected: the whole defect is that
  nothing surfaced the difference, and a note in a file nobody reads at the
  moment of choosing is the same failure again.

## Cost

The duplication stays, so it can drift again. Mitigated only by a comment and
this record, which is weaker than a test. A test asserting the two tables are
equal would close it properly and is not written — `scan_project.py` would
have to be importable by the test suite, which it is, so this is a gap rather
than an impossibility.

Projects that already adopted with `00-BRIEFING.md` in their config are
unaffected: an explicit config always wins, and nothing migrates.

## Re-evaluation trigger

A second key drifting between the two tables. Two instances make the comment
insufficient and justify the equality test, or generating one from the other.

## Conclusion & consequences

- `scan_project.LEDGER_DEFAULTS` mirrors `_ledger.DEFAULTS`. Change one,
  change the other.
- No instruction names the briefing by filename. Name `paths.briefing`, and
  read it from the project's config.
- An explicit `.ledger.json` always wins over either table.

## Diversions & Pivots

<!-- Append-only. Empty at creation. Never edit entries above this line. -->

**2026-12-05 — the gap in the Cost section is closed.**

That section said an equality test "would close it properly and is not
written". It is written now, in the same session:
`test_the_two_defaults_tables_agree` in `tests/test_hooks.py` loads both
modules by path and asserts every key matches, plus that `briefing` agrees
with `STATE_FILE`. Suite: 354 passed, 0 failed.

So the duplication is now guarded by a test rather than by a comment, and the
re-evaluation trigger above — a second key drifting — would be caught rather
than noticed. The trigger stands anyway: a second drift still argues for
generating one table from the other.

## User's own words

n/a — found by an agent adopting the ledger into a real project. The
instruction was only to update the plugin once more.
