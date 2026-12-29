# Changelog

Dated, append-only. Newest entries at the bottom; each links the record that
carries the reasoning.

- 2026-11-24 **ADR-0001** Package as a plugin rather than a bare skill - `docs/project-memory/decisions/ADR-0001-package-as-a-plugin-rather-than-a-bare-skill.md`
- 2026-11-24 **ADR-0002** Visible docs/project-memory for the ledger - `docs/project-memory/decisions/ADR-0002-visible-docs-directory-for-the-ledger.md`
- 2026-11-24 **ADR-0003** Hooks carry enforcement, instructions carry the protocol - `docs/project-memory/decisions/ADR-0003-hooks-carry-enforcement-not-instructions.md`
- 2026-11-24 **ADR-0004** Separate namespaces for decisions, rejections and change requests - `docs/project-memory/decisions/ADR-0004-separate-namespaces-for-adr-rej-and-cr.md`
- 2026-11-24 **ADR-0005** State file is hand-maintained and capped at 150 lines - `docs/project-memory/decisions/ADR-0005-state-file-hand-maintained-and-capped.md`
- 2026-11-24 **REJ-0001** Hidden directory for project memory - `docs/project-memory/rejections/REJ-0001-hidden-directory-for-project-memory.md`
- 2026-11-24 **REJ-0002** Global CLAUDE.md mandate as the enforcement mechanism - `docs/project-memory/rejections/REJ-0002-global-claude-md-mandate-as-enforcement.md`
- 2026-11-24 **REJ-0003** Single append-only DECISIONS.md - `docs/project-memory/rejections/REJ-0003-single-append-only-decisions-file.md`
- 2026-11-24 **REJ-0004** Blocking Stop hook by default - `docs/project-memory/rejections/REJ-0004-blocking-stop-hook-by-default.md`
- 2026-11-24 **CR-0001** Build for the Forex ML project first, publish later - `docs/project-memory/change-requests/CR-0001-build-for-forex-ml-publish-later.md`
- 2026-11-24 Hook test suite added, 40 checks, all passing - `tests/test_hooks.py`
- 2026-11-24 Fixed: Stop gate fired wrongly because git collapses untracked directories
- 2026-11-24 SessionStart matcher narrowed to startup|clear|compact|fork, saving ~1,490 tokens per resume - see ADR-0003 Diversions
- 2026-11-24 **REJ-0005** Run the ledger on a cheaper model, in a subagent - `docs/project-memory/rejections/REJ-0005-run-the-ledger-on-a-cheaper-model.md`
- 2026-11-24 Published to https://github.com/swashbuckler999/decision-ledger (public)
- 2026-11-24 **ADR-0006** Constraints get their own append-only file - `docs/project-memory/decisions/ADR-0006-constraints-get-their-own-append-only-file.md`
- 2026-11-24 **ADR-0007** Mechanical check for state-file loss - `docs/project-memory/decisions/ADR-0007-mechanical-check-for-state-file-loss.md`
- 2026-11-24 **ADR-0008** Never overwrite a file we did not write - `docs/project-memory/decisions/ADR-0008-never-overwrite-a-file-we-did-not-write.md`
- 2026-11-24 **CR-0002** Adapt to projects that already keep notes - `docs/project-memory/change-requests/CR-0002-adapt-to-projects-that-already-keep-notes.md`
- 2026-11-24 **ADR-0009** Adopt what exists, own only the briefing - `docs/project-memory/decisions/ADR-0009-adopt-what-exists-own-only-the-briefing.md`
- 2026-11-24 **REJ-0006** Migrate existing documents into ledger records - `docs/project-memory/rejections/REJ-0006-migrate-existing-docs-into-records.md`
- 2026-11-24 **ADR-0010** Respect the changelog's own order and format - `docs/project-memory/decisions/ADR-0010-respect-the-changelogs-own-order-and-format.md`
- 2026-11-24 **ADR-0011** Defaults come from the corpus, not intuition - `docs/project-memory/decisions/ADR-0011-defaults-come-from-the-corpus-not-intuition.md`
- 2026-11-24 **ADR-0012** The scan is mechanical, the mapping is approved - `docs/project-memory/decisions/ADR-0012-the-scan-is-mechanical-the-mapping-is-approved.md`
- 2026-11-24 **REJ-0007** Publishing the owner's project names - `docs/project-memory/rejections/REJ-0007-publishing-the-owners-project-names.md`
- 2026-11-24 **ADR-0013** Match adoptable roles strictly, loose roles loosely - `docs/project-memory/decisions/ADR-0013-match-adoptable-roles-strictly.md`
- 2026-11-24 **ADR-0014** Recognise unprefixed record filenames - `docs/project-memory/decisions/ADR-0014-recognise-unprefixed-record-filenames.md`
- 2026-11-24 **ADR-0015** Reconstruct a ledger from git history - `docs/project-memory/decisions/ADR-0015-reconstruct-a-ledger-from-git-history.md`
- 2026-11-24 **ADR-0016** Score mined commits and cap the worklist - `docs/project-memory/decisions/ADR-0016-score-mined-commits-and-cap-the-worklist.md`
- 2026-11-24 **ADR-0017** Warn when records exist with no briefing - `docs/project-memory/decisions/ADR-0017-warn-when-records-exist-with-no-briefing.md`
- 2026-11-24 **REJ-0008** Mine every commit that states a reason - `docs/project-memory/rejections/REJ-0008-mine-every-commit-that-states-a-reason.md`
- 2026-11-25 **ADR-0018** Recognise worktrees and submodules as git - `docs/project-memory/decisions/ADR-0018-recognise-worktrees-and-submodules-as-git.md`
- 2026-11-25 **ADR-0019** Write the index to its configured path - `docs/project-memory/decisions/ADR-0019-write-the-index-to-its-configured-path.md`
- 2026-11-25 **ADR-0020** Treat a config of the wrong shape as absent - `docs/project-memory/decisions/ADR-0020-treat-a-config-of-the-wrong-shape-as-absent.md`
- 2026-11-25 Edge-case pass: 8 defects fixed, 28 checks added (200 total) - see JOURNEY.md 2026-11-25
- 2026-11-25 **ADR-0021** Redact local machine references from the repo - `docs/project-memory/decisions/ADR-0021-redact-local-machine-references-from-the-repo.md`
- 2026-11-25 Redacted local machine references from all tracked files - see ADR-0021
- 2026-11-25 README rewritten as the repository landing page
- 2026-11-25 **ADR-0022** Do not advise a backfill that would find nothing - `docs/project-memory/decisions/ADR-0022-do-not-advise-a-backfill-that-would-find-nothing.md`
- 2026-11-25 **ADR-0023** Serialise ledger writes with a lock file - `docs/project-memory/decisions/ADR-0023-serialise-ledger-writes-with-a-lock-file.md`
- 2026-11-25 **ADR-0024** Harden reads and writes against hand-written input - `docs/project-memory/decisions/ADR-0024-harden-reads-and-writes-against-hand-written-inp.md`
- 2026-11-25 **ADR-0025** A deterministic install page written for agents - `docs/project-memory/decisions/ADR-0025-a-deterministic-install-page-written-for-agents.md`
- 2026-11-25 Fourth corpus pass: 82 projects, 0 errors, nothing written - see JOURNEY.md
- 2026-11-25 Edge-case round three: 7 defects fixed, 31 checks added (231 total)
- 2026-11-25 README rebuilt with an SVG banner, Mermaid diagram and an agent install path
- 2026-11-25 **ADR-0026** Install the plugin and drive it from the installed copy - `docs/project-memory/decisions/ADR-0026-install-the-plugin-and-drive-it-from-the-install.md`
- 2026-11-25 Install trial: registration verified by the harness, hooks driven from the installed copy - see ADR-0026
- 2026-11-25 Account-wide install made a first-class path in both install guides
- 2026-11-25 **ADR-0027** Replay whole sessions, not single hooks - `docs/project-memory/decisions/ADR-0027-replay-whole-sessions-not-single-hooks.md`
- 2026-11-25 **ADR-0028** The activity trail is not a recording - `docs/project-memory/decisions/ADR-0028-the-activity-trail-is-not-a-recording.md`
- 2026-11-25 Added tests/simulate_session.py: a twelve-turn session replay, 23 checks, no model needed - see ADR-0027
- 2026-11-25 Fixed: the activity trail silenced the unrecorded-change reminder in every new project - see ADR-0028
- 2026-11-25 **ADR-0029** Trial the whole flow on copies of real projects - `docs/project-memory/decisions/ADR-0029-trial-the-whole-flow-on-copies-of-real-projects.md`
- 2026-11-25 **ADR-0030** Test skill selection against the advertised text - `docs/project-memory/decisions/ADR-0030-test-skill-selection-against-the-advertised-text.md`
- 2026-11-25 Trialled the full write path on copies of 3 real projects; originals untouched - see ADR-0029
- 2026-11-25 Rewrote all five skill when_to_use fields after simulating selection - see ADR-0030
- 2026-11-25 **ADR-0031** Anchor every script path the instructions give - `docs/project-memory/decisions/ADR-0031-anchor-every-script-path-the-instructions-give.md`
- 2026-11-25 Live session trial: hooks fire, skills invoke, and every script path in every instruction was wrong - see ADR-0031
- 2026-11-25 **ADR-0032** Let the script own the changelog entry - `docs/project-memory/decisions/ADR-0032-let-the-script-own-the-changelog-entry.md`
- 2026-11-25 Re-test confirmed the path fix on all four routes; fixed a duplicate changelog write it found - see ADR-0032
- 2026-11-25 **ADR-0033** Tell this session's work from the tree's existing mess - `docs/project-memory/decisions/ADR-0033-tell-this-sessions-work-from-the-trees-existing-.md`
- 2026-11-25 **ADR-0034** A missing file is a gap to report, never a stop - `docs/project-memory/decisions/ADR-0034-a-missing-file-is-a-gap-to-report-never-a-stop.md`
- 2026-11-25 Third live session: cold-start and wrap-session both work; five defects fixed - see ADR-0033, ADR-0034
- 2026-11-25 **ADR-0035** A committed record is still a record - `docs/project-memory/decisions/ADR-0035-a-committed-record-is-still-a-record.md`
- 2026-11-25 Fourth live session: the commit step and the Stop baseline collided; a committed record now counts - see ADR-0035
- 2026-11-25 **ADR-0036** Fall back from python to python3 in the hook commands - `docs/project-memory/decisions/ADR-0036-fall-back-from-python-to-python3-in-the-hook-com.md`
- 2026-11-25 Hooks now fall back from python to python3, so macOS and Linux work unconfigured - see ADR-0036
- 2026-11-25 **ADR-0037** Validate skill frontmatter as strict YAML - `docs/project-memory/decisions/ADR-0037-validate-skill-frontmatter-as-strict-yaml.md`
- 2026-11-25 Directory submission blocked for unverified organisations; fixed a strict-YAML defect it found - see ADR-0037
- 2026-11-26 **ADR-0038** Report a record history kept in one file - `docs/project-memory/decisions/ADR-0038-report-a-record-history-kept-in-one-file.md`
- 2026-11-26 **ADR-0039** Read a decisions document as a source - `docs/project-memory/decisions/ADR-0039-read-a-decisions-document-as-a-source.md`
- 2026-11-26 **ADR-0040** Tell users a newer version exists, without phoning home - `docs/project-memory/decisions/ADR-0040-tell-users-a-newer-version-exists-without-phonin.md`
- 2026-11-26 A decisions document is now read into records instead of pointed at - see ADR-0039
- 2026-11-26 Version marker, upgrade check and a weekly notice, with no network call - see ADR-0040
- 2026-11-26 Fixed: non-ASCII was mangled when any script printed it on Windows
- 2026-11-26 **ADR-0041** Enable takes its own scope, and the install page must say so - `docs/project-memory/decisions/ADR-0041-enable-takes-its-own-scope-and-the-install-page-.md`
- 2026-11-26 **ADR-0042** The installing session cannot verify its own install - `docs/project-memory/decisions/ADR-0042-the-installing-session-cannot-verify-its-own-ins.md`
- 2026-11-26 **ADR-0043** Keep outside paths out of the activity trail - `docs/project-memory/decisions/ADR-0043-keep-outside-paths-out-of-the-activity-trail.md`
- 2026-11-26 The activity trail no longer writes paths of files outside the project - see ADR-0043
- 2026-11-26 **ADR-0044** A test must never write to the project it tests - `docs/project-memory/decisions/ADR-0044-a-test-must-never-write-to-the-project-it-tests.md`
- 2026-11-26 Fixed: the test suite was writing compaction checkpoints and a Stop-gate baseline into this repository; 318 checks, one of them a footprint guard - see ADR-0044
- 2026-11-26 **REJ-0009** Silence when a project has not opted in - `docs/project-memory/rejections/REJ-0009-silence-when-a-project-has-not-opted-in.md`
- 2026-11-26 **ADR-0045** Installing into a project is the opt-in, and silence is never the answer - `docs/project-memory/decisions/ADR-0045-installing-into-a-project-is-the-opt-in-and-sile.md`
- 2026-11-26 A project-scope install now creates the ledger itself, and a project that has not opted in is told once instead of looking broken - see ADR-0045, REJ-0009
- 2026-11-26 ADR-0042 corrected: the skills do appear mid-session in Claude Code 2.1.332; only the hook half of it holds. Always-on cost remeasured at ~927 tokens
- 2026-12-05 **ADR-0046** Two defaults tables drifted on the briefing path - `docs/project-memory/decisions/ADR-0046-two-defaults-tables-drifted-on-the-briefing-path.md`
- 2026-12-12 **ADR-0047** Change detection stops depending on git - `docs/project-memory/decisions/ADR-0047-change-detection-stops-depending-on-git.md`
- 2026-12-12 **ADR-0048** The Stop gate reports what each store received - `docs/project-memory/decisions/ADR-0048-the-stop-gate-reports-what-each-store-received.md`
- 2026-12-12 **ADR-0049** The activity trail is completed from the tree, not by matching Bash - `docs/project-memory/decisions/ADR-0049-the-activity-trail-is-completed-from-the-tree-no.md`
- 2026-12-12 **ADR-0050** A session-start copy of the briefing, so the orphan guard works without git - `docs/project-memory/decisions/ADR-0050-a-session-start-copy-of-the-briefing-so-the-orph.md`
- 2026-12-12 **REJ-0010** Parsing .gitignore in the tree walk - `docs/project-memory/rejections/REJ-0010-parsing-gitignore-in-the-tree-walk.md`
- 2026-12-12 Change detection no longer depends on git: without it the project is walked and fingerprinted, and SessionStart says so in one line - see ADR-0047
- 2026-12-12 The Stop gate now reports what each store received, so a session that records a decision and misses three rejections is no longer silent - see ADR-0048
- 2026-12-12 The activity trail is completed from the tree at Stop, so a file written by a heredoc or sed is recorded - see ADR-0049
- 2026-12-12 Fixed: the orphan guard on the briefing compared against git only, so in a project with no history it found nothing, silently; SessionStart now keeps a copy - see ADR-0050
- 2026-12-12 Fixed: two messages promised that git could recover a dropped briefing line in projects that have no git - see ADR-0050
- 2026-12-12 Tagged v0.1.2 and published the GitHub release
- 2026-12-12 **ADR-0051** The README shipped naming the previous version - `docs/project-memory/decisions/ADR-0051-the-readme-shipped-naming-the-previous-version.md`
- 2026-12-12 Fixed: README status block said v0.1.1 in the 0.1.2 release; the suite now asserts it matches the manifest - see ADR-0051
- 2026-12-12 AGENT-INSTALL troubleshooting: 'hooks never fire' now lists the pre-0.1.2 no-git cause as well
- 2026-12-12 Moved the v0.1.2 tag onto the corrected README; the two commits ship identical plugin code - see ADR-0051 Diversions
- 2026-12-12 **ADR-0052** AI attribution rewritten out of published history - `docs/project-memory/decisions/ADR-0052-ai-attribution-rewritten-out-of-published-history.md`
- 2026-12-12 Constraint added: no AI attribution in commits, PRs, tags or releases
- 2026-12-12 **ADR-0053** The docs kept prescribing what ADR-0036 automated - `docs/project-memory/decisions/ADR-0053-the-docs-kept-prescribing-what-adr-0036-automated.md`
- 2026-12-12 Fixed: four passages told readers to hand-edit hooks.json for python3, which the fallback has handled since ADR-0036 - see ADR-0053
- 2026-12-12 AGENT-INSTALL troubleshooting: the PowerShell 5.1 `||` parse error is now listed by its exact message
- 2026-12-12 Found: the footprint guard false-positives when the plugin is live in this repo; a candidate cause for the 1-in-7 flake - see ADR-0044 Diversions
- 2026-12-12 **ADR-0054** Warn the next account in a file the plugin does not need - `docs/project-memory/decisions/ADR-0054-warn-the-next-account-in-a-file-the-plugin-does-.md`
- 2026-12-12 Added: a continuity note in the project CLAUDE.md, so an account without the plugin is told the ledger exists and what stops (ADR-0054)
- 2026-12-12 Fixed: the README stated 401 checks against a real 422; the suite now asserts its own stated count (ADR-0054 Diversions)
- 2026-12-12 Tested: concurrent ledger writes break the footprint guard (proven, twice) but not the concurrency test, whose flake did not reproduce in 17 runs - candidate cause ruled out (ADR-0044 Diversions)
- 2026-12-12 Changed: the footprint guard now detects a live external writer and names it, instead of reporting a change and leaving the reader to guess - a write that stops still fails (ADR-0044 Diversions)
- 2026-12-12 **ADR-0055** Declare an empty network host list - `docs/project-memory/decisions/ADR-0055-declare-an-empty-network-host-list.md`
- 2026-12-12 Added: an empty network.hosts declaration in the manifest, clearing a new validate check, pinned by a test (ADR-0055)
- 2026-12-12 **ADR-0056** Pin the accepted validator warning instead of dropping strict; `tests/check_manifest_warnings.py` becomes the manifest gate - `docs/project-memory/decisions/ADR-0056-pin-the-accepted-validator-warning-instead-of-dr.md`
- 2026-12-12 The README's replay count had drifted to 23 against a real 24; the replay now pins its own stated count, as the unit suite does - sixth instance, see ADR-0051 Diversions
- 2026-12-12 **ADR-0057** Take the project over, do not decline to start - `docs/project-memory/decisions/ADR-0057-take-the-project-over-do-not-decline-to-start.md`
- 2026-12-12 **ADR-0058** Key the once-only marker by version, and clear it on upgrade - `docs/project-memory/decisions/ADR-0058-key-the-once-only-marker-by-version-and-clear-it.md`
- 2026-12-12 **ADR-0059** Tell a scaffold from a history by age and size - `docs/project-memory/decisions/ADR-0059-tell-a-scaffold-from-a-history-by-age-and-size.md`
- 2026-12-12 **ADR-0060** Ask GitHub what has been published, every four hours - `docs/project-memory/decisions/ADR-0060-ask-github-what-has-been-published-every-four-ho.md`
- 2026-12-12 **ADR-0061** Every file ends the adoption in exactly one of three states - `docs/project-memory/decisions/ADR-0061-every-file-ends-the-adoption-in-exactly-one-of-t.md`
- 2026-12-12 **ADR-0062** The Stop gate speaks where the ledger is missing - `docs/project-memory/decisions/ADR-0062-the-stop-gate-speaks-where-the-ledger-is-missing.md`
- 2026-12-12 **ADR-0063** A mid-session install cannot be noticed from inside a hook - `docs/project-memory/decisions/ADR-0063-a-mid-session-install-cannot-be-noticed-from-ins.md`
- 2026-12-12 **REJ-0011** Create the ledger beside established notes before the handover is approved - `docs/project-memory/rejections/REJ-0011-create-the-ledger-beside-established-notes-befor.md`
- 2026-12-12 ADR-0045 superseded by ADR-0057; ADR-0055 superseded by ADR-0060; ADR-0009 amended by ADR-0061; REJ-0009's scope settled
- 2026-12-12 v0.2.0 released - the plugin starts by itself, after an audit found it never had - `docs/RELEASES.md`
- 2026-12-12 **ADR-0064** The briefing cap is the project's, and never cuts in silence - `docs/project-memory/decisions/ADR-0064-the-briefing-cap-is-the-projects-and-never-cuts-.md`
- 2026-12-12 Fixed: the briefing was cut at 160 lines with no notice to anyone, while two constants disagreed about the limit (150 vs 160) - one cap now, reported at SessionStart and at Stop (ADR-0064)
- 2026-12-12 Added: `"state_max_lines"` in `.ledger.json` - the briefing limit is the project's, defaulting to 150 (ADR-0064)
- 2026-12-12 This repo set its own limit to 200: its briefing was 177 lines, 17 of them reaching no session for two days (ADR-0064)
- 2026-12-12 ADR-0005 amended by ADR-0064 - the cap stands, the number is no longer ours and the cut is no longer silent
- 2026-12-13 **ADR-0065** Reversing a rejection is two linked statements - `docs/project-memory/decisions/ADR-0065-reversing-a-rejection-is-two-linked-statements.md`
- 2026-12-13 **ADR-0066** The briefing is a compaction, so it has no line limit - `docs/project-memory/decisions/ADR-0066-the-briefing-is-a-compaction-so-it-has-no-line-l.md`
- 2026-12-13 **ADR-0067** An index by subject, and the links read backwards - `docs/project-memory/decisions/ADR-0067-an-index-by-subject-and-the-links-read-backwards.md`
- 2026-12-13 **ADR-0065** Reversing a rejection is two linked statements - `docs/project-memory/decisions/ADR-0065-reversing-a-rejection-is-two-linked-statements.md`
- 2026-12-13 Fixed: the briefing injected every rejection with no status filter, so after a reversal it told sessions not to propose what the project had just adopted (ADR-0065)
- 2026-12-13 Added: `reverses` / `reversed_by` / `status: reversed`, an "argued both ways" briefing section, and a Stop-gate check that both halves of a reversal exist (ADR-0065)
- 2026-12-13 **ADR-0066** The briefing is a compaction, so it has no line limit - `docs/project-memory/decisions/ADR-0066-the-briefing-is-a-compaction-so-it-has-no-line-l.md`
- 2026-12-13 Removed: the briefing line cap. A compaction does not grow with the calendar; `state_max_lines` is now opt-in and a 2000-line backstop replaces the default (ADR-0066)
- 2026-12-13 Removed: the user-facing truncation message. Nothing the user could act on; the rewrite is the agent's work at wrap-up (ADR-0066)
- 2026-12-13 **ADR-0067** An index by subject, and the links read backwards - `docs/project-memory/decisions/ADR-0067-an-index-by-subject-and-the-links-read-backwards.md`
- 2026-12-13 Added: INDEX.md gains "By subject" from tags that nothing had ever read, and "Cited by" from the relational fields reversed (ADR-0067)
- 2026-12-13 ADR-0064 superseded by ADR-0066 after one day; ADR-0005's cap amended away, its hand-maintained decision intact
- 2026-12-13 Fixed: the README's checks badge said 340 while the prose said 582. The guard written to stop exactly this drift (ADR-0054) matched only the prose forms, so the most-read statement of the number was the one nothing checked; it now matches the badge too
- 2026-12-13 README: the reversal path, the subject index and the back-references were shipped in 0.2.0 but described nowhere in it. Current status now covers the reversal defect alongside the other two
- 2026-12-15 **ADR-0068** What the external review got right, and the one it got wrong - `docs/project-memory/decisions/ADR-0068-what-the-external-review-got-right-and-the-one-i.md`
- 2026-12-15 Recorded: the external review triaged against the source - three defects confirmed and open, one P0 rejected as not matching the code, and id allocation named as the first suspect for the one-in-seven concurrency flake (ADR-0068)
- 2026-12-15 Briefing: corrected a stale claim that `.claude/settings.json` was untracked - it has been committed since `bb246f4`, so a clone of this public repo enables the plugin without asking
- 2026-12-15 Confirmed by reproduction: the default ledger path is not containment-checked, so a symlink at `docs/project-memory` sends every write outside the project. ADR-0068 had rejected this finding; its own re-evaluation trigger fired the same day (ADR-0068 Diversions)
- 2026-12-15 Verified and bounded: a record title with newlines injects YAML frontmatter keys. Inert today only because the scaffold emits every key after the title and the parser takes last-wins - an invariant nothing records or checks (ADR-0068 Diversions)

