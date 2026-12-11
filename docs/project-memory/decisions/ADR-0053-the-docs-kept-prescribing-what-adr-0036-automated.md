---
id: ADR-0053
type: decision
title: The docs kept prescribing what ADR-0036 automated
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: [ADR-0036, ADR-0051, ADR-0046]
tags: [docs, install, drift, tests, cross-platform]
---

# ADR-0053: The docs kept prescribing what ADR-0036 automated

## Discussion

A third party ran the plugin past a search assistant and sent back a caveat:
the hook commands use `||`, Windows PowerShell 5.1 cannot parse it, so on
Windows without Git Bash every turn throws a syntax error. Three remedies
were offered — install Git Bash, upgrade to PowerShell 7, or strip the
fallback.

Checked before acting. The parse failure is real, and reproduced here:

```
At line:1 char:40
+ python "C:/x/scripts/session_start.py" || python3 "C:/x/scripts/sessi ...
+                                        ~~
The token '||' is not a valid statement separator in this version.
```

cmd.exe runs the same string fine; PowerShell 7 parses it fine; 5.1 does not.
The official hooks reference confirms the shell: shell form is `sh -c` on
macOS and Linux, Git Bash on Windows, "or PowerShell when Git Bash isn't
installed."

**But none of this is new.** ADR-0036 states the same scenario, in the same
terms, as the trade it accepted: *"on Windows without Git Bash, hook commands
run under PowerShell, and PowerShell 5.1 cannot parse `||`."* Its
re-evaluation trigger is a Windows user **reporting** a parse error. That has
not happened — a search assistant reading the README and restating its own
caveat is not a field report. README lines 523-525 carry the caveat and the
same three remedies the report offered.

So the report was the project's own published documentation handed back. The
trade stands.

**What the check did find, in four places, is a real defect.** ADR-0036 added
the `|| python3` fallback in a commit titled *"Handle python vs python3
instead of documenting it"* — and the documenting was never removed:

| Where | What it still said |
|---|---|
| `INSTALL.md` prerequisites | the hooks invoke `python`, not `python3` |
| `INSTALL.md` troubleshooting | edit all five commands by hand; "a future version should detect this; it currently does not" |
| `AGENT-INSTALL.md` prerequisites | an installing agent should edit `hooks/hooks.json` and "tell the user you did this" |
| `AGENT-INSTALL.md` troubleshooting | `python: command not found` → edit `hooks/hooks.json` |

"A future version should detect this; it currently does not" had been false
for seventeen days. The instruction is not merely redundant: it mutates a
file inside the plugin cache that `claude plugin update` overwrites, so it
silently undoes itself at the next upgrade and the reader concludes the
plugin broke. The `AGENT-INSTALL` copy is worse, because it tells an agent to
do it unprompted on a machine where nothing was wrong.

This is the **fourth** instance of one fact written in two places drifting,
which is precisely ADR-0051's re-evaluation trigger.

## Decision

The `||` stays. Four passages are corrected to say the fallback is automatic
and that editing `hooks/hooks.json` is wrong. A troubleshooting row is added
naming the PowerShell 5.1 parse error by its exact text, so someone who hits
it can search for it.

`test_the_install_docs_match_the_hook_commands` asserts that every hook
command still carries the fallback, that neither install page prescribes the
hand-edit, and that both say the fallback is automatic. Verified by reverting
only the two documents with the test in place: four checks fail, naming each.
Suite: 406 passed.

Honouring ADR-0051's trigger, the pass that found these went wider than the
one report: every claim in the install pages about what the code does *not*
do was re-checked against the code. The four above were the only false ones.

## Reasoning

Why the trade is not reversed: ADR-0036's trigger asks for a user hitting it,
and the alternative it names — a single `python` form plus a `userConfig`
interpreter option — reinstates a manual step for every macOS and most Linux
users to spare a narrower Windows configuration. The failure modes are not
symmetric. The PowerShell case fails **loudly**, on the first turn, with a
message naming the exact token, next to a README paragraph that explains it.
The POSIX case failed **silently**: installed, validated, listed five hooks,
did nothing. This project treats a protection that quietly does nothing as
its most serious failure, so trading a loud failure for a silent one is the
wrong direction, even when the loud one is more disruptive to the person who
hits it.

Exec form (`args`) would remove the shell entirely and was reconsidered here
rather than taken on ADR-0036's word. It cannot work: it accepts one
interpreter name, and there is no name that resolves everywhere — `python` is
absent on modern macOS and on Debian without `python-is-python3`, and
`python3` on Windows can resolve to a Store stub that produces nothing.
`args` trades a narrow loud failure for a broad silent one, which is the same
mistake in a different shape.

Alternatives for the docs:

- **Delete the python3 passages outright.** Rejected: a reader on a
  python3-only box needs to be told it is handled, or they will go looking.
- **Leave them and add a note.** Rejected — this is the fourth drift, and a
  correction sitting beside a wrong instruction is still a wrong instruction
  for whoever reads only one of them.

## Cost

The new test is coupled to the documents' wording: rephrasing "falls back" or
"try both" out of both pages breaks it until the test is updated. Intended.

It checks the two install pages only. The README's own caveat is unguarded,
and the `||` remains a real hazard on one Windows configuration — documented,
not solved.

## Re-evaluation trigger

ADR-0036's trigger is unchanged and still the one that matters: **a Windows
user without Git Bash reporting a parse error.** A search assistant restating
the README does not count, and neither does this record. If a real user hits
it, revisit `userConfig` as ADR-0036 directs.

## Conclusion & consequences

- Nobody should ever edit `hooks/hooks.json` to add `python3`. The fallback
  is in every command, and the edit is discarded on upgrade.
- The PowerShell 5.1 parse error is a documented, accepted trade with three
  one-line remedies, in the README and now in the troubleshooting table.
- A report that matches what the project already published is still worth
  checking: this one was correct, already known, and led to four false
  instructions that had nothing to do with it.

## Diversions & Pivots

<!-- Append-only. Empty at creation. Never edit entries above this line. -->

## User's own words

> "I was checking the Skill through Google Search AI, and got a small input
> which might be useful for you."
