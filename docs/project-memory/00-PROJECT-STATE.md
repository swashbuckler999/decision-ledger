# Project state

**Updated:** 2026-12-29

Read this first. It is a compaction of what is true now, not a history and not
a log: it is rewritten rather than appended to, and every claim in it either
is current or points at the record that holds the detail. There is no line
limit (ADR-0066). `INDEX.md` is the map -- its **By subject** section is the
index, **Cited by** says what already leans on each record.

## What this is

`decision-ledger` — a Claude Code plugin that records every discussion,
decision, rejection, change request and mid-flight pivot as numbered,
append-only files in the repository, and uses hooks to make the recording
happen rather than hoping the agent remembers.

The target it is built against: a person or an agent with no memory of the
originating conversation reads `docs/project-memory/` and is as current as the
author — including knowing which obvious-looking ideas have already been tried
and have already failed.

## Current status

**v0.4.1, released 2026-12-30** — four defects found by running 0.4.0's new
takeover end to end against a real drifted project, one of which overwrote a
committed append-only file because `.ledger.json`'s `notes` said it did not
exist (ADR-0085). `validate_paths.py` now stats every configured path before
any write, the survey is told the notes are not evidence, the additions-only
check covers the whole commit, `scan_project.py` refuses an unrecognised
option, and `build_index.py --adopt` is the stated route for a hand-written
index (REJ-0018).

**v0.4.0, released 2026-12-29** — the compaction brief that points instead
of restating and now computes the linkage manifest (ADR-0077, ADR-0079), the
routing conflict that let a correctly adopted ledger go quiet for three weeks
(ADR-0078), `ledger-takeover`, which is the first operation here that modifies
files it did not create (ADR-0080), the `paths:` field the manifest matches on
(ADR-0081), and the rule that a mistyped glob cannot produce silence
(ADR-0082). Released as `v0.4.0` -- tag, release object and `main` in
agreement, which is what this project now means by released (ADR-0084).

The ledger's own records carry `paths:` only for the twelve written across
0.4.0 and 0.4.1. Every earlier record declares nothing and is matched weakly,
by design -- filling them in is a takeover run, and this project has not had
one.

**v0.3.0, released 2026-12-15** — the token budget, the provenance line,
secret redaction and the concurrency fix (ADR-0071 to ADR-0074), plus the
versioning rule that got them to anyone's machine (ADR-0076).

~~Working skeleton, not yet exercised in anger.~~ Retired on 2026-12-15:
149 records across six projects, 68 of them outside this one. The phrase was
accurate in November and too modest by December.

- Plugin manifest, marketplace entry and layout — done
- Six skills: `decision-ledger`, `cold-start`, `wrap-session`,
  `ledger-adopt`, `ledger-backfill`, `ledger-takeover` — done
- A continuity note for accounts without the plugin — done (ADR-0054)
- Five hooks: SessionStart, PreCompact, PostToolUse, Stop, UserPromptSubmit — done
- Record scaffolding and index generation scripts — done
- Tests — 754 unit checks (`tests/test_hooks.py`), a 25-check twelve-turn
  session replay (`tests/simulate_session.py`), no model needed, and
  `tests/check_manifest_warnings.py`, the manifest gate, which needs the
  `claude` CLI (ADR-0056).
  One of them is a footprint guard: the suite fails if it writes anything
  into this project's own ledger, which it had been doing for two days
  without a single check noticing (ADR-0044)
- The three adoption situations (fresh / undocumented / documented) —
  simulated against sandbox copies, all three now handled
- The three environments (worktree / no git / unusual config) — the
  worktree and odd-config cases have been covered since ADR-0018..0020. The
  **no-git** case was claimed covered and was not: a third install report
  found every Stop-hook protection silently off there, and the orphan guard
  on the briefing dead twice over. Fixed and tested as of 2026-12-12
  (ADR-0047, ADR-0050)
- File states (BOM, pipes in titles, concurrency, unwritable targets) —
  covered (ADR-0022..0024)
- README is a landing page; `docs/AGENT-INSTALL.md` is the agent path
  (ADR-0025). Local machine references redacted from tracked files, though
  not from the repository's **history** (ADR-0021)
