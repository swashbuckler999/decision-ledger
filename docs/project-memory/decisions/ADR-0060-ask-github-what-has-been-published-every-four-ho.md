---
id: ADR-0060
type: decision
title: Ask GitHub what has been published, every four hours
date: 2026-12-12
status: accepted
supersedes: [ADR-0055]
superseded_by: null
related: [ADR-0040, ADR-0057, REJ-0004]
tags: [upgrade, privacy, network, versioning]
---

# ADR-0060: Ask GitHub what has been published, every four hours

## Discussion

ADR-0040 built the upgrade notice out of local directories only, and said
why: the README's standing promise was **"No network access. Nothing leaves
the machine"**, and spending it on a version check would be a bad trade.
ADR-0055 then declared `"network": {"hosts": []}` in the manifest -- "I
looked, and the answer is none".

The limitation of the local check is structural. It can only report a version
the user has already fetched with `claude plugin marketplace update`. A user
who never runs that is never told anything, which ADR-0040 accepted as "the
direct cost of not phoning home". The owner asked for the other half: a check
against GitHub every four hours.

This reverses a recorded decision, so it needs a record rather than a commit.

## Decision

`scripts/update_check.py`. At session start, if the last attempt was more
than four hours ago, GET
`https://api.github.com/repos/swashbuckler999/decision-ledger/releases/latest`
and cache the answer. Otherwise use the cache. The briefing reports a newer
published release at most once a week, with the two commands, and never acts
on it.

The manifest declares `api.github.com`, and the README states what is sent.

Terms, each one a test:

- **Two-second timeout, failure silent.** A session start must never wait on
  a network, and an unreachable GitHub must produce no word to the user.
- **The attempt is stamped whether it succeeded or not**, so an offline
  machine pays two seconds every four hours rather than at every session.
- **Reports from the cache, not from the call.** The live request only
  refreshes what is reported.
- **Nothing identifying is sent.** A plain GET to a public endpoint: no
  project path, no repository name, no token, no telemetry, and a constant
  User-Agent. GitHub learns that somebody at an IP address asked what the
  latest release is.
- **`LEDGER_NO_UPDATE_CHECK=1` switches it off** and nothing is sent.
- **It reports and nothing else.** The plugin cannot upgrade itself and does
  not try (ADR-0040 stands on that point).

`check_version.py` is untouched and still makes no request. The two questions
stay in separate files: "is a newer version already on this disk" is
answerable locally, "has one been published" is not.

## Reasoning

**Why it is worth the promise.** The projects that most need a fix are the
ones sitting silent, and the only way a fix reaches them is if somebody finds
out it exists. ADR-0057 is precisely such a fix. A plugin whose failure mode
is going quiet cannot also be quiet about its own repairs.

**Why `api.github.com` rather than `releases.atom`.** The atom feed costs no
API budget at all, which is a real advantage, and it was the alternative the
audit named. The JSON endpoint was chosen because it needs no feed parsing
and keeps the declared host list to one entry. Six requests a day against an
unauthenticated limit of sixty an hour per IP is three orders of magnitude
inside it, and an `ETag` with `304 Not Modified` is sent regardless. If
anyone reports rate limiting -- a shared NAT, a CI fleet -- the atom feed on
`github.com` is the fallback, and it would need a second host declared.

**Why a staleness check rather than a timer.** Claude Code fires hooks on
events, not on a clock. Nothing can run while no session is open, so "every
four hours" can only mean "at the first session start more than four hours
since the last attempt". A machine left idle for a week checks nothing, which
costs nothing: there was no session to tell.

**Why an off switch.** A plugin that adds a network call to a product whose
promise was that it had none owes the user a way to decline. One environment
variable, checked before anything is sent.

## Cost

The README's promise changes from "no network access" to "one request, to one
public endpoint, carrying nothing about you, which you can switch off". That
is a smaller claim and a more complicated one, and a simple promise is worth
something. This is the first feature that spends it, and the record exists so
the next one has to argue against a decision rather than add to a habit.

The empty host list from ADR-0055 was also a check -- a host appearing in the
manifest without a reason failed the suite. That check now asserts exactly
one host and that the code reaches that host and no other, which keeps the
property but no longer catches a second host being added casually in the same
breath as a reason.

## Re-evaluation trigger

Any report of the check delaying a session start, or of GitHub rate-limiting
it. The first means the timeout is not being honoured and the feature should
be switched off by default until it is; the second means moving to the atom
feed. Also: if a future Claude Code exposes an update feed of its own, this
should be deleted rather than kept beside it.

## Conclusion & consequences

ADR-0055 is superseded on the host list only. Its reasoning -- that an empty
list is the truthful declaration for a plugin that reaches nothing, and that
the manifest and the behaviour are pinned against each other -- is why the
declaration is now exactly one host and is checked against the code.

Sequenced last on purpose. An update checker on a plugin that never activates
would announce new versions of something that still does nothing.

## Diversions & Pivots

## User's own words

> "we may have a force hook ran automatically every weekend ... if last
> checking days is past 7 days then it will automatically check."

The four-hour interval is the owner's later revision of that.
