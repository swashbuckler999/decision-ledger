"""Shared helpers for the decision-ledger hooks and scripts.

Design rule for everything in this package: a hook must never break the user's
session. Any unexpected failure is swallowed and the hook exits 0. The ledger is
a safety net, and a safety net that can crash the trapeze act is worse than none.

Second design rule: a project may already keep these files, by hand, for years.
Paths are resolved through an optional `.ledger.json` so the ledger can be
mapped onto what already exists instead of imposing its own layout. Nothing is
ever moved, reformatted or overwritten -- see ADR-0008 and ADR-0009.
"""

import contextlib
import fnmatch
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

CONFIG_NAME = ".ledger.json"

# There is no default briefing length any more. The briefing is a compaction
# of what is currently true, rewritten rather than appended to, so its natural
# size follows the project's complexity and not the calendar: a ten-year
# project with three things in flight has a short one. A line count was a
# crude stand-in for "is this still a briefing", which it cannot measure, and
# it truncated in silence. See ADR-0066, which supersedes the cap half of
# ADR-0064 and ADR-0005.
#
# What remains is a backstop: a briefing this long is not a long briefing, it
# is a file that has gone wrong, and injecting it would cost every session of
# the project real money. A project that wants a hard limit sets
# `state_max_lines` itself.
RUNAWAY_STATE_LINES = 2000

# The status a rejection carries once the project has gone and done the thing
# it rejected. Not an edit to the rejection -- its reasoning stays exactly as
# it was argued -- but a flag that stops the briefing asserting it still
# stands. See ADR-0065.
REVERSED = "reversed"

# Every path the ledger knows about, relative to the project root. A project
# overrides any subset of these in .ledger.json; the rest keep these defaults.
DEFAULTS = {
    "briefing": "docs/project-memory/00-PROJECT-STATE.md",
    "changelog": "docs/project-memory/CHANGELOG.md",
    "journey": "docs/project-memory/JOURNEY.md",
    "constraints": "docs/project-memory/CONSTRAINTS.md",
    "index": "docs/project-memory/INDEX.md",
    "decisions": "docs/project-memory/decisions",
    "rejections": "docs/project-memory/rejections",
    "change_requests": "docs/project-memory/change-requests",
    "activity": "docs/project-memory/activity",
}

# Which configured path each record kind lives in.
KIND_KEY = {"adr": "decisions", "rej": "rejections", "cr": "change_requests"}
PREFIX = {"adr": "ADR", "rej": "REJ", "cr": "CR"}

# Back-compat names used across the scripts.
LEDGER_DIRNAME = Path("docs") / "project-memory"
STATE_FILE = "00-PROJECT-STATE.md"
CHANGELOG_FILE = "CHANGELOG.md"
JOURNEY_FILE = "JOURNEY.md"
CONSTRAINTS_FILE = "CONSTRAINTS.md"
SUBDIRS = {"adr": "decisions", "rej": "rejections", "cr": "change-requests"}


def use_utf8_stdout():
    """Print UTF-8 regardless of the console's code page.

    On Windows, stdout defaults to the ANSI code page, so printing a commit
    subject containing "Café" or an em dash produced replacement
    characters -- in the very worklist the backfill skill reads to quote an
    author's own words. The data was always read correctly; only the printing
    was lossy, which is the kind of bug that survives because the pipeline
    looks fine either side of it.

    Hooks are unaffected: they emit JSON, and json.dumps escapes non-ASCII.
    """
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass  # not a real stream, or an older Python: printing still works


def read_hook_input():
    """Parse the hook JSON delivered on stdin. Returns {} if anything is off."""
    try:
        raw = sys.stdin.read()
        return json.loads(raw) if raw.strip() else {}
    except Exception:
        return {}


def project_dir(payload=None):
    """Locate the project root: explicit override, then hook cwd, then env."""
    override = os.environ.get("LEDGER_PROJECT_DIR")
    if override:
        return Path(override)
    if payload and payload.get("cwd"):
        return Path(payload["cwd"])
    return Path(os.environ.get("CLAUDE_PROJECT_DIR", os.getcwd()))


def take_project_flag(argv):
    """Pop `--project <path>` (or `--project=<path>`) and pin the project to it.

    Without this every writing script resolved the project from the process
    working directory, and a live session showed why that is not safe: in an
    agent's shell `LEDGER_PROJECT_DIR`, `CLAUDE_PROJECT_DIR` and
    `CLAUDE_PLUGIN_ROOT` are all empty, so the fallback is cwd -- and the
    harness reset that session's cwd mid-session to an unrelated folder. The
    records would have been scaffolded there, silently and correctly as far as
    the script could tell.

    A flag rather than an environment variable because the instruction has to
    work in whatever shell the agent happens to use. `VAR=x command` is POSIX
    and does nothing in PowerShell, and the agent does not choose its shell.

    Returns argv with the flag removed.
    """
    out, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a == "--project" and i + 1 < len(argv):
            os.environ["LEDGER_PROJECT_DIR"] = argv[i + 1]
            i += 2
            continue
        if a.startswith("--project="):
            os.environ["LEDGER_PROJECT_DIR"] = a.split("=", 1)[1]
            i += 1
            continue
        out.append(a)
        i += 1
    return out


def plugin_root():
    """The installed plugin's own directory -- where `scripts/` and `skills/`
    sit side by side. Derived from this file's location, so it is right in the
    source checkout and in any install, and needs no environment variable."""
    return Path(__file__).resolve().parent.parent


def plugin_version():
    """The running plugin's own version, or "unknown".

    Used to key the markers that suppress a message once. A marker keyed by
    the project path alone outlives the version that wrote it, so every
    project already silenced inherits the silence into the release that
    fixes it -- which is where the fix is needed most.
    """
    try:
        data = json.loads((plugin_root() / ".claude-plugin" /
                           "plugin.json").read_text(encoding="utf-8"))
        return str(data.get("version") or "").strip() or "unknown"
    except Exception:
        return "unknown"


def config(payload=None):
    """The project's .ledger.json, or {} when it has none.

    A malformed config is treated as absent rather than fatal: a typo in a
    config file must not stop a session.
    """
    path = project_dir(payload) / CONFIG_NAME
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def state_max_lines(payload=None):
    """A hard briefing limit this project asked for, or None for no limit.

    Unset -- the normal case -- means the whole briefing is injected. Nothing
    is cut, so nothing can be cut in silence.

    It stays configurable for the project that genuinely wants a ceiling, on
    a shared repository or a tight context budget. An unusable value reads as
    absent, like the rest of the config; `True` is an int in Python and would
    mean a one-line briefing, so it is excluded by name.
    """
    value = config(payload).get("state_max_lines")
    if isinstance(value, bool):
        return None
    if isinstance(value, str) and value.strip().isdigit():
        value = int(value)
    if isinstance(value, int) and value > 0:
        return value
    return None