- Exercised from an installed copy in a throwaway project; ~927 tokens
  always-on per session, an estimate never checked against real usage
  (ADR-0026, ADR-0030)
- Four live sessions, four sets of defects, all fixed. In order: every script
  path unreachable outside this checkout (ADR-0031); the changelog written
  twice, by script and skill (ADR-0032); the Stop hook reporting pre-existing
  untracked files as this session's work (ADR-0033) and three instructions
  assuming ledger files that do not exist (ADR-0034); and two correct fixes
  colliding so a committed record read as no record (ADR-0035). The third
  also confirmed the central claim unprompted — `wrap-session` found an
  unrecorded decision on its own. The narrative is in JOURNEY.md
- The full write path trialled on copies of three real corpus projects, with
  the originals proved untouched (ADR-0029)
- Skill *selection* simulated in a fresh context; all five `when_to_use`
  fields rewritten (ADR-0030)
- A decisions document is now read into records, not pointed at (ADR-0039)
- Version marker, `check_version.py` and a weekly upgrade notice, with no
  network call (ADR-0040); release notes in `docs/RELEASES.md`
- Two real installs by other sessions found `enable --scope` landing hooks
  user-wide (ADR-0041), a session unable to verify its own install
  (ADR-0042), and outside paths in the activity trail (ADR-0043)
- The suite was writing into the project under test; caught by reading the
  project cold, now guarded (ADR-0044)
- The silent opt-in gate is gone: a project-scope enable now creates the
  ledger itself, and a project that has not opted in is told once instead of
  looking broken (ADR-0045, REJ-0009). Raised by the user, who pointed out
  that a correct install and a broken one looked identical
- **That fix did not work, and an audit on 2026-12-12 found it had never
  worked anywhere.** Six projects enabled at project scope, zero ledgers
  created by the plugin: auto-creation refused in any project that already
  kept notes, which this owner's standing rules guarantee before any plugin
  is installed. One project sat inert for two days. Replaced in 0.2.0 by a
  handover — create or offer, say the plan out loud, keep offering until a
  ledger exists (ADR-0057), with the case decided by age rather than
  filename (ADR-0059), the Stop gate no longer switching itself off
  (ADR-0062) and the mute cleared by an upgrade (ADR-0058)
- **Adoption left files in no defined state**, found in the same project
  while fixing the first. Every discovered file now ends as adopted,
  backfilled or frozen, and an adoption that cannot classify one asks rather
  than finishing (ADR-0061)
- **The briefing was being cut at 160 lines in silence**, with two constants
  disagreeing about the limit (150 advised, 160 enforced). Raised by the user
  objecting to the number; the number was the smaller half of it. One cap now,
  set per project with `"state_max_lines"`, and the overflow reported at
  SessionStart and at Stop with the split named first (ADR-0064, amending
  ADR-0005). This repo's own briefing was 177 lines; it now declares 200
- **A reversed rejection stayed asserted as settled.** Rejections were
  injected with no status filter and no vocabulary existed for a reversal, so
  after one the briefing would tell every session not to propose what the
  project had just adopted. Now `reverses` / `reversed_by` / `status:
  reversed`, an "argued both ways" section, and a Stop-gate check that both
  halves of the link exist (ADR-0065)
- **The cap went entirely**, one day after being made configurable: a briefing
  is a compaction, rewritten rather than appended to, so its size tracks what
  is in flight and not the calendar. `state_max_lines` is opt-in, a 2000-line
  backstop replaces the default, and the user-facing truncation message is
  gone -- there was nothing they could do with it (ADR-0066, superseding
  ADR-0064). Proportionality and growth detection are deferred, not refused
- `INDEX.md` gained **By subject** (from tags nothing had ever read) and
  **Cited by** (the relational fields reversed) -- it was a table of contents
  calling itself an index (ADR-0067)
- Those four defects are one bug at four altitudes: nothing crashed,
  nothing was logged, and an outcome nobody chose was reached because no code
  could express the alternative. The test for a fix here is no longer "does
  it behave correctly" but "could anyone tell if it did not"
- The plugin makes one network request: a published-release check against
  `api.github.com`, four-hourly, two-second timeout, nothing identifying
  sent, `LEDGER_NO_UPDATE_CHECK=1` to switch it off. It reverses the
  no-network promise deliberately (ADR-0060, superseding ADR-0055)
