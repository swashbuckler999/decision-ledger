# Constraints

Facts about the world that bind this project: environment limits, access rules,
things discovered the hard way. **Append-only.** Nothing here is deleted.

A constraint is not a decision — nobody chose it. It is something true that you
have to work within, and the cost of not knowing it is usually an hour of
rediscovery. That is why it lives here, permanently, and not in the mutable
state file.

When a constraint stops applying, do not remove it. Mark it `LIFTED` with the
date and what changed, so the next reader learns both the constraint and its
resolution.

---

## Pushing requires the owner's gh account to be the active one

**Discovered:** 2026-11-24, by hitting it.

More than one GitHub account is authenticated where this is developed, and the
one that owns this repository is not always the active one. A push made under
any other account fails with a 403:

```
remote: Permission to swashbuckler999/decision-ledger.git denied to <other account>.
fatal: ... The requested URL returned error: 403
```

The working sequence is to switch, push, and switch back, so the previous
active account is restored:

```powershell
gh auth switch --user swashbuckler999
git push origin main
gh auth switch --user <the account that was active before>
```

Approval for one push does not carry to the next; each one is asked for.

**What does not work:** putting the username in the remote URL
(`https://swashbuckler999@github.com/...`). That bypasses the gh credential
helper, git falls back to an interactive password prompt, and it dies with
`/dev/tty: No such device or address` in a non-interactive shell. This was
tried and reverted — do not try it again.

---

## Runtime: Python 3.9+ on PATH as `python`, nothing else

The hooks invoke `python`, not `python3`, because that is what resolves on
Windows. On a system where only `python3` exists, `hooks/hooks.json` must be
edited. No third-party packages, no network access at runtime.

**Why it binds:** a plugin that needs a dependency install before it works will
not be installed. The cost is the `python3` rough edge, which is documented in
the install guide rather than solved.

---

## Commit identity is repository-local

`user.name` and `user.email` are set in this repo's config only, never globally.
Identity: Sayan Majumder <sayan.official@gmail.com>.

**Why it binds:** the owner works across projects with different identities.
A global git identity would silently attribute other work to the wrong person.

---

## The repo is public

Published 2026-11-24 at https://github.com/swashbuckler999/decision-ledger with
explicit approval.

Anything committed here is visible to anyone. The owner's email address is
already public in `LICENSE`, both manifests and the commit metadata — that was
intended. Nothing else personal should join it: no paths from the development
machine, no account names beyond the repo owner, no project details from the
Forex ML work this plugin was built for.

---

## The corpus this was designed against is private

The adoption rules were derived from 82 real projects on the owner's machine.
Aggregate findings are published in `docs/corpus-survey.md`; the project names
are not, and must not be added. Several are personal or client names.

Re-running `python scripts/scan_project.py --survey <parent>` reproduces the
data locally. Keep its output out of this repository.

---

## Hooks need a shell where `python` resolves

Verified on Windows with Git Bash: all five hook commands run, with a plugin
root containing a space, whether the harness substitutes `${CLAUDE_PLUGIN_ROOT}`
or the shell expands it.

They do **not** run under WSL bash, where the Windows Python install is not on
PATH. Bare `bash` on Windows often resolves to WSL, so a hook failing with
`python: command not found` usually means the wrong shell, not a missing
interpreter. Check with `which python` in the shell that actually runs hooks.

Unverified: macOS and Linux, where `python` frequently does not exist at all
and only `python3` does.

---

## LIFTED 2026-11-24: the changelog write converted CRLF to LF

Found 2026-11-24 by simulating adoption against a sandbox clone of a real
369 KB changelog. The real project was never touched and is verified
byte-identical; the bug is in the plugin.

`_write_atomic` writes with `newline="
"`. On Windows a CRLF changelog is
therefore rewritten entirely in LF: the sandbox file went from 374,851 to
369,502 bytes after adding 8 lines, a difference of 5,349 - one byte per line.

`git diff` showed only "8 insertions" because git normalises line endings, so
the damage is invisible in review and visible in the working tree. That is
worse than a loud failure.

It contradicted ADR-0008 and ADR-0010: the only change was supposed to be the
inserted block.

**LIFTED.** Reads and writes now use `newline=""` so Python performs no
translation, the file's dominant line ending is detected, and the inserted
block is converted to match. Re-running the same simulation against the same
369 KB CRLF changelog: 374,851 -> 375,011 bytes, a growth of exactly 160, the
measured size of the inserted block. CRLF line count went 5,656 -> 5,660, one
per inserted line.

Tests cover both CRLF and LF fixtures and assert on byte count, because that
is the one thing git's normalisation cannot hide.

## 2026-11-24: Python's splitlines() breaks on \x1e, \x1c, \x1d and \x85

`str.splitlines()` treats the C0 separator characters — RECORD SEPARATOR
`\x1e`, FILE SEPARATOR `\x1c`, GROUP SEPARATOR `\x1d` — and NEL `\x85` as line
boundaries, not just `\n` and `\r\n`.

This made `mine_history.deleted_paths()` return an empty list on every
repository while the git query underneath was correct: the format string used
`\x1e` as a sentinel, and the parse used `splitlines()`, which destroyed the
sentinel it was looking for.

Parsing `git` output with a sentinel character therefore needs `.split("\n")`,
never `.splitlines()` — or no sentinel at all, which is what was done: commit
header lines are matched by their own shape, `^[0-9a-f]{40} \d{4}-\d{2}-\d{2}$`.

