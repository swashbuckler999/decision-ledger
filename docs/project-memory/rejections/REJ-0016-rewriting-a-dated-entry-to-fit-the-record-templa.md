---
id: REJ-0016
type: rejection
title: Rewriting a dated entry to fit the record template
date: 2026-12-29
status: rejected
reversed_by: null
related: [ADR-0080, ADR-0009, REJ-0013]
tags: [takeover, append-only, safety]
paths: [skills/ledger-takeover/**]
---

# REJ-0016: Rewriting a dated entry to fit the record template

## What was proposed

When a takeover moves an existing entry into the ledger, rewrite it into this
project's record format on the way: fill in the missing sections, normalise
the heading, correct the obvious errors, and produce a record that looks like
every other record. A ledger whose entries are formatted inconsistently is
harder to read, and the takeover is already touching the file.

## Discussion

The appeal is uniformity, and uniformity is worth something: the record format
exists because a reader who knows where the re-evaluation trigger lives can
find it in every record without reading the whole file.

## Why it was rejected

The entry is somebody's own account of what they decided, written on the day
they decided it. Rewriting it replaces a primary source with a paraphrase,
and no later reader can tell which words were the author's. A takeover that
passes its own test but silently edits history has failed the only check that
matters -- the content is the thing being preserved, and the structure is
merely where it sits.

There is also nothing to fill the missing sections *with*. An entry with no
rejected options and no stated cost did not omit them by accident of format;
the reasoning was not written down. Filling the template would mean inventing
it, which ADR-0009 already forbids for reconstructed records.

Where an entry does not fit the template, the entry wins and the template
bends. That is the only ordering that keeps the ledger a record rather than a
retelling.

## What was done instead

ADR-0080's second constraint: reorganise structure, never rewrite content.
An entry that must move, moves whole -- copied byte for byte, keeping its date
and its exact words. The takeover's own verification includes a command
proving no dated entry's text changed, run before the commit.

## Re-evaluation trigger

Do not revisit -- the objection is structural. Reformatting cannot be done
without replacing the author's words with somebody else's.

## User's own words

> Reorganise STRUCTURE, never rewrite CONTENT -- entries keep their dates and
> exact words; where an entry must move, it moves whole.
