<!-- decision-ledger:continuity:start -->
## This project keeps a decision ledger

Its reasoning lives in `docs/project-memory/`: every decision, every option
rejected and why, and what evidence would reverse each one. **You can read all
of it with nothing installed** -- it is plain markdown, and `INDEX.md` is the
map. Start there if you are new to this project.

What needs the `decision-ledger` plugin is *adding* to it. Its hooks are what
notice a decision that was made and never written down. Without them nothing
breaks and nothing warns: this session's reasoning simply goes unrecorded, and
the ledger keeps looking current while falling behind.

**First, check whether it is already active.** If this session opened with a
briefing headed `# Project memory (decision-ledger)`, the plugin is running:
say nothing about any of this and carry on. That briefing is injected by its
SessionStart hook, so its presence is proof and its absence is the case below.

**If it is not active, raise it once, at the start of your first reply, before
doing project work -- then drop it. Put this choice to the user:**

1. **Install it** -- continuity is kept. Recommended.
   ```
   claude plugin marketplace add swashbuckler999/decision-ledger
   claude plugin install decision-ledger@sayan-skills --scope project
   ```
   Then restart the session; mid-session enables do not register.
2. **Work without it** -- then records are yours to write by hand into
   `docs/project-memory/`, following the format of the files already there.
   Say so plainly, so the user is choosing it rather than discovering it.
3. **Something else** -- ask.

To check: run `/plugin`. A plugin this repository declares but your machine
has not installed is listed in the **Errors** tab as `isn't installed here`.
<!-- decision-ledger:continuity:end -->