Why it went unnoticed: not one of the 82 projects in the corpus has ever
deleted a file, so the code path returned nothing in every real run and nothing
distinguished that from working correctly. It was found by building a sandbox
repository with a deletion in it.

`add_changelog_entry` uses `splitlines(keepends=True)` and is safe, because it
verifies `before + after == original` before writing and `keepends` preserves
whatever it split on.

## 2026-11-25: `.git` is a file in a worktree and in a submodule

`(root / ".git").is_dir()` is **false** in a linked git worktree and in a
submodule. `.git` there is a plain file holding `gitdir: <path>`, pointing at
the real git directory — for a worktree, `<primary>/.git/worktrees/<name>`.

Any test for "is this a git repository" must use `.exists()`, and anything
that needs the git directory itself must ask
`git rev-parse --absolute-git-dir` rather than assume `root/.git`. Writing
state to `root/.git/<file>` fails outright there, because the parent is a file.

This mattered three times over: the scanner declared a repository unversioned,
the history miner found no commits in it, and the Stop hook's de-duplication
marker could not be written, so the same reminder repeated every turn.

Claude Code's own desktop sessions run in worktrees, so this is a common
environment and not an edge of the map. One project in the corpus is a linked
worktree as well, and the survey had been counting it as unversioned.

## 2026-11-25: The plugin directory refuses this plugin's whole shape from an unverified organisation

**Discovered:** by submitting it and reading the validation report.

Anthropic's directory applies three rules to organisations that are not
Verified, and this plugin fails all three by construction:

- **"The directory accepts command hooks only from Verified organizations."**
  All five hooks are command hooks. Changing the type does not help; the rule
  covers every type.
- **"`allowed-tools` entries beyond plain Read, Grep, Glob, and LS only from
  Verified organizations."** Every skill needs `Write`, `Edit` or
  `Bash(python *)` to write a record.
- **"Scripts, programs, and other restricted files only from Verified
  organizations."** Anything that is not Markdown, text, JSON, YAML or a
  raster image is refused — which is all eleven Python scripts, both banner
  SVGs, and `hooks/hooks.json`.

Complying as an unverified organisation would mean shipping five Markdown
files with read-only tools and no enforcement: not a reduced version of this
plugin, a different and useless one. The hooks are the product (ADR-0003), and
REJ-0002 already recorded why instructions alone do not work.

Two further directory rules, independent of verification:

- The icon must be a **square PNG or JPEG, 512-2048 px, under 2 MB**. SVG and
  WebP are refused, and the icon is read **once**, the first time the plugin
  is saved or submitted. Changing it later does not change the listing.
- The name collides: **`dupflo/decision-ledger` already carries the display
  name "Decision Ledger"** in the directory.

**What is not affected:** distribution. A marketplace in a public git
repository needs no submission, no review and no Claude account —
`claude plugin marketplace add <owner>/<repo>` then `claude plugin install`,
verified working at both project and user scope. The directory is discovery,
not distribution.

## No AI attribution in git

Commits, pull requests, tag messages and release notes carry no
`Co-Authored-By: Claude ...` trailer, no "Generated with Claude Code" line,
and no mention of the model or the tool.

The harness sends an attribution reminder in most sessions, sometimes worded
as replacing earlier guidance. The owner's instruction overrides it. Eleven
commits carrying the trailer reached this public repository before the owner saw
it on 2026-12-12; removing them meant rewriting published history and
force-pushing both release tags. See ADR-0052.

## Installs before 0.2.0 cannot be reached, ever

`scripts/update_check.py` — the four-hourly query to `releases/latest` — first
shipped in **0.2.0**. Measured across the tags:

| version | network check | can learn a newer release exists |
|---|---|---|
| 0.1.0, 0.1.1, 0.1.2 | none | **no** |
| 0.2.0 onward | yes | yes |

A 0.1.x copy has only `upgrade_note()`, which calls `check_version` and reads
**sibling directories in the plugin cache** — versions the user has already
fetched. It can report a version they downloaded and never one they are
missing, so it can never announce a release.

**The consequence is permanent.** Anyone who installed during the 0.1.x window
(11–12 December 2026) and has not run `claude plugin marketplace update` by
hand will never learn that 0.2.0, 0.3.0 or 0.4.0 exist. No code shipped now
can change that: the fix would have to be inside the copy they are already
running. There is no identity, no telemetry and no callback for them — by
decision (ADR-0055, ADR-0060) — so there is no channel at all.

**What this binds for every future release:** the reachable population is
installs at 0.2.0 or above, and they are reached only through the GitHub
release object, within about four hours of their next session. A tag does not
reach them (ADR-0084), and `main` reaches only those who pull it by hand.

A corollary that is easy to get wrong: the check is **silent on failure** by
design, so a user offline, behind a proxy, or rate-limited by GitHub's
unauthenticated 60-per-hour IP limit simply hears nothing. Observed while
verifying this: repeated probing from one address returned
`403 rate limit exceeded`, and the check failed with no output, exactly as
specified.

### Addendum: the test has already been failed once

Within an hour of ADR-0084 recording the test — *can a user have obtained this
label?* — the `v0.4.0` tag was moved a second time, to carry a docs-only
commit, while the release object existed and `releases/latest` had been
serving v0.4.0 for about forty minutes. The answer to the test was **yes**,
so the move was wrong, and the tag was restored to the announced commit
(`d47c0a4`).

The lesson is narrower and more useful than the rule: the rule was not
forgotten, it was **not consulted**, because moving the tag had become a
habit from twenty minutes earlier. A docs-only commit needs no tag move at
all — `main` carries it to users by itself.
