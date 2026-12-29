"""Stat every path `.ledger.json` claims, and say which are really there.

The cheapest drift there is to detect, and the one nothing checked. A
takeover run read `.ledger.json`'s `notes` -- free text, written by whoever
adopted the ledger, validated by nothing and **read by no runtime code** --
which asserted that a file did not exist. It did: committed five weeks
earlier, declaring itself append-only. The run wrote a fresh version over it,
and the additions-only verification passed at the same moment, because that
check was filtered to the record directories and the overwritten file sat at
the configured `constraints` path, outside the filter.

So this exists to answer, from the filesystem and nothing else, the question
the notes were being asked: what does this project actually have? Run it as
the first step of any survey, before a single write. See ADR-0085.

It reads. It never writes, never creates a missing directory, and never
repairs anything -- a path that should not be there is a decision for the
person, and a tool that silently created what it expected would hide exactly
the contradiction it is here to surface.
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _ledger as L  # noqa: E402

# A key whose default names a directory; everything else names a file.
DIR_KEYS = ("decisions", "rejections", "change_requests", "activity")


def rows(payload=None):
    """One row per configured key: (key, relative path, state, configured?).

    `state` is what the filesystem says, in the words a reader needs: present,
    absent, or the wrong kind of thing entirely -- a file where a directory of
    records belongs is drift that would otherwise surface as a confusing
    failure much later.
    """
    root = L.project_dir(payload)
    configured = L._mapping(payload, "paths")
    out = []
    for key in L.DEFAULTS:
        try:
            path = L.path_for(key, payload)
        except Exception as exc:                     # LedgerPathError and kin
            out.append((key, L.DEFAULTS[key], f"unresolvable: {exc}", False))
            continue
        try:
            rel = path.relative_to(root).as_posix()
        except Exception:
            rel = str(path)
        wants_dir = key in DIR_KEYS
        if not path.exists():
            state = "absent"
        elif path.is_dir() and not wants_dir:
            state = "present, but it is a directory and a file was expected"
        elif path.is_file() and wants_dir:
            state = "present, but it is a file and a directory was expected"
        else:
            state = "present"
        out.append((key, rel, state, key in configured))
    return out


def notes_of(payload=None):
    """Whatever `notes` says, returned only so a caller can show it as suspect."""
    try:
        cfg = L.config(payload) or {}
    except Exception:
        return None
    value = cfg.get("notes")
    return value if isinstance(value, str) and value.strip() else None


def main():
    L.use_utf8_stdout()
    L.take_project_flag(sys.argv)
    as_json = "--json" in sys.argv

    if not L.ledger_exists():
        print("no ledger found in this project", file=sys.stderr)
        return 1

    data = rows()
    if as_json:
        print(json.dumps(
            [{"key": k, "path": p, "state": s, "configured": c}
             for k, p, s, c in data], indent=2))
    else:
        width = max(len(k) for k, _p, _s, _c in data)
        print(f"Configured paths in {L.project_dir()}\n")
        for key, rel, state, conf in data:
            mark = "  " if state == "present" else "! "
            src = "configured" if conf else "default"
            print(f"{mark}{key.ljust(width)}  {rel}  [{src}] -- {state}")

        missing = [k for k, _p, s, _c in data if s != "present"]
        print()
        if missing:
            print(f"{len(missing)} configured path(s) are not what the config "
                  f"says: {', '.join(missing)}.")
            print("Decide what each one should be before writing anything. A "
                  "path that is absent may be\na store this project never had, "
                  "or one that moved.")
        else:
            print("Every configured path is present and of the expected kind.")

        note = notes_of()
        if note:
            print("\n`notes` says, and nothing in this plugin reads or checks it:")
            for line in note.splitlines():
                print(f"  | {line}")
            print("\nTreat that as a human comment that may be stale. What is "
                  "listed above came from\nthe filesystem; the note did not.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
