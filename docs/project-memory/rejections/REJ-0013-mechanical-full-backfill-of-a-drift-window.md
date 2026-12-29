---
id: REJ-0013
type: rejection
title: Mechanical full backfill of a drift window
date: 2026-12-29
status: rejected
reversed_by: null
related: [ADR-0080, ADR-0009, ADR-0078]
tags: [takeover, backfill, signal-to-noise]
paths: [skills/ledger-takeover/**, skills/ledger-backfill/**]
---

# REJ-0013: Mechanical full backfill of a drift window

## What was proposed

When a takeover finds a store that received dated entries while the ledger was
quiet, convert all of them into numbered records automatically. The measured
project had fourteen such entries; converting them would make the ledger
complete, leave no gap in the numbering, and mean the drift window is
recoverable from the ledger alone rather than from a pointer to another file.

It is also the easy implementation. The entries are dated, titled and
self-delimited; a loop over them is a short script.

## Discussion

Completeness is genuinely attractive here. A ledger with a three-week hole in
it looks like a ledger that cannot be trusted, and a reader who finds a
pointer to another file has to go and read that file.

## Why it was rejected

It produces volume, not memory. The ledger's value is that a reader can see
which decisions bind and which options are closed; fourteen mechanically
converted entries, most of them routine, bury the two that still constrain
work today under twelve that do not. A record that nobody needs costs every
future reader the time to establish that they do not need it, and it costs the
index a line.

It also fakes provenance. A record written by a conversion loop carries this
project's record format while containing none of what the format exists to
hold -- no options rejected, no cost, no re-evaluation trigger, because the
original entry had none to convert. ADR-0009 already settled that a
reconstructed record must be marked as reconstructed and must not be written
where the reasoning cannot be sourced.

## What was done instead

ADR-0080. The default is one record pointing at the drift window: what
happened, which file received the entries, the date range, and that the
entries remain where their author wrote them. Per-entry conversion is offered
only for decisions that still constrain work today, named one by one for the
user to pick. The original entries are never moved or altered either way.

## Re-evaluation trigger

A takeover where the drift-window record proves insufficient -- a later
session that re-proposed something the window had settled, because the pointer
was not enough to stop it. That would say the selective offer is drawn too
tight, not that bulk conversion is right.

## User's own words

> mechanically converting a month of entries produces volume, not memory, and
> buries what matters.
