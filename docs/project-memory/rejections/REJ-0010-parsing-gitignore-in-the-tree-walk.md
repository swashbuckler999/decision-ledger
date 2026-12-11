---
id: REJ-0010
type: rejection
title: Parsing .gitignore in the tree walk
date: 2026-12-12
status: rejected
supersedes: []
superseded_by: null
related: [ADR-0047]
tags: [change-detection, simplicity, no-git]
---

# REJ-0010: Parsing .gitignore in the tree walk

## Discussion
ADR-0047's walk needs to not fingerprint 40,000 files of dependency tree. The
reporter proposed the bounds it now has — skip `.git`, `node_modules`,
`.venv`, `__pycache__`, `dist`, `build`, cap the file count — and one more:
"honour `.gitignore` where parseable".

## Rejection
No `.gitignore` parsing. A fixed skip list of directory names, a file cap and
a clock, and nothing else.

## Reasoning
The walk only ever runs where there is no git. A project with no git that
nonetheless keeps a carefully tuned `.gitignore` is not the common case, and
the gain in that case is small.

Against it: gitignore syntax is deceptively large — negation, directory-only
patterns, `**`, anchoring, per-directory files, precedence between them. A
half-correct implementation is a bug factory, and the two ways of being wrong
are not symmetric. Too lenient, and a generated file gets named as changed:
over-reporting, which is the direction this module already chooses when it
cannot tell. Too strict, and a real source file is excluded from detection
silently — the exact failure mode ADR-0047 exists to end.

Writing a parser whose worst outcome is a silent protection gap, in order to
fix a defect that *was* a silent protection gap, is the wrong trade at any
level of effort. Where git exists, git does this perfectly and is already the
primary source.

## What was given up
A non-git project with a large ignored directory not on the skip list will
have those files fingerprinted and, if they change, named by the Stop gate.
Noise, bounded by the cap.

## What would reverse this
A real project reporting the Stop gate naming generated files. The first
response is to add the directory name to `SKIP_DIRS`, which is one line. Only
if that keeps happening across unrelated projects does a dependency like
`pathspec` become worth the weight — and a vendored hand-rolled parser never
does.
