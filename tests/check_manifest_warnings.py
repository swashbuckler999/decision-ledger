#!/usr/bin/env python3
"""The manifest gate: no errors, and no warning that is not already accepted.

ADR-0001 made `claude plugin validate --strict .` a gate before any commit
touching the manifests. ADR-0054 then put a `CLAUDE.md` at the repository root,
and this root is also the plugin root, so the validator warns that a root
`CLAUDE.md` is not loaded as plugin context. The warning is correct about
plugin consumers and irrelevant to this repository's own contributors, and it
cannot be removed while the project root and the plugin root are the same
directory. Bare `--strict` therefore fails for a reason that is not a defect.

Dropping `--strict` would have left nothing watching for a *new* warning, which
is the silent failure this project treats as its worst outcome. So instead of
loosening the gate this pins it: the set of warnings must equal the set below,
exactly. A new warning fails. An accepted warning that disappears also fails,
because then this file is stale and should stop claiming the exception.

Two things this asserts that `--strict` alone did not:

- `--profile directory` exits 0, which is the check that the plugin directory
  would not refuse a submission. That is the question `--strict` never asked.
- No `errors` anywhere, in the marketplace manifest or any plugin in it.

Not part of `tests/test_hooks.py` on purpose: that suite is dependency-free and
runs anywhere, and this needs the `claude` CLI. See ADR-0056.

Usage:  python tests/check_manifest_warnings.py
Exit:   0 all clear; 1 something to look at; 2 could not check at all.
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Every warning this repository accepts, and why. Keyed by the file the
# validator attributes it to, by base name -- never the absolute path, which
# differs per machine and must not reach a committed file.
ACCEPTED = {
    ("CLAUDE.md", "root"):
        "CLAUDE.md at the plugin root is not loaded as project context. "
        "To ship context with your plugin, use a skill "
        "(skills/<name>/SKILL.md) instead.",
}

ACCEPTED_BECAUSE = (
    "ADR-0054 puts the continuity note at the project root, which is the only\n"
    "  file an account with nothing installed reads. This root is also the\n"
    "  plugin root, so the two cannot both be satisfied. See ADR-0056."
)


def _speak_utf8():
    """Make our own output survive the message we are about to print.

    A validator message can contain characters the Windows console codec
    cannot encode -- an arrow was enough -- and printing one raised
    UnicodeEncodeError from inside the failure report. The gate died at the
    exact moment it had something to say, which is worse than not checking.
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError, OSError):
            pass


def run(*args):
    """Run the CLI, or exit 2 saying plainly that nothing was checked."""
    # The resolved path, not the bare name: on Windows `claude` is a shim and
    # exec by name raises FileNotFoundError without a shell.
    exe = shutil.which("claude")
    if not exe:
        print("CANNOT CHECK: the `claude` CLI is not on PATH.")
        print("  This gate needs it. Nothing was verified -- do not read this")
        print("  as a pass. Install Claude Code, or run this where it is.")
        sys.exit(2)
    try:
        # Decode as UTF-8 explicitly. The CLI prints box-drawing characters
        # and text=True would use the Windows locale codec, which raises
        # UnicodeDecodeError on them and loses the output.
        return subprocess.run([exe, "plugin", "validate", str(ROOT), *args],
                              capture_output=True, text=True, timeout=180,
                              encoding="utf-8", errors="replace")
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"CANNOT CHECK: running the validator failed: {exc!r}")
        sys.exit(2)


def collect(report):
    """Every error and warning in the report, with the file each came from."""
    units = [report.get("manifest") or {}] + list(report.get("contents") or [])
    errors, warnings = [], []
    for unit in units:
        name = Path(unit.get("file") or "?").name
        for e in unit.get("errors") or []:
            errors.append((name, e.get("path") or "", e.get("message") or ""))
        for w in unit.get("warnings") or []:
            warnings.append((name, w.get("path") or "", w.get("message") or ""))
    return errors, warnings


def main():
    _speak_utf8()
    proc = run("--json")
    try:
        report = json.loads(proc.stdout)
    except ValueError:
        print("CANNOT CHECK: the validator did not return JSON.")
        print((proc.stdout or proc.stderr or "")[:400])
        sys.exit(2)

    errors, warnings = collect(report)
    failures = []

    print("Manifest gate")

    for name, path, msg in errors:
        failures.append(f"error in {name} at {path}: {msg}")
    print(f"  [{'ok  ' if not errors else 'FAIL'}] no errors"
          + (f"  -- {len(errors)}" if errors else ""))

    seen = set()
    for name, path, msg in warnings:
        key = (name, path)
        seen.add(key)
        if ACCEPTED.get(key) != msg:
            if key in ACCEPTED:
                failures.append(
                    f"the accepted warning for {name} at {path} has changed "
                    f"wording; re-read it and update the pin:\n    {msg}")
            else:
                failures.append(f"NEW warning in {name} at {path}: {msg}")
    print(f"  [{'ok  ' if not failures or errors else 'FAIL'}] "
          f"every warning is one this repository has accepted "
          f"({len(warnings)} warning(s))")

    for key in sorted(set(ACCEPTED) - seen):
        failures.append(
            f"the accepted warning for {key[0]} at {key[1]} is gone. Good news, "
            "probably -- but this file now claims an exception that does not "
            "exist, so remove it from ACCEPTED.")

    # The question --strict never asked: would the directory refuse this?
    code = run("--profile", "directory").returncode
    print(f"  [{'ok  ' if code == 0 else 'FAIL'}] the plugin directory would "
          f"not refuse a submission on these checks (exit {code})")
    if code != 0:
        failures.append(
            f"`--profile directory` exited {code}: the directory would refuse "
            "a submission, which no accepted warning covers.")

    if failures:
        print(f"\n{len(failures)} problem(s):")
        for f in failures:
            print(f"  - {f}")
        return 1

    print(f"\nAll clear. {len(warnings)} accepted warning(s), 0 errors.")
    print(f"  Accepted because: {ACCEPTED_BECAUSE}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