- 2026-12-15 **ADR-0069** Fail closed where the ledger leaves the project, and three more - `docs/project-memory/decisions/ADR-0069-fail-closed-where-the-ledger-leaves-the-project-.md`
- 2026-12-15 **ADR-0070** A briefing that only grows is not a compaction - `docs/project-memory/decisions/ADR-0070-a-briefing-that-only-grows-is-not-a-compaction.md`
- 2026-12-15 Both 2026-12-12 defect notes are fully discharged, verified item by item rather than by trusting the records: the eight changes of the install note (ADR-0057 to ADR-0063, ADR-0060) and the six of the adoption note (ADR-0061, and the adopt skill's own steps). The manifest declares exactly the one host the update check calls
- 2026-12-15 `docs/ROADMAP.md` — the v0.2.0 reviews analysed and phased, with field measurements from six projects on this machine (149 records, one user), the context cost in bytes per session, and the one finding neither review named: a tracked settings file enables a clone, the hook then injects repository text into the agent's context, and nothing marks it as data. Proposed only; no record commits the project to it
- 2026-12-15 **ADR-0071** Measure the context in tokens, with an estimator rather than a dependency - `docs/project-memory/decisions/ADR-0071-measure-the-context-in-tokens-with-an-estimator-.md`
- 2026-12-15 **ADR-0072** The ledger informs the agent, it does not authorise it - `docs/project-memory/decisions/ADR-0072-the-ledger-informs-the-agent-it-does-not-authori.md`
- 2026-12-15 **ADR-0073** Redact where the plugin reads, check where it cannot - `docs/project-memory/decisions/ADR-0073-redact-where-the-plugin-reads-check-where-it-can.md`
- 2026-12-15 **ADR-0074** Lock the id allocation, and stop mistaking contention for a read-only disk - `docs/project-memory/decisions/ADR-0074-lock-the-id-allocation-and-stop-mistaking-conten.md`
- 2026-12-15 `docs/ROADMAP.md` — an eight-row protocol for item 4, the Plan Mode and prompt-count validation, so the one item that needs a live session takes minutes rather than an hour. Row 3 is the one that matters: a gate that nags about unrecorded work in Plan Mode is nagging about work the mode made impossible
- 2026-12-15 **ADR-0075** Name the copy that is running, or the observation is about nothing - `docs/project-memory/decisions/ADR-0075-name-the-copy-that-is-running-or-the-observation.md`
- 2026-12-15 **ADR-0076** Move the version when behaviour moves, and release it - `docs/project-memory/decisions/ADR-0076-move-the-version-when-behaviour-moves-and-releas.md`
- 2026-12-15 **CR-0003** The activity trail records writes it cannot name - `docs/project-memory/change-requests/CR-0003-the-activity-trail-records-writes-it-cannot-name.md`
- 2026-12-15 **Released v0.3.0** - the token budget, the provenance line, secret redaction and the concurrency fix, and the version label now moves whenever behaviour does - `docs/RELEASES.md`
- 2026-12-29 **ADR-0077** The compaction brief points at the ledger instead of restating it - `docs/project-memory/decisions/ADR-0077-the-compaction-brief-points-at-the-ledger-inste.md`
- 2026-12-29 Fixed: the PreCompact brief asked for reasoning already in the ledger to be kept in full, with no time bound, so summaries restated the records and inherited the previous summary's lists - measured at 169,400 / 162,134 / 73,374 characters in one session against 56,955 characters of total tool output (ADR-0077)
- 2026-12-29 The brief now cites records by id, bounds every keep to reasoning since the last compaction, labels what is unrecorded, and states a ~15,000-character target whose overflow means record more rather than say less (ADR-0077)
- 2026-12-29 Added: `pre_compact.unrecorded_hint`, which reads how much changed outside the ledger and how much was recorded from the session baseline rather than asking the model to recall it (ADR-0077)
- 2026-12-29 Moved `changed_this_session` from `stop_gate` into `_ledger`, so the two hooks that ask that question read one implementation (ADR-0077, ADR-0046)
- 2026-12-29 Released 0.4.0; the field measurement the fix is judged by has not been run yet
- 2026-12-29 **ADR-0078** Never close a store you cannot redirect - `docs/project-memory/decisions/ADR-0078-never-close-a-store-you-cannot-redirect.md`
- 2026-12-29 **ADR-0079** The compaction brief computes the linkage manifest - `docs/project-memory/decisions/ADR-0079-the-compaction-brief-computes-the-linkage-manife.md`
- 2026-12-29 **ADR-0080** The ledger takes over documentation, or it does not own it - `docs/project-memory/decisions/ADR-0080-the-ledger-takes-over-documentation-or-it-does-n.md`
- 2026-12-29 **REJ-0012** Unattended takeover on plugin update - `docs/project-memory/rejections/REJ-0012-unattended-takeover-on-plugin-update.md`
- 2026-12-29 **REJ-0013** Mechanical full backfill of a drift window - `docs/project-memory/rejections/REJ-0013-mechanical-full-backfill-of-a-drift-window.md`
- 2026-12-29 **REJ-0014** A structure-version line on every session of a healthy project - `docs/project-memory/rejections/REJ-0014-a-structure-version-line-on-every-session-of-a-h.md`
- 2026-12-29 **REJ-0015** Narrow repair of the routing conflict without takeover - `docs/project-memory/rejections/REJ-0015-narrow-repair-of-the-routing-conflict-without-ta.md`
- 2026-12-29 **REJ-0016** Rewriting a dated entry to fit the record template - `docs/project-memory/rejections/REJ-0016-rewriting-a-dated-entry-to-fit-the-record-templa.md`

## 2026-12-29

- Adoption refuses to close a store the project's own instruction files still
  route records at, and offers the exact edit instead (ADR-0078).
- The briefing names a routing conflict with its file and line, above the
  project state, and the Stop gate says what it found rather than reporting
  generically that nothing was recorded (ADR-0078).
- The briefing reports a quiet ledger as the newest record's age against the
  commits since it, past seven days and ten commits (ADR-0078).
- The compaction hook computes the records in force for the files the session
  touched, instead of asking the model to recall them (ADR-0079).
- The compaction brief is restructured around the four things a repository
  cannot give back: linkage, live task state, unrecorded reasoning, negative
  results (ADR-0079).
- New `ledger-takeover` skill: survey, plan, ask, one revertible commit, for a
  project whose ledger exists but is no longer where records land (ADR-0080).
- `.ledger.json` records a `structure` version; a ledger that matches the
  installed plugin is told nothing, one that is behind is told once and never
  migrated unattended (ADR-0080, REJ-0012, REJ-0014).
- The `decision-ledger` skill's "never rewrite a ledger file you did not
  create" rule is scoped to ordinary work, with the takeover carved out
  explicitly, and `ledger-adopt` no longer says the operation does not exist
  (ADR-0080).
- 2026-12-29 **ADR-0081** Records declare the paths they govern - `docs/project-memory/decisions/ADR-0081-records-declare-the-paths-they-govern.md`
- Records declare `paths:` — the globs a decision governs — in frontmatter, in
  all three templates, and the compaction manifest matches on it exactly
  instead of guessing from a record's text (ADR-0081).
- The manifest still finds records that carry no `paths:` yet, marks them `?`
  and says what the mark means, so it is useful before any project has
  filled the field in (ADR-0081).
- The Stop gate asks a record written this session for its `paths:`, and
  reports once per session any record whose declared scope matches nothing in
  the repository (ADR-0081).
- Backfilling `paths:` across an existing ledger is takeover's job only:
  proposed, approved, one commit, with a diff check that each record file
  gained exactly one frontmatter line (ADR-0081).
- 2026-12-29 **ADR-0082** A mistyped glob must not be able to produce silence - `docs/project-memory/decisions/ADR-0082-a-mistyped-glob-must-not-be-able-to-produce-sile.md`
- 2026-12-29 **REJ-0017** Falling back to text matching for a record its own paths exclude - `docs/project-memory/rejections/REJ-0017-falling-back-to-text-matching-for-a-record-its-o.md`
- Where a record's declared `paths:` exclude a file in flight but its own text
  names one, the manifest says so instead of dropping it: a hand-typed glob
  must not be able to produce a confident empty list (ADR-0082, REJ-0017).
- The manifest's cap states its ordering — declared scopes, then most
  specific, then newest — and prints `showing 12 of 20` rather than
  truncating silently (ADR-0082).
- 2026-12-29 **ADR-0083** The first measured compactions under the new brief - `docs/project-memory/decisions/ADR-0083-the-first-measured-compactions-under-the-new-bri.md`
- Measured the fix instead of only asserting it: the two consecutive
  compactions of the session that built it produced summaries of 30,991 then
  28,699 characters, so the second was not larger than the first. One pair,
  one project, 7.4% — recorded with its weaknesses (ADR-0083).
- The update notice now says what an existing ledger keeps (everything) and
  what it lacks (only the new `paths:` values), instead of leaving "structure
  version 1 against 2" to be interpreted. The manifest's `?` legend names the
  skill that fills the field in.
- 2026-12-29 **ADR-0084** A release is the tag, the release object and main agreeing - `docs/project-memory/decisions/ADR-0084-a-release-is-the-tag-the-release-object-and-main.md`
- A release now means the tag, the GitHub release object and `main` agreeing,
  in that sequence and finished in one sitting — a bare tag announces nothing,
  because the update check reads `releases/latest`, not the latest tag
  (ADR-0084).
- 2026-12-30 **ADR-0085** Establish what exists from the filesystem, never from a note - `docs/project-memory/decisions/ADR-0085-establish-what-exists-from-the-filesystem-never-.md`
- 2026-12-30 **REJ-0018** Renaming a hand-written index so the generator can run - `docs/project-memory/rejections/REJ-0018-renaming-a-hand-written-index-so-the-generator-c.md`

## 2026-12-30

- `validate_paths.py`: stats every path `.ledger.json` claims and reports it
  present or absent, and prints `notes` labelled as a comment nothing reads.
  The survey's first step, before any write (ADR-0085).
- The takeover establishes what exists from the filesystem and history, never
  from `notes`, and its additions-only check now covers the whole staged
  commit rather than the record directories (ADR-0085).
- `scan_project.py` rejects an unrecognised option with usage instead of
  reading it as a path; the takeover's own first command is corrected; and a
  test now runs every command printed in every SKILL.md (ADR-0085).
- `build_index.py --adopt` takes over a hand-written index, keeping prose
  above the first table. Renaming it was rejected (REJ-0018).
- `rel_path` returns nothing rather than the conventional name when a key
  resolves to nothing; callers ask for `rel_path_or_default` or
  `rel_path_present` (ADR-0085).