# Secret-shaped text, and what to call it when it is found.
#
# The list is deliberately short. A redactor that mangles ordinary prose gets
# switched off, and a ledger is mostly prose: every pattern here either names
# its own issuer or requires a credential-ish word next to a long opaque
# value. A long hex string on its own is a commit sha far more often than it
# is a secret, so it is not here.
SECRET_PATTERNS = (
    ("private key block", re.compile(
        r"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----")),
    ("aws access key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("github token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("slack token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    ("anthropic key", re.compile(r"\bsk-ant-[A-Za-z0-9_-]{20,}\b")),
    ("openai key", re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}\b")),
    ("google api key", re.compile(r"\bAIza[A-Za-z0-9_-]{35}\b")),
    ("json web token", re.compile(
        r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")),
    ("password in a url", re.compile(
        r"\b[a-z][a-z0-9+.-]*://[^\s:@/]+:[^\s:@/]{3,}@")),
    ("assigned credential", re.compile(
        r"(?i)\b(?:api[_-]?key|secret[_-]?(?:key|token)?|access[_-]?token|"
        r"auth[_-]?token|password|passwd|credential)s?\b\s*[:=]\s*"
        r"[\"\']?[A-Za-z0-9_\-/+.=]{16,}")),
)


def redact(text):
    """`text` with anything secret-shaped masked, and a list of what was found.

    Returns `(text, kinds)`. `kinds` is the sorted names of the patterns that
    matched, so a caller can say what it hid rather than only that it hid
    something.

    This runs where the plugin itself produces text out of files or history
    the user did not hand over one by one -- mined commit bodies, scanned
    document excerpts. It cannot run on a record's body: `new_record.py`
    scaffolds a title and the agent writes the body itself, so the plugin
    never sees that text. `secrets_in_ledger` is the backstop for what this
    cannot reach. ADR-0073.
    """
    if not text:
        return text, []
    found = []
    for name, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            found.append(name)
            text = pattern.sub(f"[redacted: {name}]", text)
    return text, sorted(set(found))


def secret_kinds(text):
    """What secret-shaped things `text` holds, without changing it."""
    if not text:
        return []
    return sorted({name for name, pattern in SECRET_PATTERNS
                   if pattern.search(text)})


def excluded_globs(payload=None):
    """Paths this project says never to read or record, from .ledger.json.

    The redactor is a net with holes -- a project knows its own secret files
    by name, and naming them is more reliable than matching their contents.
    Unusable values read as absent, like the rest of the config.
    """
    value = config(payload).get("never_read")
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    return [v for v in value if isinstance(v, str) and v.strip()]


def is_excluded(rel_path, payload=None):
    """Whether `rel_path` matches one of this project's never_read globs."""
    if not rel_path:
        return False
    posix = str(rel_path).replace("\\", "/")
    name = posix.rsplit("/", 1)[-1]
    for pattern in excluded_globs(payload):
        pat = pattern.replace("\\", "/")
        if fnmatch.fnmatch(posix, pat) or fnmatch.fnmatch(name, pat):
            return True
        # A bare directory name excludes everything under it.
        if pat.rstrip("/") and posix.startswith(pat.rstrip("/") + "/"):
            return True
    return False


def estimate_tokens(text):
    """Roughly how many tokens `text` costs an agent. An estimate, never exact.

    The project ships no dependencies and runs inside hooks with a timeout, so
    a real tokenizer is out (ADR-0071 records that trade and what would
    reverse it). What follows is arithmetic on the shapes that actually drive
    a BPE tokenizer's output:

    - Words and punctuation marks each cost about one token. `re` splits those
      apart, which is why a path like `docs/project-memory/ADR-0069.md` is
      counted as the dozen-odd pieces it really is rather than as one word.
    - A long word is split further than that, and four characters a token is
      the long-standing rule of thumb for English prose, so the larger of the
      two readings is taken.

    Being wrong by a fifth in the right unit beats being exactly right in the
    wrong one: a line count says nothing at all about what a session is
    charged, and that was the point the external review made.
    """
    if not text:
        return 0
    pieces = len(re.findall(r"\w+|[^\w\s]", text))
    by_characters = -(-len(text) // 4)  # ceiling division
    return max(by_characters, round(pieces * 1.1))


def context_max_tokens(payload=None):
    """A ceiling on injected context this project asked for, or None.

    Unset is the normal case and means no ceiling, for ADR-0066's reason: a
    big project's briefing is legitimately big, and a limit nobody asked for
    cuts it. Read exactly like `state_max_lines`, including the bool
    exclusion, so there is one way to express a number in this config.
    """
    value = config(payload).get("context_max_tokens")
    if isinstance(value, bool):
        return None
    if isinstance(value, str) and value.strip().isdigit():
        value = int(value)
    if isinstance(value, int) and value > 0:
        return value
    return None


def write_context_cost(cwd, tokens, payload=None):
    """Record what the last injection actually cost, for the Stop gate to read.

    Written by SessionStart because only SessionStart knows what it assembled.
    Recomputing it elsewhere would measure a reconstruction instead, and the
    number worth having is the one that was really sent.
    """
    target = state_dir(cwd, payload)
    if target is None:
        return
    try:
        (target / "ledger-context-cost").write_text(
            json.dumps({"tokens": int(tokens), "at": now_iso()}),
            encoding="utf-8")
    except OSError:
        pass


def read_context_cost(cwd, payload=None):
    """What the last injection cost, or None if nothing has recorded one."""
    target = state_dir(cwd, payload)
    if target is None:
        return None
    try:
        data = json.loads(
            (target / "ledger-context-cost").read_text(encoding="utf-8"))
        value = int(data.get("tokens"))
        return value if value >= 0 else None
    except Exception:
        return None


def state_line_budget(payload=None):
    """(limit, chosen) -- how many briefing lines are injected, and by whom.

    `chosen` is True when the project set the number, which is what decides
    who hears about a cut: a project that asked for a ceiling does not need
    telling it works, while the backstop firing means the file has gone wrong
    and somebody should know.
    """
    asked = state_max_lines(payload)
    if asked is not None:
        return asked, True
    return RUNAWAY_STATE_LINES, False


def id_list(value):
    """Ids out of a flat frontmatter list: `[ADR-0001, REJ-0002]`.

    `frontmatter()` is deliberately flat -- one `key: value` per line -- so a
    list arrives as the literal text between its brackets. Parsing it in one
    place means `reverses`, `supersedes`, `related` and `tags` are all read
    the same way instead of each caller inventing a split.
    """
    if not value:
        return []
    text = str(value).strip()
    if text in ("null", "~", "[]", "[ ]"):
        return []
    return [part.strip().strip("'\"")
            for part in text.strip("[]").split(",") if part.strip()]


def path_globs(fm):
    """The repo-relative globs a record declares it governs.

    `paths:` is what makes the compaction manifest exact rather than inferred:
    without it, which records bind the file being edited has to be guessed
    from titles and tags, which is the guesswork the manifest exists to
    replace. A trailing `/` is read as "everything under here", because that
    is what a person means by `scripts/` and a record that quietly governed
    one directory entry instead of a subtree would be worse than none.
    See ADR-0081.
    """
    out = []
    for g in id_list(fm.get("paths")):
        g = g.replace("\\", "/").strip().lstrip("./")
        if not g:
            continue
        out.append(g[:-1] + "/**" if g.endswith("/") else g)
    return out


def glob_matches(glob, candidates):
    """Which of `candidates` a single record glob covers.

    `fnmatch` is used rather than `pathlib.match`, deliberately: its `*`
    crosses `/`, so `src/**` covers `src/a/b.py` the way a reader expects a
    record's scope to read. The cost is that `src/*.py` also matches
    `src/a/b.py`; over-matching names an extra record in the manifest, which
    is the safe direction -- the same direction `tree_paths` already chooses.
    """
    glob = glob.lower()
    plain = glob.replace("**", "").replace("*", "").replace("?", "")
    hits = []
    for c in candidates:
        low = c.lower()
        if fnmatch.fnmatch(low, glob):
            hits.append(c)
        elif plain == glob and (low == glob or low.startswith(glob.rstrip("/") + "/")):
            hits.append(c)  # a bare path or directory, no wildcard in it
    return hits


def governed_by_paths(fm, candidates):
    """True when a record declares `paths:` covering any of `candidates`."""
    globs = path_globs(fm)
    if not globs:
        return None  # declares nothing: the caller decides whether to guess
    return any(glob_matches(g, candidates) for g in globs)


def spent_records(root, payload=None, cap=6):
    """Records whose declared paths match nothing in the repository.

    Either the code moved or the decision is spent, and both are worth saying.
    A record that governs a path which no longer exists is a rule nobody can
    apply and nobody can see has stopped applying. See ADR-0081.

    Returns [(id, [globs])], capped. Empty where the tree cannot be read --
    an unreadable tree is not evidence that a record is spent.
    """
    found, _complete = tree_paths(root)
    if not found:
        return []
    paths = list(found)
    out = []
    for kind in ("adr", "rej", "cr"):
        for p in records(kind, payload):
            fm = frontmatter(p) or {}
            if str(fm.get("status", "")).strip().lower() in ("reversed", "superseded"):
                continue
            globs = path_globs(fm)
            if not globs:
                continue
            dead = [g for g in globs if not glob_matches(g, paths)]
            if dead and len(dead) == len(globs):
                out.append((fm.get("id") or p.stem, dead))
                if len(out) >= cap:
                    return out
    return out


def is_reversed(path):
    """True once a rejection has been overturned by a decision.

    Until this existed there was no status that could say so, and the briefing
    injected every rejection regardless -- so the session after a reversal was
    told not to propose the thing the project had just adopted, and would cite
    the rejection to prove it. See ADR-0065.
    """
    return frontmatter(path).get("status", "").strip().lower() == REVERSED


def count_lines(path):
    """Total lines in a file, 0 if it cannot be read.

    Needed next to `head()`: a hook that only ever sees the first n lines
    cannot tell a file that fits from one that was cut.
    """
    try:
        return len(path.read_text(encoding="utf-8-sig", errors="replace").splitlines())
    except Exception:
        return 0


def suggested_max_lines(total):
    """A round number above `total`, for the raise-the-limit suggestion.

    Rounded up rather than exact, so the advice does not have to be followed
    again on the next line added.
    """
    return ((int(total) // 50) + 1) * 50


def _mapping(payload, key):
    """A config value that must be a dict, or {} if it is anything else.

    `config()` already survives invalid JSON, but valid JSON of the wrong
    shape got through: `"paths": "docs"` raised AttributeError on the next
    `.get`, inside a hook, for every call in the session. The promise is that
    a bad config reads as absent, and that has to cover the shape too.
    """
    value = config(payload).get(key)
    return value if isinstance(value, dict) else {}


def _choice(payload, key, default):
    """A config value that must be a string, lowercased, or the default."""
    value = config(payload).get(key)
    return value.lower() if isinstance(value, str) and value else default


class LedgerPathError(Exception):
    """A ledger path resolves outside the project it belongs to.

    Raised rather than returned, because every caller of `path_for` goes on
    to read or write the path it is given. A value that cannot be trusted has
    to stop being a value.
    """


def _inside(candidate, root):
    """True if `candidate` resolves within `root`, symlinks followed.

    `resolve()` is the whole point: a lexical check passes a path that walks
    nowhere suspicious and lands elsewhere anyway, because a component of it
    is a link.
    """
    try:
        return candidate.resolve().is_relative_to(root.resolve())
    except Exception:
        return False


def path_for(key, payload=None):
    """Absolute path for a ledger key, honouring .ledger.json overrides.

    An override that leaves the project is ignored and the default is used.
    `paths` is hand-editable, and `Path(root) / "C:/Windows/x"` discards the
    root entirely while `../..` walks out of it -- either way the ledger
    would be writing outside the repository it was installed in. Nothing the
    scanner proposes is ever absolute, so rejecting those costs nothing.

    **The default is checked too, and the default cannot fall back.** For a
    year this function resolved the override and then returned
    `root / DEFAULTS[key]` unexamined, on the reasoning that a fixed relative
    path cannot escape by construction. It can: not by what the string says,
    but by what the filesystem does with it. A symlink or a Windows junction
    at `docs/project-memory` -- which needs no administrator rights to
    create -- sends the briefing, the activity trail, the index and every
    record outside the project, and every hook trusts this path. Found by an
    external review that reproduced it; see ADR-0069.

    There is nowhere safer to fall back TO, since the default is the fallback,
    so this raises. `guard()` turns that into a message the user actually
    sees, because a ledger that has quietly stopped writing where it claims to
    is precisely the failure this project treats as its worst.
    """
    root = project_dir(payload)
    rel = _mapping(payload, "paths").get(key)
    if isinstance(rel, str) and rel:
        candidate = root / rel
        if _inside(candidate, root):
            return candidate
        # Kept as a fallback rather than an error: a typo in a hand-edited
        # config should not kill the ledger. No longer kept silently.
        print(f"decision-ledger: ignoring paths.{key} -- it resolves outside "
              f"the project; using the default instead", file=sys.stderr)
    default = root / DEFAULTS[key]
    if not _inside(default, root):
        raise LedgerPathError(
            f"the default ledger path for {key!r} leaves the project: "
            f"{default} resolves to {default.resolve()}. Something at that "
            f"location is a symlink or junction pointing out of the "
            f"repository. Nothing was read or written.")
    return default


def rel_path(key, payload=None):
    """Project-relative configured path, for use in messages.

    Every instruction the hooks print has to name the file this project
    actually keeps. Printing the default name at a project that adopted
    `STATUS.md` sends the reader to a file that does not exist, which is the
    adoption promise broken in the one place the user reads.

    Returns **None** when the path cannot be resolved at all. It used to
    return `DEFAULTS[key]` there, which is the one thing this docstring
    forbids: a key that resolves to nothing is not a key nobody configured,
    it is a project with no such store, and printing the default name invents
    a pointer. A caller that genuinely wants the conventional name -- because
    it is telling the user where to *write* something, not where to read --
    asks for it with `rel_path_or_default`. See ADR-0085.
    """
    root = project_dir(payload)
    try:
        return path_for(key, payload).relative_to(root).as_posix()
    except Exception:
        return None


def rel_path_or_default(key, payload=None):
    """The configured relative path, or the conventional one if it cannot
    resolve. For naming a file to WRITE: a destination that does not exist yet
    is normal, and the conventional name is the right thing to suggest."""
    return rel_path(key, payload) or DEFAULTS[key]


def rel_path_present(key, payload=None):
    """The configured relative path, but only if something is actually there.

    For naming a file to READ. A hook line that says "detail in X" must be
    silent when X is absent, in both the cases that produce an absent X: no
    such key configured, and a key whose path is not on disk. See ADR-0085.
    """
    rel = rel_path(key, payload)
    if rel is None:
        return None
    try:
        return rel if path_for(key, payload).exists() else None
    except Exception:
        return None


def is_adopted(key, payload=None):
    """True when this file predates the ledger and belongs to someone else.

    Adopted files are appended to in whatever style is already there, and are
    never rewritten, reordered or reformatted.

    The list must really be a list: `"adopted": "decisions"` would otherwise
    substring-match, so `is_adopted("decision")` came back true as well.
    """
    adopted = config(payload).get("adopted")
    return isinstance(adopted, list) and key in adopted


def ledger_dir(payload=None):
    """The default ledger directory. Still used where a project has no config."""
    return project_dir(payload) / LEDGER_DIRNAME


def ledger_exists(payload=None):
    """True only if this project actually uses the ledger.

    Either it has a .ledger.json, or it has the default directory. Every hook
    checks this first and exits silently when false, so installing the plugin
    globally does not spray files into unrelated projects.
    """
    if (project_dir(payload) / CONFIG_NAME).is_file():
        return True
    return ledger_dir(payload).is_dir()


def ledger_paths(payload=None):
    """Every path the ledger owns or has adopted, relative to the project.

    Used to tell ledger edits apart from code edits.
    """
    root = project_dir(payload)
    out = []
    for key in DEFAULTS:
        # Via path_for so a rejected override cannot make a ledger file look
        # like code (which would fire the unrecorded-change nag on our own
        # writes) or make code look like a ledger file (which would silence
        # it for real work).
        try:
            out.append(path_for(key, payload).relative_to(root).as_posix())
        except Exception:
            out.append(Path(DEFAULTS[key]).as_posix())
    return out


def is_ledger_path(rel_path, payload=None):
    """True if a repo-relative path belongs to the ledger."""
    rel = Path(rel_path).as_posix()
    for known in ledger_paths(payload):
        if rel == known or rel.startswith(known.rstrip("/") + "/"):
            return True
    return False


def frozen_paths(payload=None):
    """Repo-relative paths the ledger has taken over and stopped writing.

    The third state. `adopted` alone described two outcomes that are not the
    same thing -- "the ledger appends to this now" and "nobody touched it and
    it is still being written by hand" -- so a file could stay live beside
    the ledger without anyone deciding that it should. That is dual
    maintenance reached by default rather than chosen, which is the same
    failure as the silent install one layer up (ADR-0061).

    A frozen file is the historical copy: never written to again, never
    modified to say so, kept exactly as its author left it.
    """
    value = config(payload).get("frozen")
    if not isinstance(value, list):
        return []
    return [Path(v).as_posix() for v in value if isinstance(v, str) and v]


def is_frozen_path(rel_path, payload=None):
    """True if this repo-relative path was frozen at the handover."""
    rel = Path(rel_path).as_posix()
    for known in frozen_paths(payload):
        if rel == known or rel.startswith(known.rstrip("/") + "/"):
            return True
    return False


def is_recording_path(rel_path, payload=None):
    """True if this path is somewhere reasoning actually gets recorded.

    Every recording path is a ledger path; the activity trail is the one that
    is not. It is written by the PostToolUse hook on every file edit, so it is
    evidence that something was *edited*, never that anything was *recorded*.

    Conflating the two silenced the Stop gate exactly when it mattered. On the
    first edit in a freshly installed project the hook creates
    `activity/.gitignore`, git reports it as untracked, the gate saw "a ledger
    file changed" and stayed quiet -- so the first session of every new
    project, the one where the habit is being set, got no reminder at all.
    Found by replaying a whole session in order; no single-hook test can see
    it, because it takes an earlier turn to create the condition.
    """
    if not is_ledger_path(rel_path, payload):
        return False
    try:
        activity = Path(path_for("activity", payload)).relative_to(
            project_dir(payload)).as_posix()
    except Exception:
        activity = DEFAULTS["activity"]
    rel = Path(rel_path).as_posix()
    return not (rel == activity or rel.startswith(activity.rstrip("/") + "/"))


_GIT_DIR_CACHE = {}


def is_git_repo(root):
    """True for a normal checkout, a worktree, or a submodule.

    `.git` is a *directory* only in a primary checkout. In a linked worktree
    and in a submodule it is a plain file holding `gitdir: <path>`, so
    `.is_dir()` is false and every caller concluded the project had no
    version control at all: the scanner reported "not a git repository", the
    miner returned zero commits, and a worked-on project read as greenfield.

    Claude Code's own desktop sessions run in worktrees, which is where this
    was found.
    """
    return (Path(root) / ".git").exists()


def git_dir(root):
    """The real git directory for `root`, or None.

    Asked of git rather than assumed, because in a worktree the per-worktree
    git directory lives under the primary repository's `.git/worktrees/<name>`
    and `root/.git` is a file. Anything writing state next to the repository
    has to go here, or it silently fails -- which is what broke the Stop
    hook's de-duplication, leaving it to repeat the same reminder every turn.
    """
    import subprocess
    key = str(root)
    if key in _GIT_DIR_CACHE:  # three callers per Stop hook; one subprocess
        return _GIT_DIR_CACHE[key]
    _GIT_DIR_CACHE[key] = None
    try:
        out = subprocess.run(["git", "rev-parse", "--absolute-git-dir"],
                             cwd=str(root), capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=10)
    except Exception:
        return None
    if out.returncode != 0 or not out.stdout.strip():
        return None
    _GIT_DIR_CACHE[key] = Path(out.stdout.strip())
    return _GIT_DIR_CACHE[key]


# Directories never worth walking: dependency trees, build output, caches.
# Other dot-directories are kept on purpose -- `.claude` and `.github` hold
# real decisions, and a change there is work like any other.
SKIP_DIRS = {
    ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "env",
    "__pycache__", ".mypy_cache", ".pytest_cache", ".ruff_cache", ".tox",
    "dist", "build", "out", "target", ".next", ".nuxt", ".parcel-cache",
    ".gradle", ".terraform", "vendor", ".idea", ".vs", ".cache",
}
TREE_FILE_CAP = 20000
TREE_SECONDS_CAP = 5.0


def tree_paths(root, cap=TREE_FILE_CAP, seconds=TREE_SECONDS_CAP):
    """Fingerprint every file in the project without asking git.

    Returns ({path: "<size>:<mtime>"}, complete) or (None, False).

    This exists because change detection used to be git and nothing else, so
    in a project without git every Stop-hook protection was off -- including
    the orphan guard on the briefing, which is the only mutable file here and
    therefore the only place content can be lost outright. A reporter put it
    exactly right: the single file that can lose content, in the one
    environment with no recovery, with its only guard disabled and no notice
    to the user. See ADR-0047.

    No `.gitignore` parsing. A half-correct glob implementation is a bug
    factory, and getting it wrong in the lenient direction means naming a
    generated file as changed -- over-reporting, which is the safe direction
    this module already chooses elsewhere. The skip list plus the cap carries
    it; see REJ-0010.
    """
    root = Path(root)
    found = {}
    complete = True
    deadline = time.monotonic() + seconds
    try:
        for dirpath, dirnames, filenames in os.walk(root, onerror=None):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
            for name in sorted(filenames):
                full = Path(dirpath) / name
                try:
                    rel = full.relative_to(root).as_posix()
                except ValueError:
                    continue
                try:
                    st = full.stat()
                    found[rel] = f"{st.st_size}:{int(st.st_mtime)}"
                except OSError:
                    found[rel] = "?"
                if len(found) >= cap:
                    return found, False
            if time.monotonic() > deadline:
                complete = False
                break
    except Exception:
        return (found, False) if found else (None, False)
    return found, complete


def changed_paths(cwd, payload=None):
    """What the tree holds now, and how we found out.

    Returns (paths, source) where source is one of:

      "git"           git reported it: modified and untracked paths
      "walk"          every file in the project, fingerprinted directly
      "partial-walk"  the walk hit its cap or its clock
      "none"          neither worked; nothing can be told

    Git stays the fast path where it exists, and it is more than an
    optimisation: it honours `.gitignore` exactly and it reports deletions,
    which a walk cannot see. But it is no longer the only source, so the
    protections no longer switch on and off with `git init`. The source is
    stored in the baseline and a baseline from a different source is treated
    as absent, because the two sets are not comparable: git lists only dirty
    paths, a walk lists all of them.
    """
    if is_git_repo(cwd):
        paths = dirty_paths(cwd)
        if paths is not None:
            return paths, "git"
    paths, complete = tree_paths(cwd)
    if paths is None:
        return None, "none"
    return paths, ("walk" if complete else "partial-walk")


def state_dir(cwd, payload=None):
    """Where the hooks keep their own state: baselines and de-dup markers.

    The git directory when there is one -- it is outside the working tree, so
    nothing appears in the user's diff, and `git_dir` already resolves it
    correctly in a worktree. Without git it goes in a cache folder inside the
    activity trail, which ignores everything but its own `.gitignore`, so a
    project that gains git later does not suddenly carry these files.

    Returns None when there is nowhere to write, in which case the callers
    warn rather than go quiet.
    """
    gd = git_dir(cwd)
    if gd is not None:
        return gd
    try:
        folder = activity_dir(payload) / ".cache"
        folder.mkdir(parents=True, exist_ok=True)
        return folder
    except Exception:
        return None


def dirty_paths(cwd):
    """Every path git reports as modified or untracked, with its fingerprint.

    Returns {path: "<size>:<mtime>"} or None when git is unavailable. Used to
    tell what a session actually changed from what was already lying around.
    """
    import subprocess
    try:
        out = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all"],
            cwd=str(cwd), capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=10)
    except Exception:
        return None
    if out.returncode != 0:
        return None
    found = {}
    for line in out.stdout.splitlines():
        if len(line) <= 3:
            continue
        path = line[3:].strip()
        if " -> " in path:  # rename: keep the destination
            path = path.split(" -> ")[-1]
        path = path.strip('"')
        try:
            st = (Path(cwd) / path).stat()
            found[path] = f"{st.st_size}:{int(st.st_mtime)}"
        except OSError:
            found[path] = "?"
    return found


def write_session_baseline(cwd, payload=None):
    """Record the state of the tree at session start.

    Without this the Stop hook reported every untracked file in the working
    tree as an unrecorded change of this session -- editor settings, local
    scratch, anything not yet gitignored. A live session had it flag a file it
    had never written to. The warning that matters then looks exactly like the
    noise, which is how a reminder gets ignored.

    Returns the detection source -- "git", "walk", "partial-walk" or "none" --
    so SessionStart can say so in one line when it is anything but "git". A
    protection that has quietly switched itself off is the worst mode there
    is, because the user believes it is guarding them.
    """
    paths, source = changed_paths(cwd, payload)
    sd = state_dir(cwd, payload)
    if sd is None or paths is None:
        return "none"
    try:
        (sd / "ledger-baseline").write_text(
            json.dumps({"paths": paths, "head": head_sha(cwd),
                        "source": source}),
            encoding="utf-8")
    except OSError:
        return "none"
    return source


BRIEFING_SNAPSHOT = "ledger-briefing-snapshot"


def write_briefing_snapshot(cwd, payload=None):
    """Keep a copy of the briefing as it was when the session started.

    The orphan guard compares the briefing against its last *committed*
    version, so without git it had nothing to compare against -- making the
    warning run (ADR-0047) was not enough on its own. One capped file, at most
    150 lines by its own rule, so a verbatim copy costs nothing and is the
    only way to answer "did this session drop a line" where there is no
    history. See ADR-0050.
    """
    sd = state_dir(cwd, payload)
    path = path_for("briefing", payload)
    if sd is None or not path.is_file():
        return False
    try:
        (sd / BRIEFING_SNAPSHOT).write_text(
            path.read_text(encoding="utf-8-sig", errors="replace"),
            encoding="utf-8")
        return True
    except OSError:
        return False


def read_briefing_snapshot(cwd, payload=None):
    """The session-start copy of the briefing, or None."""
    sd = state_dir(cwd, payload)
    if sd is None:
        return None
    try:
        return (sd / BRIEFING_SNAPSHOT).read_text(encoding="utf-8")
    except Exception:
        return None


def head_sha(cwd):
    """The current commit, or None where there is none yet."""
    import subprocess
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], cwd=str(cwd),
                             capture_output=True, text=True, encoding="utf-8",
                             errors="replace", timeout=10)
    except Exception:
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def committed_since(cwd, base_head):
    """Paths touched by commits made since `base_head`, or [] if unknown."""
    import subprocess
    if not base_head:
        return []
    try:
        out = subprocess.run(["git", "diff", "--name-only", f"{base_head}..HEAD"],
                             cwd=str(cwd), capture_output=True, text=True,
                             encoding="utf-8", errors="replace", timeout=15)
    except Exception:
        return []
    if out.returncode != 0:
        return []
    return [ln.strip() for ln in out.stdout.splitlines() if ln.strip()]


def read_session_baseline(cwd, payload=None, source=None):
    """The session-start snapshot: {"paths": {...}, "head": sha}, or None.

    A baseline taken from a different source than the caller is now using is
    reported as absent. A project that starts without git and gets `git init`
    mid-session would otherwise diff a full file listing against a list of
    dirty paths and call almost everything changed. Over-reporting on that one
    turn is right; silently comparing two incompatible sets is not.
    """
    sd = state_dir(cwd, payload)
    if sd is None:
        return None
    try:
        data = json.loads((sd / "ledger-baseline").read_text(encoding="utf-8"))
    except Exception:
        return None
    if isinstance(data, dict) and "paths" in data:
        if source is not None and data.get("source", "git") != source:
            return None
        return data
    # An older baseline held the path map alone. Those were always from git.
    if source is not None and source != "git":
        return None
    return {"paths": data if isinstance(data, dict) else {}, "head": None}


# --- Instruction files that can outrank the ledger ------------------------
#
# A project's CLAUDE.md is injected into every turn and is the user's own
# standing instruction. `.ledger.json` is a config file nothing reads aloud.
# So when adoption closed a project's existing decisions log and left
# CLAUDE.md routing decisions to it, the hard rule won every time: the ledger
# received nothing for three weeks while decisions landed daily in the closed
# file, and every surface still reported healthy. The principle that came out
# of it -- never close a store you cannot redirect -- needs the conflict to be
# detectable, which is what this section is for. See ADR-0078.

# --- Structure version ----------------------------------------------------
#
# The format version says how `.ledger.json` is shaped. This says how the
# *tree* is arranged, and it moves only when a plugin release needs an
# existing ledger reorganised. An update must never restructure anything on
# its own, so this is a number the hooks compare and report -- never act on.
# See ADR-0080.
#
#   1  everything up to 0.3.0: no `structure` key, folders as ledger-adopt
#      and the decision-ledger skill left them.
#   2  0.4.0: the same tree, plus the guarantee that a takeover run has
#      checked the routing, the staleness and the store layout against each
#      other (ADR-0078) and found them consistent.
STRUCTURE_VERSION = 2


def ledger_structure(payload=None):
    """The structure version this project's ledger was last arranged for."""
    try:
        return int(config(payload).get("structure") or 1)
    except (TypeError, ValueError):
        return 1


def structure_behind(payload=None):
    """(have, want) when this ledger predates the running plugin's layout.

    Returns None when they match, which is the common case and the one that
    must stay silent: a line every session telling a well-maintained project
    that it is fine is noise, and noise is how real warnings get ignored.
    """
    have = ledger_structure(payload)
    if have >= STRUCTURE_VERSION:
        return None
    return have, STRUCTURE_VERSION


INSTRUCTION_NAMES = ("CLAUDE.md", "AGENTS.md")
INSTRUCTION_FILE_CAP = 40

# A line that names a closed store in order to say it is closed is not a
# conflict, it is the fix. Without this, a project that documented the
# closure correctly would be reported as broken forever -- a guard that cries
# wolf, which REJ-0004 exists to avoid. The cost is the inverse: a routing row
# whose text happens to carry one of these words is missed.
CLOSURE_WORDS = ("frozen", "closed", "historical", "no longer", "do not write",
                 "don't write", "superseded", "read-only", "read only",
                 "archive", "legacy", "retired")


def instruction_files(root):
    """Every CLAUDE.md / AGENTS.md in the project, nested ones included.

    Nested ones count: Claude Code loads the one nearest the file being
    edited, so a routing table three directories down outranks the root for
    work in that subtree.
    """
    root = Path(root)
    out = []
    try:
        for dirpath, dirnames, filenames in os.walk(root, onerror=None):
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
            for name in sorted(filenames):
                if name in INSTRUCTION_NAMES:
                    out.append(Path(dirpath) / name)
                    if len(out) >= INSTRUCTION_FILE_CAP:
                        return out
    except Exception:
        return out
    return out


def routing_conflicts(root, payload=None, targets=None):
    """Instruction lines still routing records at a store the ledger closed.

    `targets` are repo-relative paths; it defaults to whatever `.ledger.json`
    marks frozen. The adoption path passes the store it is about to close,
    because at that moment the config does not say so yet -- which is the
    whole point: the check has to run *before* the closure, not after.

    Returns [{"file", "line", "text", "target"}], newest-shallowest first. An
    empty list means no conflict was found, which is not the same as none
    existing: this matches on the store's file name, so a routing rule that
    names it some other way is missed.
    """
    root = Path(root)
    if targets is None:
        targets = frozen_paths(payload)
    names = {}
    for t in targets:
        base = Path(t).name
        if base:
            names.setdefault(base.lower(), Path(t).as_posix())
    if not names:
        return []

    out = []
    for path in instruction_files(root):
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except Exception:
            continue
        try:
            rel = path.relative_to(root).as_posix()
        except ValueError:
            rel = path.name
        for n, text in enumerate(lines, start=1):
            low = text.lower()
            if any(w in low for w in CLOSURE_WORDS):
                continue
            for base, target in names.items():
                if base in low:
                    out.append({"file": rel, "line": n,
                                "text": text.strip()[:160], "target": target})
                    break
    return out


def newest_record(payload=None):
    """(date string, Path) of the most recently dated record, or (None, None).

    The record's own frontmatter date, not its mtime: a fresh clone resets
    every mtime, and staleness measured from a clone would read as zero on
    exactly the machine that just arrived and needs to know.
    """
    best_date, best_path = None, None
    for kind in ("adr", "rej", "cr"):
        for p in records(kind, payload):
            d = (frontmatter(p) or {}).get("date")
            if not isinstance(d, str) or not d.strip():
                continue
            d = d.strip()[:10]
            if best_date is None or d > best_date:
                best_date, best_path = d, p
    return best_date, best_path


def commits_since(cwd, date_str):
    """How many commits land on or after `date_str`, or None without git."""
    import subprocess
    if not date_str:
        return None
    try:
        out = subprocess.run(
            ["git", "rev-list", "--count", f"--since={date_str} 00:00", "HEAD"],
            cwd=str(cwd), capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=10)
    except Exception:
        return None
    if out.returncode != 0:
        return None
    try:
        return int(out.stdout.strip())
    except ValueError:
        return None


def staleness(cwd, payload=None):
    """(days, commits, record_path) when the ledger has gone quiet, else None.

    A ledger whose newest record is far older than the repository's newest
    commit is a fact the plugin can compute, and the external report that
    found the routing conflict pointed out that this one line would have
    caught it on day one -- and catches every other cause of staleness too,
    including the ones nobody has thought of yet. See ADR-0078.
    """
    date_str, path = newest_record(payload)
    if not date_str:
        return None
    try:
        then = datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        return None
    days = (datetime.now() - then).days
    n = commits_since(cwd, date_str)
    if n is None:
        return None
    return days, n, path


def changed_this_session(cwd, payload=None):
    """What this session changed -- not everything the tree is carrying.

    A path is this session's work if it was not already dirty at session
    start, or if its size or mtime has moved since. With no baseline every
    path is reported: over-reporting is the safe direction when the hook
    genuinely cannot tell. Returns None only when nothing at all can be told.

    This lives here, rather than in the hook that first needed it, because two
    hooks now ask the same question and ADR-0046 is what a second copy of a
    rule looks like six weeks later.
    """
    now, source = changed_paths(cwd, payload)
    if now is None:
        return None
    base = read_session_baseline(cwd, payload, source=source)
    if not base:
        return list(now)
    was = base.get("paths") or {}
    return [p for p, fp in now.items() if was.get(p) != fp]


def today():
    return datetime.now().strftime("%Y-%m-%d")


def now_iso():
    return datetime.now(timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M:%S %z")


def records(kind, payload=None):
    """All record paths of one kind, sorted."""
    d = path_for(KIND_KEY[kind], payload)
    if not d.is_dir():
        return []
    return sorted(p for p in d.glob("*.md") if p.name != "README.md")


# A record filename, with or without a letter prefix. `adr-tools` -- by far the
# most widespread ADR convention -- writes `0001-module-boundaries.md` with no
# prefix at all, so a prefix cannot be required.
#
# The `< YEAR_FLOOR` test is what keeps a bare number from matching a date.
# `2026-11-22-notes.md` would otherwise read as record 2026 and push the next
# id to 2027. No project has 1,900 decision records; many have filenames that
# begin with a year.
YEAR_FLOOR = 1900
RECORD_STEM_RE = re.compile(
    r"^(?:(ADR|REJ|CR|RFC|DEC)[-_]?)?(\d{1,4})(?:[-_]|$)", re.I)


def record_number(stem, prefix=None):
    """The numeric id in a record filename, or None if it is not one.

    `prefix` restricts the match to one kind. A bare-numeric name has no kind,
    so it counts towards whatever kind owns the directory it sits in -- which
    is the point: an adopted `docs/adr` holding 0001..0004 must make the next
    decision 0005, not 0001 again.
    """
    m = RECORD_STEM_RE.match(stem)
    if not m:
        return None
    found, digits = m.group(1), int(m.group(2))
    if found is None:
        return digits if digits < YEAR_FLOOR else None
    if prefix and found.upper() != prefix.upper():
        return None
    return digits


def record_name_style(kind=None, payload=None):
    """"prefixed" (ADR-0003-title.md) or "bare" (0003-title.md).

    Set by the adoption scanner from what the existing folder already does,
    and applied ONLY to a record kind whose folder was adopted. The ledger's
    own folders keep the prefixed names regardless: matching a convention is
    for fitting into someone else's directory, not for restyling ours.
    """
    style = _choice(payload, "record_names", "prefixed")
    if style != "bare":
        return "prefixed"
    if kind is not None and not is_adopted(KIND_KEY[kind], payload):
        return "prefixed"
    return "bare"


def next_id(kind, payload=None):
    """Next free numeric id for a record kind. Scans rather than counts, so a
    deleted or manually added file cannot cause a collision.

    Counts the project's own unprefixed records too. Restarting at 0001 beside
    someone's existing 0001 puts two different decisions under one number,
    which is worse than a gap in the sequence.
    """
    highest = 0
    for p in records(kind, payload):
        num = record_number(p.stem, PREFIX[kind])
        if num is not None:
            highest = max(highest, num)
    return highest + 1


def slugify(text, max_len=48):
    out = []
    for ch in text.lower().strip():
        if ch.isalnum():
            out.append(ch)
        elif ch in " -_/":
            out.append("-")
    slug = "".join(out)
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug.strip("-")[:max_len] or "untitled"


ACTIVITY_GITIGNORE = "# Working notes, not documentation.\n*\n!.gitignore\n"


def activity_dir(payload=None):
    """The activity folder, created with its .gitignore already in place.

    Both writers go through here. Only one of them used to create the
    .gitignore, so whichever wrote first decided whether the trail was ignored
    -- and the PreCompact hook, which writes first in most sessions, did not.
    The result was a raw working-notes trail committed into the repository,
    which is the one thing its own ignore file says it must not be.
    """
    folder = path_for("activity", payload)
    folder.mkdir(parents=True, exist_ok=True)
    gi = folder / ".gitignore"
    if not gi.exists():
        try:
            gi.write_text(ACTIVITY_GITIGNORE, encoding="utf-8", newline="\n")
        except OSError:
            pass
    return folder


def append_line(path, line):
    """Append one line, creating the file if needed. Append-only by contract."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as fh:
        fh.write(line.rstrip("\n") + "\n")


DEFAULT_CHANGELOG_ENTRY = "- {date} **{id}** {title} - `{path}`"
# Surveying 82 real projects found 20 newest-first changelogs to 1
# oldest-first. The default follows the evidence; see ADR-0011.
DEFAULT_ORDER = "newest-first"


def _write_atomic(path, text):
    """Replace a file's contents without ever leaving it truncated.

    Writes a sibling temp file and renames over the target, so an interrupted
    write cannot destroy an adopted changelog that may be the only copy of
    years of work.

    `newline=""` disables translation: the bytes written are exactly the
    string given. Writing with newline="\\n" rewrote every line ending of a
    CRLF file, which git then hid behind its own normalisation.

    The temp name carries the pid. With a fixed name, two sessions appending at
    the same moment wrote the same temp file and one `os.replace` then failed
    because the other had already renamed it -- measured as two of four
    concurrent records landing on disk with no changelog entry and a traceback
    for the caller. And the temp file is removed on failure, or a read-only
    target leaves `CHANGELOG.md.ledger-tmp` lying beside it forever.
    """
    tmp = path.with_name(f"{path.name}.{os.getpid()}.ledger-tmp")
    try:
        with tmp.open("w", encoding="utf-8", newline="") as fh:
            fh.write(text)
        # os.replace is atomic but not unconditional: on Windows it raises
        # ERROR_ACCESS_DENIED while any other handle holds the destination
        # open, and the holder need not be another writer -- a reader, an
        # indexer or a virus scanner will do. A brief retry costs nothing and
        # removes a crash that had nothing to do with the caller. The last
        # attempt is allowed to raise, so a genuinely read-only target still
        # reports. ADR-0074.
        for attempt in range(REPLACE_ATTEMPTS):
            try:
                os.replace(tmp, path)
                break
            except PermissionError:
                if attempt == REPLACE_ATTEMPTS - 1:
                    raise
                time.sleep(0.05)
    except Exception:
        try:
            tmp.unlink()
        except OSError:
            pass
        raise


REPLACE_ATTEMPTS = 20


@contextlib.contextmanager
def exclusive(path, timeout=10.0, stale=30.0):
    """Hold a lock beside `path` for one read-modify-write.

    Unique temp names stopped two concurrent writers from clobbering each
    other's temp file, and did nothing about the real problem: both read the
    changelog, both spliced their own entry into what they read, and both
    wrote. The second write was complete and correct and silently dropped the
    first entry -- measured as five records producing three changelog lines.
    On Windows `os.replace` also fails outright while another process holds
    the destination open, which is how it surfaced.

    A lock file rather than a library: this plugin has no dependencies, and
    `O_CREAT | O_EXCL` is atomic on every filesystem that matters. A lock left
    behind by a killed process is stolen once it goes stale, so a crash cannot
    wedge the ledger permanently.
    """
    lock = path.with_name(path.name + ".ledger-lock")
    deadline = time.time() + timeout
    fd = None
    while fd is None:
        try:
            fd = os.open(str(lock), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
        except FileExistsError:
            try:
                age = time.time() - lock.stat().st_mtime
            except OSError:
                continue  # it vanished between the failure and the stat; retry
            if age > stale:
                try:
                    lock.unlink()
                except OSError:
                    pass
                continue
            if time.time() > deadline:
                raise RuntimeError(
                    f"timed out waiting for {lock.name}; another session may be "
                    "writing the ledger. Delete it if nothing else is running.")
            time.sleep(0.05)
        except OSError:
            # NOT necessarily an unwritable directory. Measured on Windows:
            # 5.3% of contended acquisitions (490 of 9,294) raise
            # PermissionError rather than FileExistsError, because a lock the
            # previous holder has just unlinked sits in a delete-pending state
            # and Windows answers ERROR_ACCESS_DENIED for it. Breaking out
            # here treated that transient collision as a permanent condition
            # and ran the read-modify-write UNLOCKED -- which is the
            # one-in-seven flake: two unlocked writers, one os.replace onto a
            # file the other holds open, PermissionError and a lost changelog
            # entry. 5.3% per acquisition with five writers is the rate that
            # was being seen.
            #
            # So this is now treated as contention and retried. The
            # availability trade-off is kept, but it is only taken once the
            # deadline has actually passed rather than on the first odd
            # errno: when the lock genuinely cannot be created, recording
            # unlocked still beats refusing to record. ADR-0074.
            if time.time() > deadline:
                break
            time.sleep(0.05)
    try:
        yield
    finally:
        if fd is not None:
            try:
                os.close(fd)
            except OSError:
                pass
            try:
                lock.unlink()
            except OSError:
                pass


# Was private until record allocation needed the same lock (ADR-0074).
_exclusive = exclusive


def dominant_newline(text):
    """The line ending a file actually uses, so an insert can match it."""
    crlf = text.count("\r\n")
    lf = text.count("\n") - crlf
    return "\r\n" if crlf > lf else "\n"


def _as_newline(text, newline):
    """Re-express text with one consistent line ending."""
    normalised = text.replace("\r\n", "\n").replace("\r", "\n")
    return normalised if newline == "\n" else normalised.replace("\n", newline)


def changelog_entry(payload=None, **fields):
    """Render one changelog entry using the project's own format."""
    template = config(payload).get("changelog_entry") or DEFAULT_CHANGELOG_ENTRY
    try:
        return template.format(**fields)
    except Exception:
        return DEFAULT_CHANGELOG_ENTRY.format(**fields)


def _add_changelog_entry_locked(text, payload=None):
    """Add an entry to the changelog, respecting the project's ordering.

    Newest-first (the default) inserts above the most recent existing entry.
    Oldest-first appends. The distinction matters: appending to the bottom of
    a newest-first file files the entry under the oldest heading, which is
    actively wrong rather than merely inconsistent.

    Existing content is never reordered, reformatted or removed; the only
    change is the inserted block. A file that cannot be decoded as UTF-8 is
    left completely alone -- see below.
    """
    path = path_for("changelog", payload)
    path.parent.mkdir(parents=True, exist_ok=True)
    block = text.rstrip("\n") + "\n"

    if not path.is_file():
        _write_atomic(path, block)
        return path

    # Strict decode, and no newline translation on the way in: reading with
    # errors="replace" would substitute U+FFFD for undecodable bytes, and
    # reading in text mode would hide whether the file is CRLF. Either way the
    # write-back rewrites a file that may be the only copy.
    try:
        with path.open("r", encoding="utf-8", newline="") as fh:
            original = fh.read()
    except UnicodeDecodeError as exc:
        raise RuntimeError(
            f"{path} is not valid UTF-8 ({exc.reason} at byte {exc.start}); "
            "refusing to rewrite it. Add the entry by hand, or convert the "
            "file to UTF-8 first."
        ) from None

    # Match the file's own line endings. Writing LF into a CRLF file rewrites
    # every line in it, and git's normalisation hides that in review.
    eol = dominant_newline(original)
    block = _as_newline(block, eol)
    order = _choice(payload, "changelog_order", DEFAULT_ORDER)
    tail_sep = "" if original.endswith(("\n", "\r")) else eol

    if order != "newest-first":
        _write_atomic(path, original + tail_sep + block)
        return path

    lines = original.splitlines(keepends=True)
    cut = next((i for i, ln in enumerate(lines) if ln.startswith("## ")), None)
    if cut is None:
        # No entry headings yet: nothing to insert above, so append.
        _write_atomic(path, original + tail_sep + block)
        return path

    before, after = "".join(lines[:cut]), "".join(lines[cut:])
    # Exact check: the two halves must rejoin into the original, character for
    # character. Anything else means the splice went wrong and the file stays
    # as it was.
    if before + after != original:
        raise RuntimeError("changelog insertion would alter existing content")
    _write_atomic(path, before + block + eol + after)
    return path


def add_changelog_entry(text, payload=None):
    """Add an entry to the changelog, serialised against other sessions.

    The lock covers the whole read-modify-write, because that is the unit that
    has to be atomic: two sessions that each read, splice and write produce one
    complete, correct file that is missing the other's entry.
    """
    path = path_for("changelog", payload)
    path.parent.mkdir(parents=True, exist_ok=True)
    with exclusive(path):
        return _add_changelog_entry_locked(text, payload)


def tail(path, n):
    try:
        lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    except Exception:
        return []
    return lines[-n:] if n else lines


def head(path, n):
    try:
        lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    except Exception:
        return []
    return lines[:n]


def frontmatter(path):
    """Minimal YAML frontmatter reader. Flat key: value pairs only -- the
    records are written by us and deliberately keep frontmatter flat.

    Read as utf-8-sig, because a UTF-8 BOM made the first line `\\ufeff---`
    instead of `---`, so the whole block was skipped: the record lost its id,
    status and date in the index and in the session briefing, and fell back to
    its filename and its first heading. Several Windows editors write a BOM by
    default, so this is a likely state for a record a human created by hand.
    """
    data = {}
    try:
        lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    except Exception:
        return data
    if not lines or lines[0].strip() != "---":
        return data
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if ":" in line:
            k, _, v = line.partition(":")
            data[k.strip()] = v.strip()
    return data


def title_of(path):
    fm = frontmatter(path)
    if fm.get("title"):
        return fm["title"]
    for line in head(path, 40):
        if line.startswith("# "):
            return line[2:].strip()
    return path.stem



# ---------------------------------------------------------------------------
# Opting a project in
#
# Every hook exits silently when the project has no ledger (ADR-0045 reverses
# the silence, not the gate). These three helpers decide whether this project
# asked for one, whether it already keeps notes of its own, and how to create
# the ledger when the answer is yes.
# ---------------------------------------------------------------------------

PLUGIN_KEY_PREFIX = "decision-ledger"


def _enabled_in(path):
    """True if `path` is a settings file that switches this plugin on.

    Anything unreadable, non-JSON or of the wrong shape counts as "no", for
    the reason ADR-0020 gives: a config we cannot parse is not evidence of
    anything, and guessing from it is worse than ignoring it.
    """
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except Exception:
        return False
    plugins = data.get("enabledPlugins") if isinstance(data, dict) else None
    if not isinstance(plugins, dict):
        return False
    for key, value in plugins.items():
        if isinstance(key, str) and key.split("@")[0] == PLUGIN_KEY_PREFIX:
            if value is True:
                return True
    return False


def project_scope_enabled(root):
    """True if THIS project's own settings switch the plugin on.

    That is the only signal available for "the user asked for it here". An
    install at user scope says the plugin is available everywhere and chosen
    nowhere, so it cannot imply consent for any particular repository.

    Reading the harness's settings file is the weak point: the path and the
    `enabledPlugins` shape are Claude Code's, not ours, and if either changes
    this returns False. That is the safe direction -- the project is then
    treated as not opted in and told so, which is the old behaviour plus a
    sentence.
    """
    root = Path(root)
    for name in ("settings.json", "settings.local.json"):
        if _enabled_in(root / ".claude" / name):
            return True
    return False


# A scaffold younger than this is treated as this session's own work rather
# than as somebody's history. Two days, not two hours: the gap that exposed
# the defect was 69 minutes, and the thing on the other side of the line is
# measured in months. Anything in between is called history, because offering
# a handover on a young project costs a sentence and declining one on an old
# project is how the plugin went silent for two days.
SCAFFOLD_MAX_AGE_DAYS = 2

# A notes file this large was not written an hour ago by a scaffolding pass.
# Size is free -- the stat has already happened -- and it is the only age
# signal that survives in a project with no git whose files were all touched
# today.
ESTABLISHED_BYTES = 20_000


def repo_age_days(root):
    """Age of the repository's first commit in days, or None.

    `rev-list --max-parents=0` is the root commit and costs one object read,
    unlike `log --reverse`, which walks the whole history. The function runs
    inside a SessionStart hook with a timeout, so the cheap form is the only
    one available (ADR-0045's cost section).
    """
    import subprocess
    import time
    try:
        out = subprocess.run(
            ["git", "log", "--max-parents=0", "--format=%ct", "--max-count=1"],
            cwd=str(root), capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=10)
    except Exception:
        return None
    first = (out.stdout or "").strip().splitlines()
    if out.returncode != 0 or not first:
        return None
    try:
        return max(0.0, (time.time() - float(first[0])) / 86400.0)
    except ValueError:
        return None


def own_notes(root):
    """What notes this project already keeps, and whether they are history.

    Two questions, not one. `keeps_own_notes` only ever answered the first,
    by filename, and the second is the one that decides what to do: a
    `STATUS.md` written sixty seconds ago by a scaffolding pass and eight
    months of maintained notes are the same string. Treating them alike is
    what made the auto-create branch unreachable for anyone whose standing
    rules create those files at the start of every project -- which is
    exactly the population that installs a decision ledger.

    Returns {"names": [...], "established": bool, "why": str}.

    Cheap by construction: filenames in the root and one level into `docs/`,
    the known memory directories, the `stat` those listings already did, and
    one root-commit lookup. No file contents, no history mining -- this runs
    inside a SessionStart hook with a timeout.
    """
    root = Path(root)
    try:
        import scan_project as S
    except Exception:
        return {"names": [], "established": False, "why": ""}

    import time
    interesting = ("changelog", "status", "journey", "decisions",
                   "rejections", "constraints")
    found = []
    oldest_days = None
    biggest = 0

    def note(path, name):
        nonlocal oldest_days, biggest
        found.append(name)
        try:
            st = path.stat()
        except OSError:
            return
        age = max(0.0, (time.time() - st.st_mtime) / 86400.0)
        oldest_days = age if oldest_days is None else max(oldest_days, age)
        biggest = max(biggest, st.st_size)

    def look(folder, limit=200):
        if not folder.is_dir():
            return
        try:
            entries = sorted(folder.iterdir())[:limit]
        except OSError:
            return
        for f in entries:
            if f.is_file() and S.role_of(f) in interesting:
                note(f, f.name)

    look(root)
    look(root / "docs")
    for rel in S.MEMORY_DIRS:
        d = root / rel
        if d.as_posix().endswith("project-memory"):
            continue  # our own layout is not somebody else's notes
        try:
            files = [p for p in d.iterdir() if p.is_file()] if d.is_dir() else []
        except OSError:
            files = []
        for p in files[:50]:
            note(p, rel + "/")  # one name for the directory, deduped below

    names = sorted(set(found))
    if not names:
        return {"names": [], "established": False, "why": ""}

    why = ""
    if oldest_days is not None and oldest_days > SCAFFOLD_MAX_AGE_DAYS:
        why = f"they have been here {oldest_days:.0f} days"
    elif biggest >= ESTABLISHED_BYTES:
        why = f"one of them is {biggest // 1000} KB of writing"
    else:
        age = repo_age_days(root)
        if age is not None and age > SCAFFOLD_MAX_AGE_DAYS:
            why = f"this repository is {age:.0f} days old"

    return {"names": names, "established": bool(why), "why": why}


def keeps_own_notes(root):
    """Names of the project's existing notes, if it keeps any.

    The name-only question. `own_notes` answers it together with the one
    that decides what to do about it; this remains for callers that only
    need to know whether there is anything there at all.
    """
    return own_notes(root)["names"]


STUB_BRIEFING = """\
# Project state

**Updated:** {date}

> Created automatically when decision-ledger was switched on for this project.
> **Nobody has written this yet.** Everything below is a prompt, not a record.
> Do not treat an empty section as a statement that there is nothing to say.

Read this first. Keep it under 150 lines: it is the briefing, not the history.
Detail belongs in the numbered records under `decisions/`, `rejections/` and
`change-requests/`.

## What this is

_Not yet written._

## Current status

_Not yet written._

## Immediate next steps

_Not yet written._

## Open questions

_Not yet written._
"""


def create_ledger(root):
    """Create the ledger directories and a placeholder briefing.

    Returns the list of paths created, relative to the project, or [] if
    everything already existed. Never touches a file that is already there
    (ADR-0008).

    The placeholder is written because git does not track empty directories:
    without a file in it, the whole opt-in is invisible to `git status`, there
    is nothing to commit, and the user is left exactly where they started --
    unable to tell a working install from a broken one.
    """
    root = Path(root).resolve()
    made = []
    # DEFAULTS, not path_for(): a project with a `.ledger.json` is already
    # opted in, so there is no config to respect here and nothing to map onto.
    for key in ("decisions", "rejections", "change_requests"):
        d = root / DEFAULTS[key]
        if not d.is_dir():
            d.mkdir(parents=True, exist_ok=True)
            made.append(DEFAULTS[key] + "/")
    briefing = root / DEFAULTS["briefing"]
    if not briefing.exists():
        _write_atomic(briefing, STUB_BRIEFING.format(date=today()))
        made.append(DEFAULTS["briefing"])
    return made


def emit_context(event, text, extra=None):
    """Emit additionalContext in the shape Claude Code actually reads.

    The docs are explicit that additionalContext must sit inside
    hookSpecificOutput; placed at the top level it is silently ignored.
    """
    payload = {
        "hookSpecificOutput": {
            "hookEventName": event,
            "additionalContext": text,
        }
    }
    if extra:
        payload["hookSpecificOutput"].update(extra)
    print(json.dumps(payload))


def guard(fn):
    """Run a hook body so that no failure can ever break the session.

    One exception is not swallowed quietly. A `LedgerPathError` means the
    ledger would have written outside the project, and a user whose records
    are landing somewhere they did not choose has to be told -- staying
    silent here would be the same class of defect as the one that raised it.
    The session still continues: this reports, it does not block.
    """
    try:
        fn()
    except LedgerPathError as exc:
        try:
            print(json.dumps({"systemMessage": (
                "decision-ledger stopped: " + str(exc))}))
        except Exception:
            pass
        print(f"decision-ledger: {exc}", file=sys.stderr)
    except Exception:
        if os.environ.get("LEDGER_DEBUG"):
            import traceback
            traceback.print_exc(file=sys.stderr)
    sys.exit(0)
