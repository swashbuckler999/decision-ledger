---
id: ADR-0073
type: decision
title: Redact where the plugin reads, check where it cannot
date: 2026-12-15
status: accepted
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0002, ADR-0028, ADR-0071, ADR-0072, REJ-0004]
tags: [security, hooks, adoption, backfill]
---

# ADR-0073: Redact where the plugin reads, check where it cannot

## Discussion
The external review listed secret redaction as P1 and nothing had addressed
it. Working out where it belongs turned up a constraint that decides the
shape of the answer.

Three paths read text the user did not hand over one at a time:

- **`mine_history.py`** prints commit subjects and bodies verbatim, and a
  backfill turns those into records. People paste keys into commit messages.
- **`scan_project.py`** reads the head of every candidate document when
  adopting a project, and quotes from it into a proposal.
- **`post_tool_use.py`** writes a path per edit into the activity trail. It
  stores no file contents, so it cannot leak a value -- but a path like
  `secrets/prod-aws.key` names what it holds.

Then the constraint. **No hook ever sees a record's body.** `new_record.py`
scaffolds frontmatter and a title; the agent writes the body straight to the
file. There is no interception point, so "redact before storage" cannot be
implemented as a filter on the way in. Anything written into a record is
already on disk before the plugin can look.

## Decision
Redact at the points the plugin itself produces the text, and check at the
one point it cannot.

**Redact.** `redact(text)` in `_ledger.py` masks secret-shaped text and
returns what it masked. Applied in `mine_history.commits()` -- at the source,
so the summary, the JSON and anything a skill copies out all see the masked
form -- and in `scan_project.read_prefix()`.

**Say so.** The mining summary names what it masked. Silent redaction is the
failure mode this project exists to avoid; the commits still hold the
original, and the output says so rather than implying the history was clean.

**Check.** `secret_warning` in the Stop gate reads the ledger files this
session touched, reports the file and the kind, and says the record is
append-only and the credential needs rotating because it has been on disk.
Scoped to changed files, not the whole ledger, because a per-turn cost that
grows with the ledger is the shape of problem ADR-0071 was about.

**Exclude.** `never_read` in `.ledger.json` takes globs. A project knows its
own secret files by name, and naming them beats matching their contents.

**Ten patterns, no more.** Each either names its issuer (AWS, GitHub, Slack,
Anthropic, OpenAI, Google, private key blocks, JWTs) or requires a
credential-ish word next to a long opaque value. A bare long hex string is
not included: in this repository it is a commit sha far more often than a
secret.

## Reasoning
**Why not redact on the way into a record.** There is no such point, as
above. Pretending otherwise would have produced a feature that passes a test
and protects nothing.

**Why the warning rather than refusing the write.** A hook that rejects an
edit to a record would block the agent from fixing the record. And the value
is already on disk by then: the honest action is to say so and tell the user
to rotate, which is true whatever happens to the file next.

**Why so few patterns, with false positives tested explicitly.** A redactor
that mangles ordinary prose gets switched off, and then nothing redacts
anything -- REJ-0004's failure in a new costume. The test asserts that commit
shas, `sha256:` digests, record filenames and config key names survive
untouched, because a ledger is mostly prose about exactly those things.

**Why the test builds its secrets from pieces at runtime.** A literal
credential-shaped string in `tests/test_hooks.py` would be committed to a
public repository. It would trip GitHub's push protection, and it would make
this repository's own history an instance of the thing the feature prevents.
Every sample is concatenated at runtime.

**Why the warning does not quote the value back.** Asserted by the test. A
warning that repeats the secret puts it in the transcript as well as the
file.

## Cost
- A fifth warning on the Stop hook. The noise question against that hook is
  now overdue rather than merely open.
- `never_read` is a fourth config key, and like the others it is silent when
  set to something unusable.
- Redaction is a net with holes. An in-house token format matches nothing
  here, and `never_read` is the answer for it -- which requires knowing to
  use it.
- A false positive now mangles a mined commit body. Masked text in a proposal
  is visible and recoverable from git; it is the right direction to fail in,
  but it is not free.

## Re-evaluation trigger
A real secret getting through to a committed record -- then patterns are not
enough and the answer is a pre-commit hook or a real scanner as an optional
dependency.

Or a false positive that mangles something a user needed, which would mean
the assigned-credential pattern is too loose and should require an issuer
prefix like the rest.

## Conclusion & consequences
The three reading paths mask what they find and say that they did, the one
path that cannot be filtered is checked before a commit instead, and a
project can name its own files to keep out.

What is still true, and is in the README rather than only here: if a secret
reaches a record and the commit lands, the ledger's append-only promise is
exactly what makes it expensive. The plugin can now say so at the point it
matters. It cannot undo it.

## Diversions & Pivots

## User's own words

> "Please finish one-by-one which you are able to finish without stopping for
> confirmation from me. Also keep on pushing once they are tested and done
> during the development."
