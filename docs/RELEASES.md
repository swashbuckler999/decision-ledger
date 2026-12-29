# Releases

What changed in each version, for people using the plugin. For the reasoning
behind each change, follow the record it links to — every entry here has one.

## How to check which version you have

```powershell
python "<plugin>/scripts/check_version.py"
```

It prints the version in use, whether a newer one is already on disk, and the
commands to switch. It makes **no network request** — it reads only Claude
Code's own plugin cache, which you refresh yourself.

Find `<plugin>` with `claude plugin details decision-ledger`; it is typically
`~/.claude/plugins/cache/sayan-skills/decision-ledger/<version>`.

## How to upgrade

```powershell
claude plugin marketplace update sayan-skills
```

```powershell
claude plugin update decision-ledger@sayan-skills
```

The first fetches the latest catalogue; the second switches your installation
to it. Your ledger files are never touched by an upgrade — they live in your
project, not in the plugin.

## How you find out a new version exists

Three ways, in increasing order of effort:

- **It tells you.** Once a week at most, the session briefing says in one
  line that a newer version exists — either one already on your machine but
  not in use, or one published since. It will not act on it or upgrade
  anything.
- **Ask.** Run `check_version.py` above, any time, for what is on your disk;
  `update_check.py` for what has been released.
- **Watch the repository.** Releases are tagged at
  [swashbuckler999/decision-ledger](https://github.com/swashbuckler999/decision-ledger).

---

## 0.4.1

**Four defects found by running the new takeover against a real drifted
project, one of which cost a file.**

### A note is not evidence

`.ledger.json` has a `notes` field: free text, written by whoever adopted the
ledger, validated by nothing and **read by no runtime code**. A takeover
survey trusted a note saying a file did not exist. It did — committed five
weeks earlier, declaring itself append-only — and the run wrote over it.

The additions-only verification passed at that same moment, correctly, across
all 25 records, because it was filtered to the record directories and the
overwritten file sat at the configured `constraints` path, outside the filter.
The guarantee was verified and broken in one commit.

Three changes, each useful on its own:

- **`validate_paths.py`** stats every path the config claims and reports it
  present, absent, or the wrong kind of thing — and prints `notes` underneath,
  labelled as a comment that nothing reads or checks. It runs as the survey's
  first step, before any write, and it never creates what it expected to find.
- **The survey establishes what exists from `ls` and `git log`, never from
  `notes`.** Written into the skill in as many words.
- **The additions-only check covers the whole staged commit.** Any deletion in
  any ledger-owned file — the briefing, the changelog, the constraints file —
  stops the run.

### The takeover's first documented command could not run

`scan_project.py --survey --project "<root>"`. That script takes its project
as a positional path and recognised exactly two flags, so `--project` became
the path and the run died with `FileNotFoundError: '--project'` at step one.

Fixed, and the class closed with it: the script now **rejects an unrecognised
option** with a usage message instead of treating it as a path, and a new test
extracts every command printed in every SKILL.md and runs it against a fixture.
A documented command that the script refuses is now a test failure rather than
something you find by running it.

### The index step had no route

`build_index.py` refuses to overwrite an `INDEX.md` without its generator
marker — right, and the project it fires on is exactly the one a takeover is
for. The advice on offer was "move or rename it first", which contradicts the
rule that a superseded file is kept.

**`build_index.py --adopt`** is the route: it keeps any prose above the first
table, replaces the hand-maintained tables, and writes the marker so later
rebuilds are ordinary. The guard is unchanged for every other caller. Renaming
was rejected — it leaves a project with two maps and the stale one has the
familiar name.

### A path is named only when it is there

`rel_path` returned the conventional filename when a key resolved to nothing,
which invents a pointer. It now returns nothing, and callers say which they
want: `rel_path_or_default` to name a file to **write**, `rel_path_present` to
name one to **read**.

The symptom reported alongside this — a briefing telling every session to read
a constraints file the project did not have — **did not reproduce**: tested
with no key, with a key pointing at a missing file, and with an adopted file
under another name, the briefing named a constraints file only when one
existed. That guard has been in place all along. The likely cause of the
observed symptom is the overwrite above: the file existed, which is why it
could be overwritten.

### Still true after the change

Re-verified, not assumed: the drift diagnosis still names the conflicting
instruction file, the staleness and structure signals still fire, a takeover's
commit still shows zero deletions across the whole commit, a fresh briefing
after the run is silent on all three signals, and `paths:` still matches
exactly.

## 0.4.0

**Three defects, one of them silent for three weeks, and the first
measurement of the one that mattered most.**

### Adoption closed a store it could not redirect

An external report measured a project that adopted the ledger correctly in
November. Its existing decisions document filled a role the ledger fills
better, so adoption marked it closed. The project's own `CLAUDE.md` still
routed decisions to that document -- and `CLAUDE.md` is injected into every
turn, while `.ledger.json` is read by no runtime code at all.

| | |
|---|---|
| Adopted | 25 Nov |
| Last numbered record | 7 Dec |
| Decisions still landing in the closed store | daily, for three weeks after |
| Anything that reported it | nothing |

The index resolved, the hooks fired, the briefing was injected. Every surface
reported healthy while the ledger received nothing.

**Never close a store you cannot redirect.** Four surfaces now check:

- **At adoption.** The scanner reads every `CLAUDE.md` and `AGENTS.md`,
  nested ones included, for lines naming a path the proposal would close, and
  refuses the config until either the exact instruction-file edit is approved
  or the store is left open read-only.
- **At session start.** The same check against whatever the config marks
  frozen, naming the file and the line, above the project state -- because
  everything below it is stale by an unknown amount while the routing is wrong.
- **Staleness.** The newest record's age against the commits since it. Past
  seven days and ten commits the briefing says both numbers. That one line
  would have caught this on day one, and catches every other cause too.
- **At the Stop gate.** The conflict is named instead of the generic "nothing
  was recorded", which invites dismissal when records plainly *were* being
  written -- somewhere else.

See [ADR-0078](project-memory/decisions/ADR-0078-never-close-a-store-you-cannot-redirect.md).

### Takeover, for the projects already drifted

A detector fixes the next occurrence and nothing for the existing ones, and
every project adopted under an affected version is already in that state. A
half-owned ledger produced two stores, contradictory routing and no authority
anywhere: **partial ownership is worse than either full ownership or none.**

The new `ledger-takeover` skill takes a project's documentation over -- survey
with numbers, a plan with the exit stated, questions only where the files
cannot decide, then one revertible commit. Three constraints bound it:

- **A skill, not a hook.** A hook gets one shot at stdout and no reply, so it
  can never ask a clarifying question. The hooks only detect drift and name
  the command, which removes the unattended-migration hazard structurally.
- **Reorganise structure, never rewrite content.** Every dated entry keeps its
  date and its exact words; an entry that must move, moves whole.
- **One commit, clean tree, fully revertible.** It refuses a dirty tree, and
  says `git revert <sha>` undoes the run before you approve it.

Backfill inside a takeover stays opt-in: by default one record pointing at the
drift window, because mechanically converting a month of entries produces
volume, not memory.

**Your ledger is not migrated by this update.** `.ledger.json` now records a
`structure` version. If it matches the installed plugin, the briefing says
nothing at all -- silence is the correct output for a healthy ledger. If it is
behind, you are told once, given the command, and left alone. Nothing is
restructured without you invoking it, and a takeover that finds nothing to
change writes nothing.

See [ADR-0080](project-memory/decisions/ADR-0080-the-ledger-takes-over-documentation-or-it-does-n.md),
with REJ-0012 to REJ-0016 recording what was turned down: unattended takeover
on update, mechanical full backfill, a structure line on every healthy
session, narrow repair without takeover, and rewriting a dated entry to fit
the template.

### The compaction brief was growing the context it exists to protect

An external report measured the compaction summaries on a long session in a
project with a ledger: 169,400 characters, then 162,134, then 73,374 -- about
42,000, 40,000 and 18,000 tokens. That session's entire tool output, every
command and file read and search result, came to 56,955 characters. **The
summaries were three times the size of everything they were summarising.**
Handed back a 42,000-token summary, a session resumes three-quarters full, and
compacting again frees almost nothing. The symptom reads as "compaction is
broken" and has no visible connection to a plugin.

The cause was the brief this plugin gives the summary. It asked for reasoning
to be kept *in full*, with no time bound and no exemption for reasoning
already written to `docs/project-memory/` -- so each summary restated the
ledger, and, being written from a context that already held the previous
summary, inherited and extended its lists. The damage scaled with the habit
the plugin exists to encourage: the more diligently a project recorded its
decisions, the larger its summaries grew.

**Reasoning preservation is not weakened.** What changed is what happens to
reasoning that is *already recorded*:

- **The brief points instead of restating.** Anything in
  `docs/project-memory/` is carried as its record id and path -- never
  quoted, summarised or re-argued. An id costs a few tokens; the argument
  behind it costs hundreds, and the reader can open the file.
- **Every "keep" is bounded to reasoning produced since the last
  compaction.** Older reasoning is either on disk, and so a pointer, or it was
  lost before the hook could reach it. The brief says explicitly not to carry
  a previous summary's lists forward but to re-earn each item -- that
  compounding was the defect.
- **Unrecorded reasoning is labelled, and written first.** What is not yet on
  disk is marked `UNRECORDED` in the summary, and writing those records is the
  resumed session's first task rather than a later one. Reasoning reaches a
  summary once; after that it survives every compaction for the price of an id.
- **The hook reads the unrecorded set off disk** instead of asking the model
  to recall it, using the same session baseline the Stop gate uses: how many
  files changed outside the ledger, how many records were written. A session
  that recorded nothing is told that the summary is its only copy.
- **A size target of about 15,000 characters**, with overflow stated as a
  signal rather than a budget: going over does not mean the summary should be
  squeezed, it means reasoning that belongs in the ledger is still only in the
  conversation.

The brief also no longer asks the model to *remember* which records govern
the work in flight. The hook computes that from the records on disk against
the files this session touched, and prints it:

```
Records in force for the work in flight:
  ADR-0019  The schema ships as a committed migration
  REJ-0001  Unofficial bridges, rejected
```

Accurate rather than recalled, bounded by a cap, and incapable of compounding
across compactions. The remaining prose asks only for the four things no
repository can give back: linkage the manifest missed, live task state,
reasoning not yet recorded, and this session's negative results. Where the
ledger behind it has gone quiet, the manifest says so instead of printing a
confident, out-of-date list.

See [ADR-0077](project-memory/decisions/ADR-0077-the-compaction-brief-points-at-the-ledger-inste.md)
and [ADR-0079](project-memory/decisions/ADR-0079-the-compaction-brief-computes-the-linkage-manife.md),
which also record what was rejected -- weakening reasoning preservation, and
capping the summary by squeezing it rather than by recording more.

### Records now say what they govern

Nothing in the schema connected a record to the code it constrains, so the new
manifest had to infer which records were in force from a record's own text.
That is the guesswork the manifest exists to replace. Measured on a project
with 25 records: 204 KB in total, about 51,000 tokens, while the index carries
only id, title, status and date — so an agent that wants to be correct opens
bodies, and three relevant records cost about 4,000 tokens to consult.

Every record now carries `paths:` in its frontmatter:

```yaml
paths: [scripts/**, docs/schema.md]
```

- **The manifest matches on it exactly.** A record whose `paths:` cover a file
  the session touched is a fact; one whose `paths:` cover none of them is
  excluded, rather than guessed back in because it happens to mention the
  filename.
- **It degrades on day one.** No project has a single record carrying the
  field yet, so a record without it is still matched on its text and marked
  `?`, with one line saying what that means. A manifest that required the
  field would read as broken rather than as incomplete.
- **The gate asks for it at write time** — for records written in that
  session only, never the whole ledger at once.
- **A scope that matches nothing is surfaced.** Either the code moved and the
  globs should follow it, or the decision is spent and its status should say
  so.
- **Filling the field in across an existing ledger is a takeover operation.**
  It is metadata, not entry text, so it breaks no promise about rewriting
  entries — but it touches every record, so it is proposed, approved and
  committed once, with a diff check that each record file gained exactly one
  line. No hook and no ordinary session does it.

See [ADR-0081](project-memory/decisions/ADR-0081-records-declare-the-paths-they-govern.md).

### A mistyped glob cannot produce silence

Matching a record's declared `paths:` exactly is right for a correctly
declared record and a silent failure for a mis-declared one: a record
declaring one subtree, whose body names a file in another, would be dropped
where the weaker text matching would have found it. A glob list is hand-typed,
so the new field was at its worst on the records most likely to be wrong.

Where a record's declared scope excludes every file in flight **but its own
text names one of them**, the manifest now reports the disagreement:

```
  possibly mis-declared, and excluded only by its own `paths:`: ADR-0002
```

It is not promoted into the list — a record saying it does not govern a file
is not evidence that it does — and it is said even when nothing else matched
at all, which is the case where silence would be a confident lie.

The cap now states its ordering and prints what it hid: declared scopes first,
then the most specific scope, then newest, and `showing 12 of 20` rather than
trailing off. A silent truncation inside a mechanism built to stop things
being lost is the wrong failure mode.

See [ADR-0082](project-memory/decisions/ADR-0082-a-mistyped-glob-must-not-be-able-to-produce-sile.md)
and [REJ-0017](project-memory/rejections/REJ-0017-falling-back-to-text-matching-for-a-record-its-o.md).

### The first measurement, not just the claim

The brief fix is judged by one thing: run a project to two compactions and
measure both summaries from the transcript. It holds only if the second is not
larger than the first.

The hooks in the development checkout load from that checkout, so the session
that built the fix was the first session running it. Measured from its own
transcript: **20,602 characters before the fix, then 30,991 and 28,699 across
the two compactions after it.** The second of the consecutive pair is not
larger than the first — a fall of 7.4%, where the old behaviour reliably grew.

Recorded as met once rather than settled: one pair, one project, a small
margin, and a project whose subject matter is the brief itself.
See [ADR-0083](project-memory/decisions/ADR-0083-the-first-measured-compactions-under-the-new-bri.md).

### What is not yet proven

Two things in this release are shipped on their design rather than on
evidence, and both are named here rather than left to be discovered:

- **Whether summaries stop growing.** Unit tests can only check what the brief
  says. The bar is two compactions in a real project with both summaries
  measured from the transcript, the second no larger than the first. That
  measurement has not been made against this version.
- **Whether a summary stops growing on a project other than this one.**
  Measured once here and it passed, by 7.4% (ADR-0083). The baseline still
  worth beating, from a session under 0.3.0 on a much larger project: three
  consecutive summaries of 169,400, 162,134 and 73,374 characters, against
  56,955 characters of total tool output for the entire session. The result
  gets a dated record whichever way it goes — a summary that does not shrink
  is the result most worth recording.
- **Whether `paths:` makes consulting a mature ledger cheaper.** The target
  is an order-of-magnitude cut in the tokens needed to answer "which decisions
  govern this file, and what do they require", measured on a project with 20
  or more records before and after. The second half of that question needs a
  one-line `summary:` field, which is deliberately not in this release.
- **Whether a takeover is safe on a genuinely drifted project.** The
  mechanics were exercised end to end on a constructed repository -- the
  revert restored the tree byte for byte, no dated entry's text changed, a
  second pass had nothing to do, and the next session's briefing went silent
  -- but a constructed repository is not the bar. Running it on a real one is
  the next thing to do.

Nothing in your ledger is changed or migrated by installing this version.

---

## 0.3.0

**Four things it now does that it did not, and a version number that moves.**

- **The session context is measured in tokens, not lines.**
  `scripts/context_cost.py` breaks down what the briefing costs and
  `context_max_tokens` sets a ceiling in the unit that is actually billed.
  The counts are estimates -- the plugin ships no dependencies, so it does no
  real tokenization -- accurate enough to decide what to compact and not
  accurate enough to bill anyone (ADR-0071).
- **The injected ledger says where it came from.** The briefing now opens by
  stating that everything below is read from files in the repository, that it
  tells you what was decided and why, and that it cannot authorise an action
  the user has not asked for. Nothing is filtered or hidden: a planted record
  is still shown, because you can only review what you can see (ADR-0072).
- **Secrets are masked where the plugin reads, and checked where it cannot.**
  Mined commit bodies and scanned document excerpts are redacted at the
  source; the Stop gate names a changed record that looks like it carries a
  credential, without repeating the value. `never_read` takes globs. No hook
  sees a record's body, so there is no filter on the way in and the gate says
  so plainly, including that the credential needs rotating anyway (ADR-0073).
- **The intermittent concurrency failure is fixed, and it was two faults.**
  Id allocation livelocked because its collision resolution was symmetric,
  and the file lock treated a Windows delete-pending `PermissionError` as an
  unwritable directory and carried on unlocked -- measured at 5.3% of
  contended acquisitions, which was the one-in-seven. Allocation is now
  locked, contention is retried rather than conceded, and the wider matrix
  runs in the suite (ADR-0074).

**Upgrading matters more than usual for this one.** Until now the version
label had not moved since 0.2.0 while all four of the above landed, so
`claude plugin update` reported you were current when you were not. The label
now moves whenever behaviour moves (ADR-0076). If you installed 0.2.0 at any
point, you do not have the four changes above.

---

## 0.2.0

**It starts by itself now. Until this version, it never had.**

An audit of six projects on one machine, all with the plugin enabled at
project scope, found that it had created a ledger automatically **zero
times**. Every ledger that existed was made by hand or by a skill somebody
asked for — four of them within minutes of the install, in the same session,
because a person was there doing the plugin's job. In the one project where
nobody did, five hooks sat loaded and inert for two days while eight real
decisions were taken and written out by hand.

The cause was one condition: auto-creation refused to run in any project that
already kept notes of its own. For anyone whose habit is to create a
changelog and a status file at the start of a project — which is to say,
anyone who would install a decision ledger — that condition is never
satisfied, and the feature was unreachable by construction.

**If you installed 0.1.1 or 0.1.2 and nothing happened, this is why.**
Upgrading is the fix, and the notice that was muted in those projects is
released by the upgrade.

- **A project-scope install is treated as consent, and the plugin takes over
  rather than declining to start.** Where a project has notes of its own it
  now says what it is going to do — keep writing the files that can take it,
  read the rest into records, freeze the rest as the historical copy, move
  and rewrite nothing — and offers to do it there and then. The offer repeats
  every session until a ledger exists, instead of being said once and
  forgotten.
  See [ADR-0057](project-memory/decisions/ADR-0057-take-the-project-over-do-not-decline-to-start.md).
- **It can tell a scaffold from a history.** Detection read filenames and
  nothing else, so a `STATUS.md` written sixty seconds ago and eight months
  of maintained notes were the same thing. It now uses modification times,
  file size and the age of the repository's first commit — all of them cheap
  enough for a hook with a timeout.
  See [ADR-0059](project-memory/decisions/ADR-0059-tell-a-scaffold-from-a-history-by-age-and-size.md).
- **What the plugin is doing is said to you, not relayed.** The explanation
  now goes in the message you see, rather than only in a note asking the
  agent to mention it in passing. On the day the defect happened, the relayed
  line reached nobody.
- **The Stop gate no longer switches itself off where it is needed most.** It
  used to return silently when a project had no ledger — so a failure to
  create one disabled every protection at once, including the one whose job
  is to notice a session ending with nothing recorded.
  See [ADR-0062](project-memory/decisions/ADR-0062-the-stop-gate-speaks-where-the-ledger-is-missing.md).
- **A notice muted by an older version is released by the upgrade.** The
  once-only marker was keyed by the project path alone, so every project
  silenced by an earlier release would have inherited that silence into this
  one — suppressing the fix exactly where it was needed.
  See [ADR-0058](project-memory/decisions/ADR-0058-key-the-once-only-marker-by-version-and-clear-it.md).
- **Adoption leaves no file in an undefined state.** `.ledger.json` could say
  a file was *adopted* but not that it was *absorbed and retired*, or
  *deliberately left alone* — so a file that fell through stayed live beside
  the ledger, written by hand, with nothing recording that anybody had chosen
  that. Every discovered file now ends in exactly one of **adopted**,
  **backfilled** or **frozen**, and an adoption that cannot classify a file
  asks rather than reporting success. A frozen file is never modified — not
  even to add a note saying it is frozen — and the Stop hook says so if
  something writes to one.
  See [ADR-0061](project-memory/decisions/ADR-0061-every-file-ends-the-adoption-in-exactly-one-of-t.md).
- **It can now tell you about a release you have not downloaded.** At most
  once every four hours it asks GitHub which release is current, and the
  briefing mentions it at most once a week. This is the first time the plugin
  has made a network request, and it reverses a decision recorded the other
  way: what it sends is a plain `GET` to one public endpoint, with no project
  path, no identifiers and no token; it times out in two seconds, never
  delays a session, and says nothing when it fails. `LEDGER_NO_UPDATE_CHECK=1`
  switches it off.
  See [ADR-0060](project-memory/decisions/ADR-0060-ask-github-what-has-been-published-every-four-ho.md).
- **Known limitation, now written down:** a plugin enabled in the middle of a
  session does nothing until the next one, and nothing inside a hook can
  detect or announce that — there is no code of ours running in that session
  to do it. The first session after an install says so in one line.
  See [ADR-0063](project-memory/decisions/ADR-0063-a-mid-session-install-cannot-be-noticed-from-ins.md).
- **The briefing has no line limit, and is never cut without saying so.**
  Only the first 160 lines of `00-PROJECT-STATE.md` ever reached a session,
  and nothing said so — not to you, not to the agent reading it. Two numbers
  disagreed, too: the Stop hook advised keeping the file under 150 while the
  injector cut at 160, so a briefing could obey the stated limit and still
  lose its last ten lines. **Both numbers are gone.** The briefing is a
  compaction of what is true now — rewritten, not appended to — so its size
  follows how much is in flight rather than how old the project is: a big
  project legitimately has a big briefing. Set `"state_max_lines"` in
  `.ledger.json` if you want a hard ceiling; otherwise only a 2000-line
  backstop applies, and that one means the file has gone wrong rather than
  that it is long. Wherever a cut does happen it is announced, and fixing it
  is the agent's work at wrap-up rather than a question put to you.
  See [ADR-0066](project-memory/decisions/ADR-0066-the-briefing-is-a-compaction-so-it-has-no-line-l.md).
- **A rejection the project later adopts no longer argues against itself.**
  Rejections were injected into every session under "do not re-propose these"
  with **no status filter at all**, and nothing in the format could record
  that one had been overturned. So the first session after a reversal would be
  told not to propose the very thing the project had just decided to do — and
  handed a record id to cite for it. A reversal is now two linked statements:
  the decision declares `reverses`, the rejection takes `status: reversed`
  with `reversed_by`, and **not a word of the original argument is edited**.
  The briefing lists those separately as *argued both ways*, so a new session
  neither cites them as objections nor re-rejects the idea, and the Stop hook
  reports a reversal with only one half written.
  See [ADR-0065](project-memory/decisions/ADR-0065-reversing-a-rejection-is-two-linked-statements.md).
- **`INDEX.md` is now an index, not just a table of contents.** It gains **By
  subject** — every topic with every record that touches it, built from the
  `tags` your records already carried and that nothing had ever read — and
  **Cited by**, the links read backwards, so you can see what already leans on
  a decision before you change it. Both generated; neither is ever
  hand-maintained.
  See [ADR-0067](project-memory/decisions/ADR-0067-an-index-by-subject-and-the-links-read-backwards.md).

Nothing in your ledger changes, and nothing is migrated. A `.ledger.json`
written by an older version keeps working: the new keys are additions, and
their absence reads exactly as it did before. Records written by an older
version keep working too — no `reverses` or `reversed_by` reads as "never
reversed", which is correct for all of them.

## 0.1.2

**The protections no longer depend on git.**

In a project that is not a git repository, every Stop-hook protection was
silently off: the unrecorded-work reminder, the missing-briefing warning, and
the guard on the briefing file. Reported by a user running it on a research
project, who also found that the guard was disabled twice over — it compares
the briefing against its last commit, so in a project with no commits it found
nothing, every time, without saying so.

- **Change detection works without git.** Where git is absent the project is
  walked and fingerprinted directly, bounded by 20,000 files and five seconds.
  Git stays the fast path where it exists: it is the only one of the two that
  can see a deleted file.
  See [ADR-0047](project-memory/decisions/ADR-0047-change-detection-stops-depending-on-git.md).
- **The plugin says when detection is degraded**, in one line at session
  start, instead of going quiet. A protection that has silently switched
  itself off is worse than none, because you believe it is guarding you.
- **The guard on the briefing works with no history.** Session start keeps a
  copy of the briefing, which is what the guard compares against when there is
  no commit to use. Two messages that promised git could recover a dropped
  line now say the truth for the project they are in.
  See [ADR-0050](project-memory/decisions/ADR-0050-a-session-start-copy-of-the-briefing-so-the-orph.md).
- **The Stop gate reports what each store received** — `decisions 1,
  rejections 0, change requests 0` — instead of only asking whether anything
  at all was recorded. A project that keeps its decisions file well was
  keeping the gate permanently satisfied while rejections and constraints went
  unwritten.
  See [ADR-0048](project-memory/decisions/ADR-0048-the-stop-gate-reports-what-each-store-received.md).
- **The activity trail records files changed through the shell.** A heredoc or
  a `sed -i` left no entry before, so in permission modes that favour the
  shell the trail was near-empty. It is now filled in from what changed, not
  from which tool changed it.
  See [ADR-0049](project-memory/decisions/ADR-0049-the-activity-trail-is-completed-from-the-tree-no.md).
- **Fixed:** the default briefing path was written in two places in the code
  and they had drifted, so one of them pointed at a file the hooks do not
  read. Also in this release because it was fixed after 0.1.1 was tagged.
  See [ADR-0046](project-memory/decisions/ADR-0046-two-defaults-tables-drifted-on-the-briefing-path.md).

Nothing in your ledger changes, and nothing is migrated.

## 0.1.1

**An installed plugin no longer looks broken.**

Before this version the hooks did nothing, and said nothing, in a project
without a `docs/project-memory/` directory. A correct install and a broken one
were indistinguishable: `plugin list` said enabled, five hooks were listed,
and nothing happened.

- **A project-scope install is now the opt-in.** If the plugin is enabled in a
  project's own `.claude/settings.json`, the ledger is created at the next
  session start and you are told it was. No second command.
  See [ADR-0045](project-memory/decisions/ADR-0045-installing-into-a-project-is-the-opt-in-and-sile.md).
- **A project that has not opted in is told once**, instead of staying silent.
  Once per project, not once per session, and nothing is written.
  See [REJ-0009](project-memory/rejections/REJ-0009-silence-when-a-project-has-not-opted-in.md).
- **A project that already keeps its own notes is never given a second set.**
  Auto-creation refuses and names `ledger-adopt` instead.
- **Fixed:** the test suite had been writing compaction checkpoints and a
  Stop-gate baseline into the plugin's own repository. It does not affect
  installed copies, and the suite now fails if it ever writes to the project
  it is testing.
  See [ADR-0044](project-memory/decisions/ADR-0044-a-test-must-never-write-to-the-project-it-tests.md).

Nothing in your ledger changes, and nothing is migrated. Upgrading is the two
commands above.

## 0.1.0

First public release.

Five skills — `decision-ledger`, `cold-start`, `wrap-session`, `ledger-adopt`,
`ledger-backfill` — and five hooks that fire whether or not the agent
remembers to: `SessionStart`, `PreCompact`, `PostToolUse`, `Stop`,
`UserPromptSubmit`.

Adoption for projects that already keep notes, reconstruction for projects
that kept none, and an append-only record model in which nothing is ever
deleted and a superseded decision keeps its file.

Designed against 82 real projects rather than intuition, and exercised in four
live sessions. Known limits are stated in the README rather than hidden.
