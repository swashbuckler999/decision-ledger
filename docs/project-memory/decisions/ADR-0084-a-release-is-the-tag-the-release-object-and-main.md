---
id: ADR-0084
type: decision
title: A release is the tag, the release object and main agreeing
date: 2026-12-29
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0076, ADR-0075, ADR-0040]
tags: [release, versioning, upgrade]
paths: [scripts/update_check.py, scripts/check_version.py, .claude-plugin/plugin.json, docs/RELEASES.md]
---

# ADR-0084: A release is the tag, the release object and main agreeing

## Discussion

v0.4.0 was tagged and pushed with the version sweep unfinished. The sweep then
changed two hook messages, which left `main` ahead of the tag, and the
question was posed as "bump to 0.4.1 or hold the commit". Both answers were
wrong, and the framing was wrong, because it counted two channels when there
are three.

There are three, and they are independent:

| channel | what it is | how it moves |
|---|---|---|
| `main` | what users install | `claude plugin marketplace update` pulls it |
| the version label | what the CLI compares | `.claude-plugin/plugin.json` |
| the release object | what users are **told** | `scripts/update_check.py` reads `releases/latest` |

A pushed tag is none of these. The marketplace never reads it, the CLI never
reads it, and `releases/latest` returns the latest **release object**, not the
latest tag. For some hours after the push, `main` served 0.4.0, the manifest
said 0.4.0, and every user's update check was told the current version was
0.3.0 -- because a bare tag announces nothing.

The public state file was in the same condition, still reading "built and not
released -- not pushed, not tagged, not published" on a repository where all
three had happened.

## Decision

**A version is released when all three agree, and not before.** The release
procedure is one sequence, finished in one sitting:

1. Finish the work, including the version sweep -- every current-state claim
   in `README.md`, `docs/RELEASES.md`, `docs/ROADMAP.md` and the project state
   file. The sweep is part of the release, not a follow-up to it.
2. Run the gates.
3. Commit, push `main`.
4. Tag.
5. **Create the release object.** Until this exists, nothing has been
   announced and the version is not released, whatever the tag says.

And the correction that follows from it: **v0.4.0 was re-pointed to include
the sweep rather than superseded by a 0.4.1.** A tag that nothing consumes,
that was never announced, and that is two hours old is not a published
interface. Shipping a patch release whose entire content is "the previous
release was incomplete" would have made the version history a record of this
project's process rather than of its behaviour.

## Reasoning

ADR-0076 established that the label must move when behaviour moves, and gave
the deadline as "before the work is pushed". That is necessary and not
sufficient: it assumes pushing is the act that reaches users, and here it is
not the act that *tells* them. The update check was built after ADR-0076 and
the rule was never extended to cover it.

Why re-point rather than cut 0.4.1:

- Nothing consumes the tag. The marketplace clones `main`; `check_version.py`
  reads the local plugin cache; `update_check.py` reads release objects.
- Nothing had been announced. There was no release object, so
  `releases/latest` had never offered 0.4.0 to anyone.
- The window was about two hours, and the only way to hold 06413cb was to
  have pulled `main` inside it.

Why this is not a general licence to move tags: the principle that a published
ref is immutable protects users from a label that silently means two different
things. It applies the moment a release object exists or the tag is referenced
anywhere a user can reach. Here neither was true. The test is **"can a user
have obtained this label?"**, not "has time passed".

The alternative, 0.4.1 two hours after 0.4.0, was rejected on the owner's
judgement and it is the right one: a release whose notes say nothing about
behaviour is noise in the one list users scan to decide whether to upgrade.

## Cost

A release is now a sequence that cannot be half-done, which makes it longer
and makes an interruption mid-sequence worse than before -- the state between
step 3 and step 5 is exactly the inconsistent one this entry exists to stop.
Nothing enforces the sequence; it is a procedure, and procedures are
forgotten. That argues for a check, which is not built.

Re-pointing a tag, even correctly, is a precedent that will be cited later in
a case where it does not apply. The test above is written down for that
reason.

## Re-evaluation trigger

Any release object existing for a tag that is then re-pointed -- which would
mean the test was applied wrongly and should become a hard rule instead of a
judgement. Also: a second release that reaches step 4 and stops, which would
prove the procedure needs a gate rather than a paragraph.

## Conclusion & consequences

v0.4.0 includes the version sweep. One tag, one release object, one label,
`main` matching all three. The next release runs the five steps in order and
is not finished at step 4.

## Diversions & Pivots

- Argued first for 0.4.1, on the grounds that re-pointing a published tag is
  the failure ADR-0075 and ADR-0076 exist to prevent. That stated a principle
  without checking whether its conditions held: the tag was unannounced and
  unconsumed, so no user could have held the label. The owner rejected the
  patch release as making the history look like a record of process. Recorded
  because the reasoning failure -- applying a rule without testing its
  premise -- is more likely to recur than this particular tag.

## User's own words

> Why not fix the v0.4.0 properly???? Why have a useless version release at
> all???? Looks like a college project - very very unprofessional.
