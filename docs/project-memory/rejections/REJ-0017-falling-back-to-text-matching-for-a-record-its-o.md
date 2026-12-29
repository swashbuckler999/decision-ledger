---
id: REJ-0017
type: rejection
title: Falling back to text matching for a record its own paths exclude
date: 2026-12-29
status: rejected
supersedes: []
superseded_by: null
reverses: []
related: [ADR-0082, ADR-0081]
tags: [pre-compact, schema]
paths: [scripts/pre_compact.py]
---

# REJ-0017: Falling back to text matching for a record its own paths exclude

## What was proposed

When a record's declared `paths:` exclude every file in flight but its body
names one of them, list it in the manifest anyway -- fall through to the text
matching that ADR-0079 shipped, and show it as an ordinary match. The
attraction is that it needs no new output and no new concept: one matching
pipeline, with declared paths as a hint rather than an answer.

## Why it was rejected

It makes a correct `paths:` worth nothing. The field's entire value is that a
record which says what it governs is no longer guessed at; if a record that
says "not this file" is listed as governing this file whenever its prose
happens to mention it, then every careful author has bought exactly the
over-reporting they were trying to escape, and the field is decoration.

It also hides the actual finding. The interesting fact is not "this record may
apply" -- it is "this record's declared scope and its own text disagree",
which is a defect in the record and is worth a person's attention. Folding it
into the list reports a weaker thing and loses the stronger one.

## What was chosen instead

A separate line, under the list, naming the records whose declared scope
excluded them while their text named a file in flight -- said even when nothing
matched at all. The exclusion stands; the silence does not. See ADR-0082.

## What would reverse this

Evidence that readers ignore the separate line -- a mis-declaration surfaced
and then left unfixed across several sessions -- which would mean the
distinction is real to the design and invisible in practice, and the record
would be better in the list with a mark than in a footnote nobody reads.
