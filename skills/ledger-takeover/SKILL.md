---
name: ledger-takeover
description: Take over a project's documentation completely when the ledger has drifted -- records piling up outside it, routing pointing elsewhere, or a layout from an older plugin version. Surveys what exists, shows a plan, asks only what the files cannot settle, and makes the whole change as one revertible commit. Reorganises structure; never rewrites a single dated entry's words.
when_to_use: Use when a ledger EXISTS but is no longer where the project writes things down -- the briefing says a standing instruction outranks it, says the ledger has gone quiet, or says the ledger predates the installed layout -- or when the user asks to take over the docs, reorganise the ledger, fix the drift, or migrate it. For a project with no ledger at all use decision-ledger or ledger-adopt; to reconstruct records from history use ledger-backfill; to write one record use decision-ledger.
allowed-tools: Read, Write, Edit, Glob, Grep, Bash(python *), Bash(git log *), Bash(git status *), Bash(git diff *), Bash(git add *), Bash(git commit *)
---

# Take the documentation over

> **Running a script from a skill.** `scripts/` is in the *plugin*, not in the
> user's project. Use the absolute paths in the project-memory context block
> injected at the start of the session, under "Running the ledger scripts".
> Always pass `--project "<absolute project root>"`.

A half-owned ledger is the worst of the three states. The failure this skill
exists for was measured: a project adopted correctly, its old decisions
document closed, its `CLAUDE.md` still routing decisions to that document.
Decisions landed there daily for three weeks while the ledger received
nothing and every surface reported healthy. Two stores, contradictory routing,
and no authority anywhere.

**Partial ownership is worse than either full ownership or none.** So this
skill does not repair one symptom. It takes the project's documentation over:
reads what is there, arranges it into the ledger's structure, asks where it
cannot decide, and maintains it from then on.

## The one rule that bounds everything here

**Reorganise STRUCTURE. Never rewrite CONTENT.**

Every dated entry keeps its date and its exact words. Where an entry must
move, it moves **whole** -- copied byte for byte, not summarised, not
reformatted, not "tidied", not corrected. If an entry does not fit the
template, the entry wins and the template bends.

A takeover that passes its own test but silently edits history has failed the
only check that matters. Verify this explicitly before you commit, with a
command, not by recollection.

## Why this is a skill and not a hook

A hook gets one shot at stdout and no reply. It can never ask a clarifying
question, so it can never be trusted to restructure anything. The hooks'
only job here is to **detect drift and name this command**. That also removes
the auto-update hazard structurally rather than by policy: an update cannot
restructure a project, because the code that restructures only runs when a
person invokes it.

## 0. Refuse to run against a dirty tree

```
git status --porcelain
```

Any output at all: stop and say so. The user's exit from this operation is
`git revert` of one commit, and that only works if the commit contains
nothing but this run. Say that in the plan, before they approve the entrance,
so they can see the exit.

No git at all: refuse as well. Nothing here is worth doing without a way back.

## 1. Survey

Read, write nothing:

- `.ledger.json` -- which paths it claims, what it marks `adopted`,
  `backfilled`, `frozen`, and what `structure` it records (absent means 1).

  **Its `notes` field is a human comment. No runtime code reads it, nothing
  validates it, and it may be months stale.** Never establish what exists from
  `notes`. Establish it from the filesystem and from history -- `ls`, and
  `git log --oneline -- <path>` -- every time. A run that trusted a note
  saying a file did not exist overwrote a committed, append-only file that
  did (ADR-0085).
- `validate_paths.py --project "<root>"` -- **first**, before anything else:
  every path `.ledger.json` claims, reported present or absent. A configured
  path that is not there is drift, and a path that is there when the notes say
  it is not is worse (ADR-0085).
- `scan_project.py "<root>"` -- what the project actually keeps and where. The
  path is positional; this script takes no `--project`.
- Every `CLAUDE.md` and `AGENTS.md`, nested ones included -- the routing that
  outranks the config on every turn.
- The records already in the ledger: how many, and the newest one's date.
- `git log --since=<that date> --oneline | wc -l` -- the size of the drift
  window.
- Where records have actually been landing: which files gained dated entries
  during that window.

State the survey as facts with numbers. "Adopted 25 Nov, 22 records, newest
7 Dec, painted over by 60 commits, 14 dated entries added to `DECISIONS.md`
since" is a survey. "The ledger seems out of date" is not.

## 2. Plan

One list, each line an action on one file, grouped as:

- **Routing** -- the exact edit to each instruction file: the line as it is
  now, and the line that replaces it. Never a paraphrase of the edit.
- **Stores** -- which file ends in which state, and which currently-closed
  store is being re-opened read-only or redirected.
- **Structure** -- directories created, files moved **whole**, the
  `structure` key being written.