- Installed and enabled at project scope in this repository, with the enable
  verified in `.claude/settings.json` and the user setting left `false`
- Four external reviews of the published repository, triaged claim by claim
  against the source (ADR-0068) and then fixed (ADR-0069). The four were: the
  ledger could be made to write outside the project through a link at the
  default path; compaction instructions reached projects that never opted in;
  a scaffolded record was presented as an accepted decision; and a record
  title went unescaped into YAML frontmatter. Each now has a regression test
  that fails without its fix. One finding of the review was rejected on a
  reading of the source and that rejection was itself wrong within a day --
  the path escape was real, and ADR-0068's Diversions record the correction
  and the two measurement errors that produced it.
  **What remains open from those reviews is the threat model**: nothing has
  decided who may write to a ledger, and that answer governs how much of the
  rest matters
- The briefing is checked for being rewritten, not just for losing lines: a
  briefing that gains lines and loses none for three sessions running is
  reported to the agent as having stopped being a compaction (ADR-0070,
  building the mechanism ADR-0066 deferred). Raised by the user, who observed
  the file was being truncated and appended to rather than briefed
- **The PreCompact brief was growing the context it exists to protect.** An
  external report measured one session's three summaries at 169,400 / 162,134
  / 73,374 characters against 56,955 characters of total tool output: the
  summaries were three times the size of everything they summarised, so the
  session resumed three-quarters full and compacting again freed nothing. The
  brief asked for reasoning to be kept in full with no time bound and no
  exemption for what the ledger already held, so each summary restated the
  records and inherited the last one's lists. The damage scaled with the habit
  the plugin exists to encourage. Fixed in 0.4.1 (ADR-0077); **the field
  measurement that would prove it -- two compactions, second summary no larger
  than the first -- has not been run**
- Published — **yes**, https://github.com/swashbuckler999/decision-ledger (public)

## How it works, in one paragraph

Six skills carry the protocol and the agent invokes them. Which one applies
depends on what the project already has: `ledger-backfill` for a working
project with no notes, `ledger-adopt` for one that keeps its own, and
`decision-ledger` for everything after that. `scan_project.py --propose` says
which, and will not guess at a changelog's order. Five hooks carry
the enforcement and fire whether or not the agent remembers: SessionStart
injects the briefing, PreCompact rescues reasoning before the context is
summarised away, PostToolUse keeps a raw activity trail, Stop notices code that
changed without a record, UserPromptSubmit catches decision-shaped phrasing in
the user's own words.

## Immediate next steps

1. **Run a takeover on a genuinely drifted project.** `ledger-takeover`
   (ADR-0080) is the first operation here that modifies files it did not
   create, and its three constraints are so far upheld only by the skill's own
   instructions. The mechanics were exercised end to end on a constructed
   repository: `git revert` restored the tree byte for byte, `DECISIONS.md`
   came back md5-identical, a second pass found no conflict and nothing stale,
   and the next session's briefing went silent on all three warnings. A
   constructed repository is not the bar. The bar is a real one, with the
   tree committed first, the revert confirmed, **no dated entry anywhere
   altered**, a second run that writes nothing, a following session that says
   nothing about structure, and `.ledger.json` deleted to confirm a human
   with no tooling can still follow the tree.
2. **Measure the cost of consulting a mature ledger, before and after
   `paths:`.** The review's bar is an order of magnitude on "which decisions
   govern this file and what do they require", on a project with 20+ records.
   Half of that answer needs the `summary:` field, which is held back.
3. **Measure two compactions against 0.4.1 on a second project -- met once
   here, not settled (ADR-0083).** The ADR-0077 fix is judged by one thing: run a project to two
   compactions and measure both summaries from the transcript. It holds only
   if the second is not larger than the first. Under 0.3.0 it reliably was.
   Nothing about the fix is proven by reading the brief, and the unit tests
   only assert that the brief says the right things.

   Measured once already, and on this project: 30,991 then 28,699 characters
   across the two consecutive compactions of the session that built the fix,
   which ran the code because this checkout is where the hooks load from. The
   bar is met, by 7.4%, on a sample of one pair -- see ADR-0083 for why that
   is recorded as met-once rather than settled.

   This is a field test rather than an unprovable item. The project the
   evidence came from compacts, and its 0.3.0 baseline is already measured:
   three consecutive summaries of 169,400, 162,134 and 73,374 characters,
   against 56,955 characters of total tool output for the whole session --
   summaries several times the size of everything the tools had returned,
   which is the leak in one number. The order is: install 0.4.1 there, let it
   compact, measure the next summary against those. Write the result into a
   dated record **either way** -- a summary that does not shrink is the result
   most worth recording, and the one a later session will otherwise spend a
   week rediscovering.
