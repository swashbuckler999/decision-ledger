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

- **It tells you.** Once a week at most, if a newer version is already on your
  machine but not in use, the session briefing says so in one line. It will
  not act on it or upgrade anything.
- **Ask.** Run `check_version.py` above, any time.
- **Watch the repository.** Releases are tagged at
  [swashbuckler999/decision-ledger](https://github.com/swashbuckler999/decision-ledger).

---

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
