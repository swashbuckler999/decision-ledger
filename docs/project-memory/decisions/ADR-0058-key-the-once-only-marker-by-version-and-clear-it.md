---
id: ADR-0058
type: decision
title: Key the once-only marker by version, and clear it on upgrade
date: 2026-12-12
status: accepted
supersedes: []
superseded_by: null
related: [ADR-0045, ADR-0057, REJ-0009]
tags: [install, hooks, upgrade]
---

# ADR-0058: Key the once-only marker by version, and clear it on upgrade

## Discussion

The notice that tells a project the plugin is installed but inactive is said
once and then remembered, in the plugin's data directory, keyed by a hash of
the project path. Nothing else: no version, no expiry.

So the mute outlives the release that set it. The marker written by 0.1.1 at
10:57 on 11 December was still suppressing the notice under 0.1.2 the next
day. Every project already silenced would inherit that silence into the
release that fixes what the notice says -- which is precisely where the fix
is needed, because those are the projects sitting quiet.

## Decision

The marker records the version that wrote it. A marker whose version is not
the running one does not suppress anything; it is rewritten with the current
version, so the notice is still once per project per release.

A marker written before this change has no version line. It is treated as
another version's and cleared exactly once.

## Reasoning

Version rather than expiry. An expiry says the message comes back on a
timetable, which is the nagging REJ-0009 guards against. A version says it
comes back when there is something new to say, which is the only reason to
repeat anything. If a release changes nothing about the message, it still
repeats it once -- that is the cost, and one line per project per release is
small enough to pay for a fix that can actually reach its audience.

Clearing on upgrade also means a release can correct a message that was
wrong, which an unversioned marker made impossible by construction: the
better the original bug, the more projects were muted against its fix.

## Cost

One repeat per project per release, including releases that change nothing
the user would notice. Acceptable at this cadence; if the plugin ever ships
weekly it becomes noise and should be keyed to a message version rather than
a plugin version.

## Re-evaluation trigger

Releases becoming frequent enough that the repeat is felt. Then key the
marker to the text of the notice rather than to the plugin version.

## Conclusion & consequences

Pinned by `test_the_once_only_marker_is_cleared_by_an_upgrade`, which covers
the marker from another version, the marker from before versioning, and that
the notice stays once-only afterwards.

## Diversions & Pivots

## User's own words

> "Key the once-only marker by version, and clear it on upgrade."