4. **Run the item 4 protocol.** The eight rows in `docs/ROADMAP.md`, now nine:
   row 0 brings the installed copy to the commit under test, because the
   first attempt found it fourteen commits behind and row 1 would have
   reported a feature missing that was simply not installed (ADR-0075). This
   project's install is now at HEAD. The rows need four short sessions in two
   scratch projects, and the permission counts in rows 5 and 6 can only be
   observed by the owner.

   The five other projects were first left on 0.1.x, argued as the only field
   evidence of how that version behaves. **Withdrawn the same day, by the
   owner.** Nothing ships from 0.1.1 again, so that evidence answers a
   question nobody will ask, while five live projects record real work
   through a plugin with no secret check, no token measurement and the id
   allocation livelock still in it. The handover half of the argument
   contradicted what this file already said: ADR-0057's handover only fires
   where there is no ledger, all six already had one, and the `no-ledger`
   scratch project is that test.
5. **Verify 0.2.0 in a real project with existing notes.** Install it
   somewhere that already has a changelog, confirm the handover offer appears
   at session start, that it repeats in a second session, and that saying yes
   runs the adoption. The whole of 0.1.1 and 0.1.2's opt-in work passed its
   tests and did nothing in the field; the only check that would have caught
   that is this one.
4. ~~Run one interactive session.~~ **Done** (ADR-0031). Registration is
   **verified** — `claude plugin details` reports all six skills and all five
   hooks, and every hook was driven from the installed copy and behaved
   (ADR-0026). What is still unproven: that the harness *calls* them during a
   real session, and that a skill is ever *chosen* on its own from its
   `when_to_use`. A skill nobody invokes is invisible and no test here can
   detect it.
5. Judge the Stop and UserPromptSubmit hooks on noise — tune or drop
6. Consider submitting to Anthropic's plugin directory once it has real use
   behind it — claude.ai/settings/plugins/submit

## Open questions

- The Stop hook now carries five warnings. Whether that is past the point
  where people wave them through is overdue rather than merely open -- a
  guard that cries wolf is the failure REJ-0004 exists to avoid, and the
  orphan guard already came close during ADR-0069.

- Whether a project should be able to declare **who** may write to its ledger,
  and whether an unreviewed record should be marked in the briefing rather
  than only framed. ADR-0072 settled what the agent may take from the ledger
  -- it informs, it does not authorise -- and deliberately left this part
  open: it needs a second user to exist before it is worth building.

- The decisions-in-force list is injected whole, one line per accepted
  decision, and grows monotonically: ADR-0071 measured ~1,250 tokens for 67
  records against a ~4,800-token total, and there are 80 accepted decisions
  today. Every way of reducing
  it trades against ADR-0002's cold-start guarantee, since a decision not
  injected is one the arriving agent does not know exists. Not yet decided;
  `docs/ROADMAP.md` item 6.

- ~~A machine running the v0.2.0 release is ten commits behind `main` and both
  staleness checks correctly report it current.~~ **Answered, and the premise
  was the fault.** The checks compare version labels and the label had not
  moved while four behaviours landed. From 0.3.0 the version moves whenever
  behaviour moves and a tagged release follows (ADR-0076). ADR-0075's
  sha-recording stays as a developer's diagnostic, not as the remedy.

- Whether an activity-trail entry should exist at all for a tool call whose
  target is outside the project. The path is redacted correctly; the entry it
  leaves says only that something happened somewhere else, and it lands in
  Plan Mode, where no project work is possible. CR-0003, deliberately left
  open until item 4 runs -- fixing it first would remove the evidence.

