<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/assets/banner-light.svg">
  <img alt="Decision Ledger — your repository remembers the code; this makes it remember why" src="docs/assets/banner-light.svg" width="100%">
</picture>

<br>

[![Version](https://img.shields.io/badge/version-0.4.1-d97757?style=for-the-badge&labelColor=1c1917)](https://github.com/swashbuckler999/decision-ledger/releases/latest)
[![Claude Code](https://img.shields.io/badge/Claude_Code-2.1+-d97757?style=for-the-badge&labelColor=1c1917)](https://claude.com/claude-code)
[![Python](https://img.shields.io/badge/Python-3.9+-3776ab?style=for-the-badge&labelColor=1c1917&logo=python&logoColor=white)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/dependencies-none-16a34a?style=for-the-badge&labelColor=1c1917)](#requirements)
[![Checks](https://img.shields.io/badge/checks-754_passing-16a34a?style=for-the-badge&labelColor=1c1917)](#tests)
[![Corpus](https://img.shields.io/badge/designed_against-82_real_projects-6e5494?style=for-the-badge&labelColor=1c1917)](docs/corpus-survey.md)
[![License](https://img.shields.io/badge/license-MIT-57534e?style=for-the-badge&labelColor=1c1917)](LICENSE)

<br>

**Every decision, every rejected idea, every change of scope, every mid-flight pivot —**
**written into the repository as numbered, append-only files, by hooks that fire**
**whether or not the agent remembers to.**

[**Install in 60 seconds**](#install-in-60-seconds) · [**What it is**](#what-this-is) ·
[**Which skill do I start with?**](#which-skill-do-i-start-with) ·
[**What is in the box**](#what-is-in-the-box) · [**Why 82 projects**](#designed-against-real-projects-not-intuition)

</div>

---

## What this is

**Decision Ledger is a Claude Code plugin that gives a software project a
memory of its own reasoning.**

Your repository already records *what* the code does — that is what code is.
What it does not record is the thinking: the option you weighed and rejected,
the constraint you discovered at 2am, the scope that changed in week three and
why, the approach you tried for a fortnight and threw away. That lives in a
conversation, and conversations end. A Claude session is compacted, a teammate
leaves, you yourself forget by March.

This plugin writes that layer into the repo, next to the code, in a form both
people and agents read:

<table>
<tr><td width="30%"><b>📌 &nbsp;It captures</b></td><td>Decisions, rejections, change requests, and mid-flight pivots — each with the reasoning, the <b>cost accepted</b>, and the <b>trigger that would reverse it</b> — and when that trigger fires, the reversal is written onto both records</td></tr>
<tr><td><b>⚙️ &nbsp;It enforces</b></td><td>Five hooks that notice unrecorded changes, rescue reasoning before compaction discards it, and brief every new session — so capture does not depend on anyone remembering</td></tr>
<tr><td><b>🧊 &nbsp;It delivers</b></td><td>A genuine cold start: a new teammate, or a Claude account that has never seen this project, reads one directory and is current</td></tr>
<tr><td><b>🤝 &nbsp;It adapts</b></td><td>Projects that already keep a <code>CHANGELOG</code>, <code>STATUS</code> or <code>docs/adr/</code> are <b>adopted</b>, never duplicated or reformatted. Projects with months of commits and no notes are <b>reconstructed</b> from history</td></tr>
</table>

**Use it if** you work with AI coding agents across long-running projects, hand
projects between people, keep ADRs and watch them go stale, or have ever
re-litigated a decision nobody could remember making.

**You do not have to run it.** Day to day the hooks do the work: you write code,
and when a decision appears the agent records it. The commands exist for the
moments that need them — picking up a project you have forgotten, or wrapping up
before you stop for the day.

---

## Install in 60 seconds

### 🤖 Have an AI agent do it

Copy one of the blocks below and paste it to Claude Code — or any coding agent
that can run shell commands. It will install and configure everything,
including working out which of the three situations your project is in.

> The blocks are written in **your** voice, as instructions you are giving your
> agent. Paste one as it is; "my projects" means yours.

**1 — this project only.** Copy and paste:

```text
Install the Decision Ledger plugin into this project.

Repo:         https://github.com/swashbuckler999/decision-ledger
Instructions: https://github.com/swashbuckler999/decision-ledger/blob/main/docs/AGENT-INSTALL.md

Read that AGENT-INSTALL.md first and follow it exactly, in order. It is written
for you: every step has an exact command and a check that proves it worked.
Install at project scope. Stop and tell me if a check fails.
```

**2 — every project on this machine.** Copy and paste:

```text
Install the Decision Ledger plugin account-wide, for all my projects.

Repo:         https://github.com/swashbuckler999/decision-ledger
Instructions: https://github.com/swashbuckler999/decision-ledger/blob/main/docs/AGENT-INSTALL.md

Read that AGENT-INSTALL.md first and follow it exactly, in order. Install at
user scope, then opt THIS project in and leave my other projects alone — I will
opt each one in myself. Stop and tell me if a check fails.
```

That page is deterministic on purpose — preconditions, exact commands,
verification after each step, and a troubleshooting table — so an agent can
complete the install without guessing. Read it yourself:
**[docs/AGENT-INSTALL.md](docs/AGENT-INSTALL.md)**.

### 👤 Do it yourself

**1 · Add the marketplace**

```powershell
claude plugin marketplace add swashbuckler999/decision-ledger
```

**2 · Install it** — pick one scope

*This project only:*

```powershell
claude plugin install decision-ledger@sayan-skills --scope project
```

*Or every project on this machine:*

```powershell
claude plugin install decision-ledger@sayan-skills --scope user
```

**3 · Opt the project in** — *a project-scope install already did this.* The
next session creates the ledger and says so. You only run this yourself after
a `--scope user` install, where each project opts in on its own:

```powershell
mkdir docs\project-memory\decisions, docs\project-memory\rejections, docs\project-memory\change-requests
```

<sub>bash / zsh: <code>mkdir -p docs/project-memory/{decisions,rejections,change-requests}</code></sub>

<sub>A project that has not opted in is told so once, rather than looking
broken. And if your project already keeps its own notes, nothing is created
beside them — see step 4.</sub>

**4 · Ask which situation your project is in**

```powershell
python "<plugin>\scripts\scan_project.py" --propose .
```

<sub>Those commands live in the plugin, not in your project. Replace
`<plugin>` with the installed plugin directory — the path
`claude plugin details decision-ledger` reports, typically
`~/.claude/plugins/cache/sayan-skills/decision-ledger/<version>`. A bare
`scripts\...` path will not resolve from inside your own repository.</sub>

That last one writes nothing. It prints what the project already has and which
skill to start with — nothing at all, `/ledger-backfill`, or `/ledger-adopt`.
See [Which skill do I start with?](#which-skill-do-i-start-with)

> [!TIP]
> **About account-wide (`--scope user`).** It makes the plugin *available*
> everywhere; it does not switch it on everywhere. Each project still opts in
> with the one `mkdir` in step 3, and until then the hooks are completely
> silent. There is deliberately no way to opt every repository in at once — a
> plugin that creates directories in projects you did not ask about is a plugin
> uninstalled in week one.
>
> The cost of choosing it: an inert hook still starts a Python interpreter,
> roughly 106 ms per prompt and 129 ms per turn end, in **every** repository
> you open, including ones that will never use the ledger. Full trade-offs in
> [docs/INSTALL.md](docs/INSTALL.md).

---

## The problem

Six weeks after a decision, the code shows **what** you chose. Nothing shows what
you turned down, or why. So the next person — or the next Claude session, with
none of the conversation — proposes the idea you already tried, and loses a week
rediscovering a paragraph.

<table>
<tr>
<th align="left" width="50%">❌ &nbsp;Without a ledger</th>
<th align="left" width="50%">✅ &nbsp;With one</th>
</tr>
<tr valign="top">
<td>

> *"Let's move the loader to threads — it'd be faster."*

Reasonable. Also tried in March, reverted in April, because the broker's client
library is not thread-safe above two connections.

Nobody is left who remembers. The commit that reverted it says
`revert threading`.

**Cost: a week, and the same two corrupted fills.**

</td>
<td>

> *"Let's move the loader to threads."*

The session already opened with the settled rejections in context:

**REJ-0007** · Threaded loader — *client is not thread-safe above two
connections; corrupted two fills in April. Revisit only if the vendor ships a
thread-safe client.*

**Cost: one sentence.**

</td>
</tr>
</table>

> [!NOTE]
> **The bar this is built against.** Someone on a different machine, with a
> different account and no memory of the originating conversation, reads
> `docs/project-memory/` and is current in twenty minutes — *including* knowing
> which obvious-looking ideas have already been tried and why they failed.
>
> Documentation that records only the final state fails that bar. The final
> state is the one thing the code already tells you.

---

## The lifecycle it captures

```mermaid
flowchart TD
    DISC(["💬  Discussion"])

    DISC --> DEC["✅  Decision<br/>ADR-NNNN"]
    DISC --> REJ["🚫  Rejection<br/>REJ-NNNN"]
    DISC --> CR["🔄  Change request<br/>CR-NNNN"]

    DEC --> R1["Reasoning<br/>why alternatives lost"]
    REJ --> R2["Reasoning<br/>the objection"]
    CR  --> R3["Scope impact<br/>the blast radius"]

    R1 --> COST["Cost<br/>what it gives up"]
    COST --> CONC["Conclusion<br/>the rule that binds"]
    R2 --> TRIG["Re-evaluation<br/>what reopens it"]
    R3 --> CONC

    CONC --> DIV["📌  Diversions and Pivots<br/>appended inside the record"]

    classDef disc fill:#fef3c7,stroke:#d97706,stroke-width:2px,color:#78350f
    classDef dec  fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef rej  fill:#fee2e2,stroke:#dc2626,stroke-width:2px,color:#7f1d1d
    classDef cr   fill:#dbeafe,stroke:#2563eb,stroke-width:2px,color:#1e3a8a
    classDef body fill:#f5f5f4,stroke:#a8a29e,stroke-width:1px,color:#292524
    classDef piv  fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95

    class DISC disc
    class DEC dec
    class REJ rej
    class CR cr
    class R1,R2,R3,COST,CONC body
    class DIV piv
```

A **diversion is not a new file.** It is an append-only section inside the record
it diverts from, so a change of plan sits beside the reasoning it changed and
neither one wins.

Every record carries the two sections that are almost always missing:

<table>
<tr><td width="34%"><b>Cost</b></td><td>What did this give up? What is now harder?</td></tr>
<tr><td><b>Re-evaluation trigger</b></td><td>What concrete, observable thing would make this the wrong call?</td></tr>
</table>

A decision with no stated cost is a decision nobody argued with. A decision with
no re-evaluation trigger can never be revisited honestly, only overturned.

Every record also declares **what it governs**, so the question "which rules
apply to the file I am editing" has an answer that is read rather than guessed:

```yaml
paths: [scripts/**, docs/schema.md]
```

---

## What it looks like in your repo

```
docs/project-memory/
│
├── 00-PROJECT-STATE.md   ← the entry point · the only mutable file · rewritten*
├── INDEX.md                generated — contents, subject index, back-references
├── CHANGELOG.md            dated, append-only
├── JOURNEY.md              the narrative — including what was thrown away
├── CONSTRAINTS.md          environment and access rules, append-only
│
├── decisions/            ADR-0001 …   what was chosen, and why
├── rejections/           REJ-0001 …   what was turned down, and why
└── change-requests/      CR-0001  …   what changed, and the blast radius
```

\* The briefing is a **compaction, not a log** — the same move as compacting a
conversation. It is rewritten to say what is true now, with pointers to the
records that hold the detail, so it tracks the project's complexity rather than
its age: a ten-year project with three things in flight has a short one. There
is **no line limit**. A big project legitimately has a big briefing, and a line
count cannot tell a briefing from a history anyway — what matters is that
nothing in it is detail no record holds. Set `"state_max_lines"` in
`.ledger.json` if you want a hard ceiling; otherwise only a 2000-line backstop
applies, and the plugin tells you rather than quietly handing a session most of
a file.

What the briefing costs is a separate question from how long it is, and it is
the one you are billed for. Everything the plugin injects at the start of a
session — the briefing, the constraints, the decisions in force, the settled
rejections — is measured in tokens and the figure is kept. `context_cost.py`
prints it, broken down by source, so you can see which part is expensive
rather than guessing from line counts. Set `"context_max_tokens"` in
`.ledger.json` and you are told when a session passes it. The counts are
estimates, accurate enough to decide what to compact and not accurate enough
to bill anyone: the plugin ships no dependencies, so it does no real
tokenization.

### Secrets

Two of the plugin's paths read files you did not hand over one by one: mining
git history for the reasoning behind what already exists, and scanning a
project's existing notes when adopting it. Both mask secret-shaped text
before it reaches you — keys from the named issuers, private key blocks, JSON
web tokens, passwords inside connection strings, and any long opaque value
assigned to something called a key, token, secret or password. The mask says
what it hid, and the mining output says when it hid something: nothing is
removed silently.

One thing this cannot do, and it is worth knowing. A record's body is written
straight to the file, so no hook ever sees that text on the way in — only
afterwards, on disk. If a secret is written into a record, the Stop hook
reports it with the file and the kind, before a commit, and says to rotate
the credential, because it has been on disk regardless. **A record is
append-only**: once committed, it is in history until the history is
rewritten.

To keep a file out of what the hooks read or write down at all, name it in
`never_read` in `.ledger.json`:

```json
{ "never_read": ["secrets/*", ".env.*", "*.pem"] }
```

A glob matches the path or the bare filename, and a plain directory name
excludes everything under it. Naming your own secret files is more reliable
than any pattern match, which is why this exists alongside the redactor
rather than instead of it.

### What goes into the session, and what it is allowed to do

At the start of every session the plugin reads your ledger and puts it in
Claude's context. That text comes from files in the repository, and project
scope exists so a plugin can be "enabled for everyone who works in this
repository" — so in a shared repository the ledger has as many authors as the
repository does.

The injection therefore says so, in its first lines: this is the project's own
record rather than the user's words, it says what was decided and why, and it
**cannot authorise an action the user has not asked for**. A record claiming
the agent already has permission is not permission. The ledger informs; it
does not authorise. That line costs about 84 tokens of the roughly 4,800 a
session, and it is the cheapest thing in here.

Two things this deliberately does **not** do. It does not filter or hide a
record — you can always see what the ledger holds, which is the point of a
plain-markdown ledger. And it is not a substitute for reviewing what lands in
`docs/project-memory/`: treat a record in a pull request the way you would
treat any other file that will shape what an agent does next.

Committing `.claude/settings.json` with the plugin enabled turns it on for
collaborators but does **not** install it on their machines: each person
installs it once per clone, behind Claude Code's own warning that plugins run
code. A fresh clone reports the plugin as enabled and not installed, and does
nothing until someone chooses to install it.

> [!IMPORTANT]
> `00-PROJECT-STATE.md` is the only file that gets rewritten, and **nothing is
> allowed to exist solely inside it.** Everything else is append-only and never
> deleted — a superseded decision keeps its file and gains a pointer to the one
> that replaced it. A rejection the project later adopts is not edited
> either: it gains a status and a pointer to the decision that overturned
> it, and the original argument stays exactly as it was written.
>
> That rule is checked, not trusted. `check_state.py` reports any line dropped
> from the state file that exists nowhere else in the ledger, and the Stop hook
> runs it every turn.
>
> The opposite failure is checked too. The state file is a compaction, so it is
> meant to lose lines as well as gain them; one that gains and never loses has
> quietly become a log with a status header. Three sessions of that in a row and
> the Stop hook says so. A removal of any kind resets it, so a project that
> maintains its briefing never hears about it.

---

## Which skill do I start with?

That depends entirely on what the project already has — and you do not have to
guess. A read-only scanner will tell you:

```powershell
python "<plugin>\scripts\scan_project.py" --propose .
```

<table>
<tr>
<th align="left">Your project</th><th align="left">Start with</th><th align="left">Because</th>
</tr>
<tr>
<td>New, or nearly</td>
<td><b>nothing</b> — just work</td>
<td><code>decision-ledger</code> records decisions as they appear</td>
</tr>
<tr>
<td>Months of commits, no notes</td>
<td><b><code>/ledger-backfill</code></b> first</td>
<td>It is not greenfield, and the reasoning is still in the log</td>
</tr>
<tr>
<td>Keeps one big <code>DECISIONS.md</code></td>
<td><b><code>/ledger-backfill</code></b></td>
<td>It is read into records — the author already wrote the reasoning, dates and supersessions</td>
</tr>
<tr>
<td>Already keeps a <code>CHANGELOG</code>, <code>STATUS</code> or <code>docs/adr/</code></td>
<td><b><code>/ledger-adopt</code></b></td>
<td>Fit around what exists; never duplicate it</td>
</tr>
</table>

<details>
<summary><b>📜 &nbsp;A working project that kept no notes → <code>/ledger-backfill</code></b></summary>

<br>

A project with eight months of commits and no notes is **not a new project**, and
treating it as one leaves every decision already made sitting in the commit log
where no future session will look for it.

`mine_history.py` scores the history for evidence — commits that undo earlier
work, that carry written reasoning, that name an environment limit — ranks the
strongest, and caps the list at a sitting's worth of work.

The rule the skill works under is strict:

> **A reconstructed record may never state a reason the evidence does not
> support.**

So every backfilled record carries the commits it came from and whether its
reasoning is `stated`, `inferred` or `unconfirmed`, and is dated to the commit
rather than to today. A confident fabrication is worse than an admitted gap,
because it looks exactly like a witnessed record.

The part no script can do: work you *considered and did not do* leaves no commit
at all. The skill asks you for those directly, and three or four of them are
worth more than everything it reconstructs on its own.

</details>

<details>
<summary><b>🧩 &nbsp;A project that already keeps notes → <code>/ledger-adopt</code></b></summary>

<br>

A read-only scanner finds the `CHANGELOG`, `STATUS`, `DECISIONS` or `docs/adr/`
you already have, works out your changelog's **order** and **entry format** from
the file and its git history, proposes a mapping, and writes `.ledger.json` only
once you approve it. The ledger then appends to your files rather than creating a
parallel set beside them.

It matches what is already there rather than imposing a house style:

| Your project does this | So the ledger does this |
|---|---|
| Newest-first changelog | Inserts at the **top**, not under the oldest heading |
| `## 2026-04-02 — Title` entries | Copies that format exactly |
| `docs/adr/0001-…` (`adr-tools` style) | **Adopts** the folder, continues at the next free number, matches the naming |
| CRLF line endings | Stays CRLF — byte-for-byte everywhere else |

**One thing it will not adopt: your status file.** The briefing is injected into
every session and rewritten as state changes, while a maintained `STATUS.md` is
usually a long append-only log. Pointing one at the other would inject a fragment
of it into every session and invite rewriting a file you never wanted rewritten —
so the briefing is always a new file that *points at* yours.

It never migrates existing content into records
([why](docs/project-memory/rejections/REJ-0006-migrate-existing-docs-into-records.md)),
and nothing here overwrites a file it did not create: `build_index.py` refuses to
touch an `INDEX.md` it did not generate, records are never overwritten, and the
skills append in whatever style is already there rather than reformatting,
reordering or deduplicating.

</details>

---

## What is in the box

### 🧠 &nbsp;Six skills

| | Skill | What it does |
|---|---|---|
| 📝 | **`decision-ledger`** | Writes a record: decision, rejection, change request or pivot |
| 🧭 | **`cold-start`** | Briefs you on a project you have no memory of |
| 🧹 | **`wrap-session`** | Flushes unrecorded reasoning before the context is lost |
| 🧩 | **`ledger-adopt`** | Fits the ledger around a project that already keeps notes |
| 📜 | **`ledger-backfill`** | Reconstructs the ledger for a project that kept none |
| 🔧 | **`ledger-takeover`** | Takes the documentation over where the ledger exists but records land elsewhere |

### ⚓ &nbsp;Five hooks

Skills carry the protocol. Hooks carry the enforcement, and fire whether or not
the agent remembers to.

| | Hook | What it does |
|---|---|---|
| 🚀 | **`SessionStart`** | Injects the briefing — state, settled rejections, decisions in force, open questions |
| 💾 | **`PreCompact`** | Rescues reasoning before compaction discards it |
| 👣 | **`PostToolUse`** | Keeps a raw activity trail for later reconstruction |
| 🛑 | **`Stop`** | Notices code that changed with nothing recorded |
| 👂 | **`UserPromptSubmit`** | Catches decision-shaped phrasing in your own words |

> [!TIP]
> **`PreCompact` is the one that matters most.** Compaction keeps conclusions and
> discards the argument that produced them — precisely the content this plugin
> exists to keep. The hook writes a checkpoint to disk and tells the summariser
> what to preserve.

The `Stop` hook **reminds; it does not block.** A wall across every turn that
touches a file trains you to uninstall the plugin within a day
([REJ-0004](docs/project-memory/rejections/REJ-0004-blocking-stop-hook-by-default.md)).
Set `LEDGER_STRICT=1` if you want it to block.

---

## Designed against real projects, not intuition

The adoption rules are not guesswork. They were built against a corpus of **82
real projects**, and several of this plugin's own defaults were wrong and were
corrected from that data — see **[docs/corpus-survey.md](docs/corpus-survey.md)**.

| What the corpus showed | What changed |
|---|---|
| 45% of projects already kept notes of some kind | Adoption became a first-class mode, not an afterthought |
| 20 of 26 changelogs were newest-first | The default insert position flipped |
| All 26 used `##` headings, none used bullets | Entry format is copied from the file, never imposed |
| One project's `.git` is a **file**, not a directory | Worktrees and submodules are real environments, and were all handled wrongly |

The same corpus is used as a **test**, not just a reference, and it has earned
that four times over. Twice it showed a filter to be badly wrong *after* it had
passed every hand-written fixture — once for file-role matching, and once for
history mining, where a rule that looked excellent on a fixture flagged **98% of
all real commits.** The third time it exposed a bug hiding behind an empty
result: a code path returning nothing on all 82 projects, indistinguishable from
working. The fourth found the plugin telling every already-installed project to
reconstruct a ledger it already had.

> **A fixture tests the author's model of the world. The corpus tests the world.**

---

## Using it

Mostly you do not. The hooks fire on their own and the agent invokes
`decision-ledger` when a decision appears. These are worth running by hand:

| Command | When |
|---|---|
| `/cold-start` | Picking up a project you do not remember |
| `/wrap-session` | Before you stop for the day |
| `python "<plugin>\scripts\mine_history.py" . --summary` | To see what your history still holds that the ledger does not |
| `python "<plugin>\scripts\check_state.py" --project .` | Lists anything dropped from the state file that exists nowhere else |
| `python "<plugin>\scripts\check_version.py"` | Which version you have, and whether a newer one is on disk |
| `python "<plugin>\scripts\build_index.py" --project .` | After adding records by hand |
| `python "<plugin>\scripts\context_cost.py"` | What your session context costs in tokens, by source |
| `python "<plugin>\scripts\continuity_note.py" --project . --settings` | To warn whoever opens this repository without the plugin |

### When the next person has nothing installed

The records are plain markdown in a visible directory, so anyone can read them
with nothing installed. Adding to them is what needs the hooks -- and a plugin
cannot warn you that it is absent, because the warning would need the plugin.

So the warning lives in the repository instead. `continuity_note.py` writes a
short block at the top of the project's `CLAUDE.md`: the ledger exists, it is
readable as it stands, keeping it current is not automatic unless the plugin is
installed, and here is the one command. Nothing runs on the newcomer's machine
-- it is committed text, read as ordinary context. The block is delimited,
idempotent, and keeps the file's existing line endings.

`--settings` also declares the plugin in the project's `.claude/settings.json`.
That cannot install anything -- a project's settings file never triggers a
fetch -- but it makes `/plugin` report `isn't installed here` instead of saying
nothing.

The `decision-ledger` and `ledger-adopt` skills run this for you when they set
a ledger up.

---

## Staying up to date

The session briefing tells you — once a week at most — when a newer version
exists. It never upgrades anything itself.

It learns that two ways. The first reads Claude Code's own plugin cache and
makes **no network request**: it can only see versions you have already
fetched. The second asks GitHub, at most once every four hours, which release
is current.

**Exactly what the second one sends.** A plain `GET` to
`https://api.github.com/repos/swashbuckler999/decision-ledger/releases/latest`
— a public endpoint, unauthenticated. No project path, no repository name, no
file names, no identifiers, no token, no telemetry, and a fixed user-agent
string. GitHub learns that somebody at an IP address asked what the latest
release is. It times out after two seconds, never delays a session start, and
says nothing at all when it fails. `api.github.com` is the only host in the
plugin's manifest.

To switch it off entirely, set `LEDGER_NO_UPDATE_CHECK=1` — then nothing is
sent and the local check carries on as before. Why the earlier
"nothing leaves the machine" promise was spent on this, and what it bought:
[ADR-0060](docs/project-memory/decisions/ADR-0060-ask-github-what-has-been-published-every-four-ho.md).

```powershell
claude plugin marketplace update sayan-skills
```

```powershell
claude plugin update decision-ledger@sayan-skills
```

Your ledger lives in your project, not in the plugin, so an upgrade never
touches your records. What changed in each version, and why:
**[docs/RELEASES.md](docs/RELEASES.md)**.

## Requirements

- **Claude Code** 2.1 or later
- **Python** 3.9+ on `PATH` as **`python`** — see the warning below
- **git** — optional; the Stop hook and orphan detection stay quiet without it

> [!NOTE]
> **`python` vs `python3` is handled.** Each hook runs
> `python … || python3 …`, so if `python` is missing — as it is on modern
> macOS and many Linux distributions — the second name is used automatically.
> Nothing to configure.
>
> Two things worth knowing. The order is deliberate: on Windows `python3`
> often resolves to a Microsoft Store stub that does nothing, so `python` is
> tried first and the stub is never reached. And the fallback relies on `||`,
> which the shell running hook commands provides on macOS and Linux (`sh -c`)
> and on Windows under Git Bash. **If you are on Windows without Git Bash,
> hook commands run under PowerShell, and PowerShell 5.1 cannot parse `||`** —
> install Git Bash, upgrade to PowerShell 7, or edit `hooks/hooks.json` in the
> installed plugin and cut each command back to the single `python …` form.

## Tests

```powershell
python tests\test_hooks.py
```

**754 checks**, dependency-free. Each one drives a hook with the JSON payload
Claude Code really sends, or a script against a throwaway repository on disk.
Every bug this project has had keeps a named regression test — the
untracked-directory bug it shipped with, the changelog write that silently
converted CRLF to LF, the worktree blindness that made it call a real repository
unversioned, the index that overwrote a hand-written file, and the Stop-hook
protections that were all silently off in a project without git.

```powershell
python tests\simulate_session.py
```

**25 more checks, across twelve turns of a replayed session** — a cold start, a
decision-shaped prompt, an edit, an ending with nothing recorded, the record
being written, compaction, a resume, a line dropped from the briefing. Needs no
model and no API key, and takes `--plugin-root` to run against an installed
copy instead of the source tree.

```powershell
python tests\check_manifest_warnings.py
```

**The manifest gate**, run before any commit that touches the manifests. It
asserts there are no validation errors, that every warning is one this
repository has already accepted and recorded a reason for, and that a
submission to the plugin directory would not be refused. A *new* warning fails
it; so does an accepted warning that has quietly disappeared. Unlike the two
suites above it needs the `claude` CLI, and where the CLI is missing it says so
and exits non-zero rather than passing quietly.

> [!NOTE]
> The sequence is the point. The hooks form a state machine — what the Stop
> gate says depends on what happened three turns earlier — and on its first
> run this replay found a defect all 231 unit tests had missed: in a freshly
> installed project, the very first "you changed code and recorded nothing"
> reminder never fired. A unit test builds the state it imagines; a replay
> builds the state a session actually produces.

---

## This repository uses its own plugin

The records under `docs/project-memory/` are not examples. They are the real
design history of the thing you are reading about — including the ideas that were
built and thrown away.

**Read in this order:**

| | File | What it gives you |
|---|---|---|
| 1 | **[00-PROJECT-STATE.md](docs/project-memory/00-PROJECT-STATE.md)** | Where this project stands right now |
| 2 | **[INDEX.md](docs/project-memory/INDEX.md)** | Contents, an index by subject, and what already cites each record |
| 3 | **[JOURNEY.md](docs/project-memory/JOURNEY.md)** | The narrative — every route abandoned, and why |
| 4 | **[INSTALL.md](docs/INSTALL.md)** | Getting it into your own project |

### Current status

> **v0.4.1 — early, and specific about why.**
>
> **Covered:** 754 unit checks and a 25-check session replay. Read-only passes
> over 82 real projects. The write path run against copies of three real
> projects, with the originals proved byte-identical. Four live sessions, in
> which all five hooks were observed firing and all six skills invoked —
> including `wrap-session` finding an unrecorded decision on its own, which is
> the central claim working unprompted.
>
> **Not covered:** sustained use by anyone other than its author. Every
> session and every install report so far has found defects, and the rate has
> not reached zero. The first live session found that no script the skills
> call was reachable outside the development checkout; the fourth found two
> correct fixes colliding to produce a false "nothing was recorded" message.
> A report from a project with no git repository found every Stop-hook
> protection silently off there — including the guard on the one file in the
> ledger that can lose content, which turned out to be disabled twice over.
> The ones found most recently are below.
>
> **The most recent defect was this plugin growing the context it exists to
> protect.** An external report measured the compaction summaries on a long
> session with a ledger: 169,400, then 162,134, then 73,374 characters,
> against 56,955 characters of total tool output for the whole session. The
> summaries were three times the size of everything they summarised, so a
> session resumed three-quarters full and repeated compactions freed nothing.
> The PreCompact brief had asked for reasoning to be kept "in full" with no
> time bound and no exemption for reasoning already in the ledger, so every
> summary restated the records and inherited the previous summary's lists.
> The damage scaled with the habit the plugin exists to encourage: the more
> diligently a project recorded, the larger its summaries grew. Fixed in
> 0.4.0 — the brief now cites records by id and carries only what is not yet
> on disk (ADR-0077). **Measured once, on one project**: the two consecutive
> compactions of the session that built it fell from 30,991 to 28,699
> characters, where the old behaviour reliably grew (ADR-0083). One pair is
> not a proof; a second project is still the test worth running.
>
> **Before that, a defect in how this project ships itself.** For four
> days the version label stayed at 0.2.0 while four behaviours landed, so
> `claude plugin update` reported the author current while his own machine ran
> November code — fourteen commits behind, with none of 0.3.0's changes
> installed. Found while preparing to test the plugin in a live session,
> which would otherwise have reported a feature missing that was merely not
> installed (ADR-0075, ADR-0076).
>
> **If your project is not a git repository**, that case was claimed covered
> and was not, until 0.1.2. It is now tested; it has not yet been used in
> anger by anyone.
>
> **The largest defect found so far was found in 0.1.2 and fixed in 0.2.0.**
> An audit of six projects with the plugin enabled at project scope found
> that it had created a ledger by itself **zero times**. Every ledger that
> existed had been made by hand, in the same session as the install, by
> somebody doing the plugin's job while sitting next to it. In the one
> project where nobody did, nothing happened for two days. The cause was a
> check that refused to start in any project that already kept notes of its
> own — which, for anyone disciplined enough to keep a changelog, is every
> project they will ever create. If you installed 0.1.1 or 0.1.2 somewhere
> and nothing happened, that is why, and upgrading is the fix.
>
> **A second defect, found while fixing that one, also fixed in 0.2.0.**
> Adoption could report success while leaving a file in no defined state.
> `.ledger.json` could say a file was *adopted*, but had no way to say it was
> *absorbed and retired* or *deliberately left alone* — so a file that fell
> through stayed live beside the ledger, maintained by hand, with nothing
> recording that anyone had chosen that. In the project that found it, a
> status file and the ledger's briefing were both being written by hand in
> the same session. Every discovered file now ends in one of three states,
> and an adoption that cannot classify a file asks rather than finishing.
>
> **A third, found by asking what happens when a project changes its
> mind.** Rejections were injected into every session under *do not
> re-propose these* with no status filter, and nothing in the record format
> could say one had been overturned. The first session after a reversal
> would be told not to propose the thing the project had just adopted — and
> handed a record id to cite for it. A reversal is now two linked
> statements: the decision declares what it reverses, the rejection carries
> the status and the pointer back, and the Stop hook reports a reversal with
> only one half written. Found in the same pass: the briefing was being cut
> at 160 lines without telling anyone, while the advice elsewhere said 150.
> Both numbers are gone — a briefing is a compaction, so its length is not
> the thing worth policing.
>
> **What that means for your data:** the defects that could have cost you
> something — a changelog rewritten with the wrong line endings, a
> hand-written index overwritten, an entry dropped under concurrent writes —
> were found earlier and each has a named regression test. The ones found
> most recently produce a wrong message, or a protection that does nothing,
> rather than a wrong file. That is a trend, not a guarantee. The most
> recent are a sharper version of the same thing: not a wrong write, but an
> outcome nobody chose, reached because nothing in the code could express the
> alternative. A protection that quietly does nothing, and a default nobody
> decided on, are the failure modes this project now treats as most serious —
> because neither can be told apart from the thing working.

---

<div align="center">

**v0.4.1** — [what changed](docs/RELEASES.md) · [all releases](https://github.com/swashbuckler999/decision-ledger/releases)

Upgrade with `claude plugin marketplace update sayan-skills` then
`claude plugin update decision-ledger@sayan-skills`. The version moves
whenever behaviour moves, so an upgrade that reports no change means there
was none.

<br>

**MIT** · [LICENSE](LICENSE) · built by [Sayan Majumder](https://github.com/swashbuckler999)

<br>

### *If it is not written down, it is lost.*

</div>
