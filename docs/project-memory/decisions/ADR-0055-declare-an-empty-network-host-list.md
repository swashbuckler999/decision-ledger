---
id: ADR-0055
type: decision
title: Declare an empty network host list
date: 2026-12-12
status: superseded
supersedes: []
superseded_by: ADR-0060
related: []
tags: []
---

# ADR-0055: Declare an empty network host list

## Discussion

`claude plugin validate . --strict` started failing today, having passed
earlier the same day. Two warnings were involved, and they were not the same
kind of thing:

1. `Hosts not declared: list what these parts reach under "network.hosts" in
   plugin.json`, alongside `Hosts not read for: hooks (5), skills (5)`. The
   `network` field requires CLI 2.1.328 or later and this machine had moved to
   2.1.332, so the check is new rather than newly broken.
2. `root: CLAUDE.md at the plugin root is not loaded as project context. To
   ship context with your plugin, use a skill (skills/<name>/SKILL.md)
   instead.` This one is ours: ADR-0054 put a `CLAUDE.md` at this repository's
   root, and this repository is also a plugin root.

Only the first is settled here. The second is left open deliberately, below.

The docs give the shape -- `"network": { "hosts": ["api.example.com"] }`, in
`sandbox.network.allowedDomains` syntax, and state that the field "doesn't
allow or block any host", so it is a declaration and not a control. What they
do **not** say anywhere is how a plugin that reaches nothing declares that.
Candidates: omit the key, an empty list, or some sentinel.

## Decision

Declare `"network": { "hosts": [] }` in `.claude-plugin/plugin.json`, and pin
it with a check.

## Reasoning

Determined by trying it, because the documentation does not answer it: the
empty list removed the `Hosts not declared` warning. Omitting the key is what
produced the warning in the first place, so the two candidates are separated by
observation rather than by preference.

It is also the truthful declaration. The plugin reaches nothing -- there is
already a check named *reports and never phones home* asserting that the
version check reads local disk only. An empty list says "I looked, and the
answer is none", where an absent key says nothing at all and reads the same as
a plugin whose author never considered it. For a project whose worst failure
mode is a protection that silently does nothing, the difference between "none"
and "unstated" is the whole point.

Pinned by `test_the_manifest_declares_no_network_hosts`, paired with the
phones-home check: one asserts the behaviour, the other the claim, and a host
appearing in the manifest without a reason now fails.

`Hosts not read for: hooks (5), skills (5)` remains in the output and is
informational -- it reports that the components were not analysed, not that
anything is wrong, and it does not fail `--strict`.

## Cost

A field that allows and blocks nothing is documentation, so it can drift from
the truth without anything breaking at runtime. The paired check is what keeps
it honest, and that pairing is now a thing to maintain.

## Re-evaluation trigger

The plugin acquires a genuine network call -- then the list stops being empty
and both this record and the phones-home check are wrong together. Or the
directory starts treating an empty list differently from a declared host set.

## Conclusion & consequences

The manifest declares what the plugin reaches, and "nothing" is stated rather
than left blank.

**Still open, and not decided here.** The root `CLAUDE.md` from ADR-0054 trips
a directory warning, because this repository is a project and a plugin sharing
one root. The note has to be at the project root to do its job, and the
directory would rather that file did not exist there. Both positions are
reasonable and they cannot both be satisfied while the roots coincide. Listed
in the briefing's open questions, awaiting a call; nothing has been removed or
weakened in the meantime.

## Diversions & Pivots

**A verification of mine was invalid and the conclusion it supported was
half wrong.** On seeing the strict failure I stashed the working-tree changes,
re-ran validate, saw it still fail, and reported that the failure was not
mine. The stash only covered uncommitted work -- `CLAUDE.md` had been
committed an hour earlier, so stashing could not have removed it, and the test
could not have detected my own contribution. The new-CLI half of that claim was
right; the "not mine" half was not. Settled afterwards by moving `CLAUDE.md`
aside and watching `--strict` pass, which is the check the first attempt should
have been.

## User's own words

> "Yes, fix the manifest"

---

## Superseded by ADR-0060 (2026-12-12)

On the host list only. The plugin now makes one network request -- a published-
release check against `api.github.com` -- so an empty list is no longer the
truthful declaration. Everything else here survives and is the reason the new
declaration is exactly one host: the manifest states what the plugin reaches,
the claim and the behaviour are pinned against each other, and a host appearing
in either without the other fails the suite. The still-open question about the
root `CLAUDE.md` is unaffected and remains open.
