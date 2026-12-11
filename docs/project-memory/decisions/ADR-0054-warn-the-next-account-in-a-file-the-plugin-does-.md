---
id: ADR-0054
type: decision
title: Warn the next account in a file the plugin does not need
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: []
tags: []
---

# ADR-0054: Warn the next account in a file the plugin does not need

## Discussion

The user raised a case nothing in the ledger covered: someone opens this
project on another machine, or under a different Claude account, without the
plugin installed. The hooks are what make recording happen rather than hoping
the agent remembers. With no plugin there are no hooks, so the reasoning of
that session is never written down, and the ledger goes stale while still
looking current. Their proposal was to enforce installation, or failing that to
open the first reply with a capitalised WARNING and a pop-up offering: install
it (recommended), decline and accept the consequences, or other.

Checked against the plugin documentation rather than assumed:

- A committed `.claude/settings.json` can declare the plugin but cannot install
  it -- "Setting `enabledPlugins` in the repository doesn't install the
  plugin." Claude Code fetches an external plugin only when user settings, an
  untracked `settings.local.json`, `--settings` or managed settings enable it;
  a project's own settings file is not on that list, so a repository can never
  trigger the fetch.
- Declared-but-absent surfaces only as a line in the `/plugin` **Errors** tab
  reading `isn't installed here` -- a tab nobody opens unprompted.
- Only managed (organisation) settings can genuinely require a plugin, and this
  project cannot assume its users have an administrator.

Options on the table: enforce it; ship the warning inside the plugin; write the
warning into a file the repository carries; do nothing and document the gap.

## Decision

Write the warning into the project's own `CLAUDE.md`, at the top, with
`scripts/continuity_note.py`, run once at setup by the skills that create or
adopt a ledger. `--settings` additionally declares the plugin in the project's
`.claude/settings.json`. Enforcement is not attempted and is stated as
impossible rather than left as an open intention.

## Reasoning

**The plugin cannot warn about its own absence.** Any warning it emits needs
its hooks, and its hooks need it installed; the case worth warning about is
precisely the one where it is not. A warning shipped inside the plugin reaches
exactly the people who do not need it. This is the whole argument, and it
disqualifies the user's proposal as literally stated.

What does reach an account with nothing installed is a file the repository
already carries and Claude Code reads anyway. That is `CLAUDE.md`. It needs no
interpreter, no hook and no plugin on the reader's machine: once written and
committed it is ordinary text in ordinary context. That independence is the
whole reason it works, and it is why the note is text rather than a script that
runs on arrival.

Why each alternative lost:

- **Enforce installation** -- not available to a project. Only managed settings
  can, and that is an administrator's lever, not a repository's.
- **Ship the warning in the plugin** -- the chicken-and-egg above.
- **A pop-up with options** -- Claude Code gives a plugin no modal to draw, and
  a project even less. The nearest honest equivalent is text instructing the
  agent to put the choice to the user, which is what the note does.
- **Commit `.claude/settings.json` alone** -- it cannot install, and its only
  visible effect is a line in a tab. Kept as a supplement, rejected as the
  mechanism.
- **Do nothing and document the gap** -- the gap is in the one guarantee this
  project exists to make. Documenting it in the ledger tells the people who
  already have the plugin and nobody else.

Two details were decided against the obvious choice:

- **Top of the file, not appended.** A warning under a long `CLAUDE.md` is a
  warning nobody reads, and this one only matters before work starts.
- **It must tell the agent how to know the plugin is already running**, by the
  presence of the `# Project memory (decision-ledger)` briefing its SessionStart
  hook injects. Without that test the note nags the people who did what it
  asked, which is the noise failure REJ-0004 rejected.

The note also says plainly that the records are readable with nothing
installed. That is true by design (ADR-0002) and it keeps the warning honest:
what stops is recording, not comprehension. Overstating it would be the kind of
claim ADR-0053 was written about.

## Cost

The note depends on the arriving agent honouring `CLAUDE.md`. That is strong in
practice and is not a guarantee, and this is the ceiling of what a repository
can do -- so the gap is narrowed, not closed, and the record says so rather
than implying otherwise.

It also writes into a file the project owns, at the top, which is intrusive.
Mitigated rather than waved away: the block is delimited by markers, idempotent,
preserves the file's existing line endings, and leaves surrounding content
alone -- all four asserted by tests, including that a `.claude/settings.json`
it cannot parse is left exactly as found instead of replaced.

## Re-evaluation trigger

Any of:

- A project reports the note appearing for someone who *does* have the plugin
  installed -- the already-active test is then not working.
- Claude Code gains a way for a repository to require or prompt an install,
  which would replace the mechanism outright.
- A user reports the block being overwritten, duplicated, or damaging their
  `CLAUDE.md`.

## Conclusion & consequences

Creating or adopting a ledger is not finished when the folders exist. The
`decision-ledger` and `ledger-adopt` skills now run `continuity_note.py` and
tell the user they did.

The general rule this project should keep: **a protection that depends on being
installed cannot be the thing that warns you it is missing.** Where the gap
matters, the warning has to live somewhere that survives the plugin's absence,
and in a repository that means a committed file.

## Diversions & Pivots

**The stated check count, drifted a fifth time.** While finishing this, the
README was found claiming 401 checks against a real 421. ADR-0051 recorded the
third instance and set "a fourth justifies a general pass"; ADR-0053 made that
pass over the install pages but left this number alone, so it drifted again.
Fixing it a fifth time by hand would have been the same mistake, so the suite
now asserts it: a final check compares every count stated in the README with
the number of checks actually registered. It is self-counting, which the first
draft got wrong by one -- it registered two checks while assuming one. Verified
by setting the README to 399 and watching it fail.

## User's own words

> "Someone will install this repo only when they need to maintain the workflow,
> and specifically the cold-start guide, right? ... But if they start working on
> this project without installing in the account (if they switched the Claude
> Account), then further tracking and documentation will be stopped. ... then
> should we enforce to install the skill-first before resume working on the
> project? If we can't enforce them, then at least start with a capital
> "WARNING" message at the beginning of the first answer of the new user's
> account with a pop-up kind of message ... So the WARNING message with these
> kind of option will indirectly force them to install the skill before
> resuming in the project."

Asked afterwards whether the warning would then head every reply until they
installed it:

> "It will be at the beginning of all the responses still the user install it,
> right?"

It will not, and the note was changed because of the question. `CLAUDE.md` is
context, not a hook: it is read once per session and the agent decides what to
do with it. The note now says to raise it once, at the start of the first
reply, and then drop it -- there is no mechanism that could repeat it every
turn, and claiming otherwise would have been false.

Then, on whether it needs Python on the newcomer's machine:

> "Also if someone is working on the directory the warning script will run on
> python, till the installation is done, right?"

No -- and this is the design's main strength. The script runs once, at setup,
on the machine of whoever already has the plugin. It writes text and exits. The
newcomer's machine runs nothing: no Python, no hook, no plugin. The warning is
committed text being read as ordinary context.