- **Backfill** -- see section 4; default to almost none.
- **Untouched** -- everything else, named, so the user can see the blast
  radius is bounded.

End the plan with the exit: one commit, revertible with
`git revert <sha>`, and the statement that no dated entry's text is altered.

## 3. Ask only what the files cannot settle

Few questions. Each with a recommended default, so the user can say "all
defaults" and be done. Ask about:

- A routing edit to a file they maintain by hand (always ask -- it is theirs).
- A store the survey cannot place: adopted, backfilled, frozen, or re-opened.
- Whether a still-load-bearing old decision should become a record (section 4).

Do not ask what the files already answer. A question whose answer is in
`.ledger.json` is a question that teaches the user to stop reading them.

## 3b. Backfilling `paths:` is takeover's job, and only takeover's

Records written before the `paths:` field existed declare nothing, so the
compaction manifest can only guess at them. Filling the field in is
**metadata, not entry text** -- it adds a frontmatter line and changes not one
word of what anybody argued -- so it does not breach the rule above. But it
touches every record in the project, which makes it exactly the kind of
sweeping change that must be proposed, approved and committed once, and
**never** happen as a side effect of anything else. No hook does it. No
ordinary session does it. Only a run of this skill, with the user's yes.

In the plan, list it as its own group: how many records lack the field, the
globs proposed for each, and the fact that nothing else in those files
changes. Where the right globs cannot be read off the record, say so and leave
the field empty rather than guessing -- an empty `paths:` is honest and the
manifest handles it; a wrong one silently binds the wrong files.

After the run, confirm with a diff that every change to a record file was the
addition of one frontmatter line.

## 4. Backfill stays opt-in and selective

Mechanically converting a month of entries produces volume, not memory, and
buries what matters under what does not. The default is **one record** that
points at the drift window: what happened, which file received the entries,
the date range, and that the entries remain where their author wrote them.

Offer per-entry conversion only for a decision that is **still
load-bearing** -- one that constrains work today. Name each one and let the
user pick. Never convert in bulk because bulk is easier.

## 5. Execute, on approval, as one commit

In this order:

1. Create directories and write the config, including
   `"structure": <the installed plugin's STRUCTURE_VERSION>`.
2. Move whole files. Verify each move preserved bytes.
3. Apply the approved instruction-file edits.
4. Write the drift record and any approved backfill records.
5. Rebuild the index: `build_index.py --project "<root>"`. If the project
   keeps a hand-written `INDEX.md`, the script refuses it, correctly -- it
   never overwrites a file it did not generate. **The route is
   `build_index.py --adopt --project "<root>"`**, which keeps any prose above
   the first table, replaces the hand-maintained tables with generated ones,
   and writes the marker so later rebuilds are ordinary. Do not rename or move
   the old index: it is not a dated entry, it is a derived view, and renaming
   it would leave the project with two maps (ADR-0085).
6. Refresh the briefing -- the state file -- to say what is now true.
7. Check the **whole staged commit**, not just the record directories:
   `git diff --cached --numstat` and confirm every ledger-owned file shows
   `0` deletions. A file at a configured path outside
   `decisions/`, `rejections/` and `change-requests/` -- the briefing, the
   changelog, the constraints file -- is ledger-owned too, and a check
   filtered to the record folders passes while such a file is being
   overwritten. That is exactly how a committed append-only file was lost
   (ADR-0085). Any deletion in any ledger-owned file: unstage everything and
   stop.
8. One commit. Say the sha, and say `git revert <sha>` undoes the whole run.

Then start a fresh session and confirm the briefing says **nothing** about
structure, routing or staleness. If it still speaks, the takeover did not
finish; say so rather than declaring it done.

## 6. Running it twice writes nothing

A takeover that finds nothing to change writes nothing and says so. That
idempotence is the cheapest regression test this operation has, and it is
what guarantees continuity: a project several versions behind migrates in
**one** run, not by replaying each version in turn, and a project already
current is a no-op rather than a churn.

Before finishing, run the survey again. If it still reports drift, the run is
incomplete. Report that plainly instead of reporting success.

## 7. Maintain

After a takeover the ledger owns the project's documentation. From then on the
ordinary skills apply: `decision-ledger` for each record, `wrap-session` at
the end of a session, `cold-start` on arrival.

## What a takeover never does

- Rewrite, reformat, summarise or correct a dated entry's text.
- Delete anything. A superseded file is frozen and kept, never removed.
- Run unattended, on an update, or from a hook.
- Run against a dirty tree, or without git.
- Convert a month of entries into records because it can.
- Leave the project legible only to the plugin. Delete `.ledger.json` and a
  human with no tooling must still be able to follow the tree by reading it.
  If that is not true after the run, the project has been made dependent, not
  documented.