- Does the Stop reminder earn its place, or does it become wallpaper? There
  are now three warnings on that hook, so the noise question is sharper.
- The orphan guard compares content words line by line, so a sentence that
  survives into a record under different line wrapping is reported as lost.
  Hit while compacting this briefing on 2026-12-15: four of the five reports
  were wrap artefacts, each cleared by rewording or rewrapping the record that
  already carried the substance. A guard that cries wolf teaches people to
  wave it through, which is the opposite of what it is for. Hit again the
  same day while closing the concurrency flake: the substance was genuinely
  in ADR-0074 and the guard still reported two lines, cleared only by
  re-wrapping the record to the briefing's own line breaks. Then a third time,
  on this very bullet: re-wrapping the sentence you are reading made the guard
  report a line whose words were still in this same file two lines further
  down. Three times in one day, and the third was not even content moving
  between files. Not yet decided
  whether to compare on a window of words rather than a line.
- Are the mining weights in ADR-0016 too parochial? They are tuned on one
  developer's 82 projects, the same concern already noted against ADR-0011.
- Is `python` on PATH a safe assumption for installers on Windows?
- **Answered, badly: the ADR-0045 notice did not land.** Not because the
  settings shape changed, but because the auto-create branch it guarded was
  unreachable. ADR-0057 replaces it. The underlying worry stands and is
  sharper now that more rests on it: `project_scope_enabled()` reads a file
  whose shape is Claude Code's, and degrades silently to "not opted in".
  Nothing here would notice.
- Does the four-hourly release check ever get rate-limited, or noticed as
  slow? Six requests a day against sixty an hour per IP says no, but shared
  NAT and CI fleets have not been tried. The fallback is the atom feed
  (ADR-0060).
- 0.2.0 is the first release whose main fix cannot be verified by its own
  tests: whether the handover is actually offered, and accepted, in a real
  project is only observable in a real install.
- `.claude/settings.json` **is committed** (since `bb246f4`) and public, so
  the question is no longer hypothetical: anyone cloning this repository gets
  the plugin enabled for it without asking. Either that is intended for a
  repository that *is* the plugin, or the file comes out. Not yet decided --
  and it is one link of a chain, not a question on its own. Wherever the plugin
  is enabled, the hook injects this ledger's text into the agent's context
  every session and nothing marks that text as data rather than instructions,
  so anyone who can land a markdown file in `docs/project-memory/` can speak
  to every future session. Whether a *clone* is enabled without the user being
  asked is unverified and is the test that sets the severity. The threat model
  above is that question, and `docs/ROADMAP.md` proposes answering it first.
- Four live sessions, four sets of defects, and the rate is not dropping. The
  fourth came from two correct fixes interacting. How many clean runs are
  enough before submitting to the directory?
- The concurrency flake is diagnosed, fixed and closed (ADR-0074):
  a symmetric collision yield in id allocation, and a lock that
  silently stopped being a lock on 5.3% of contended Windows
  acquisitions. Five clean full-suite runs; 10/25/50 writers clean.
  Still untested on macOS and Linux.
- Settled, kept as a trap for the unwary: `claude plugin validate --strict`
  is **expected to fail here**, because this repository is a project and a
  plugin sharing one root. `python tests/check_manifest_warnings.py` is the
  gate (ADR-0056).
- What other environment has this never run in? The last pass found every bug
  by asking that rather than by reading code. macOS and Linux are still
  untested, `python` vs `python3` included.
- Should `00-PROJECT-STATE.md` be generated from the records rather than
  maintained by hand? Currently hand-maintained — see ADR-0005.
- Will projects that raise `state_max_lines` ever split the file, or just keep
  raising it? If limits settle above ~400 lines the cap has stopped being a
  signal and the briefing needs an injected head and an on-demand tail — a
  schema change, not a number (ADR-0064).

## Constraints

Recorded permanently in **[CONSTRAINTS.md](CONSTRAINTS.md)** — read it before
pushing or changing the runtime assumptions. In short: pushing needs
the repo owner's gh account to be active first; Python 3.9+ on PATH as `python`
with no other dependencies; commit identity is repo-local; the repo is public.

This section is a pointer, not the record. Constraints are append-only and do
not live in this mutable file.
