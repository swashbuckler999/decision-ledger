"""Ask GitHub, at most every four hours, whether a newer release exists.

This is the one place in the plugin that touches the network, and it reverses
a decision that was recorded the other way round (ADR-0055 declared an empty
host list; ADR-0060 supersedes it). Everything about it is shaped by that:

- **It sends a plain GET and nothing else.** No project path, no repository
  name, no identifiers, no telemetry, no token. GitHub learns that somebody
  at an IP address asked a public endpoint what the latest release is. That
  is the whole exchange, and the README states it so nobody has to read this
  file to find out.
- **It never blocks a session.** Two-second timeout, every failure silent,
  and the attempt is stamped whether it succeeded or not -- a machine with no
  network must not pay two seconds at the start of every session.
- **It reports from the cache, never from the live call.** The caller reads
  what was last learned; this module's job is only to keep that fresh.
- **It reports, and nothing else.** The plugin cannot upgrade itself and does
  not try (ADR-0040): it prints two commands and leaves them to the user.
- **It can be switched off.** `LEDGER_NO_UPDATE_CHECK=1`, and nothing is
  sent. A plugin that adds a network call to a product whose promise was
  that it had none owes the user the off switch.

`check_version.py` is unchanged and still makes no request: it answers "is a
newer version already on this disk". This answers "has one been published",
which cannot be known from local directories at all.
"""

import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _ledger as L  # noqa: E402
import check_version  # noqa: E402

CHECK_INTERVAL_HOURS = 4
TIMEOUT_SECONDS = 2

# The declared host, and the only one. It must stay in step with
# `network.hosts` in .claude-plugin/plugin.json; a test pins the pair.
API_HOST = "api.github.com"
LATEST_RELEASE_URL = (
    f"https://{API_HOST}/repos/swashbuckler999/decision-ledger/releases/latest")

CACHE_NAME = "remote-release.json"


def _cache_path():
    data = os.environ.get("CLAUDE_PLUGIN_DATA")
    return Path(data) / CACHE_NAME if data else None


def read_cache():
    """What was last learned, or {}. Never raises."""
    path = _cache_path()
    if path is None:
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _write_cache(cache):
    path = _cache_path()
    if path is None:
        return
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(cache), encoding="utf-8")
    except OSError:
        pass  # a cache that cannot be written only costs another request


def is_stale(cache, now=None):
    """Has it been more than the interval since the last attempt?

    Claude Code fires hooks on events, not on a clock, so "every four hours"
    can only mean "at the first session start more than four hours after the
    last attempt". A machine left idle for a week checks nothing, which is
    the honest reading and costs nothing: there was no session to tell.
    """
    now = time.time() if now is None else now
    try:
        last = float(cache.get("checked_at") or 0)
    except (TypeError, ValueError):
        last = 0
    return (now - last) >= CHECK_INTERVAL_HOURS * 3600


def _fetch(etag):
    """(tag, etag, ok). Returns (None, etag, True) for 304 Not Modified."""
    import urllib.error
    import urllib.request

    headers = {
        "Accept": "application/vnd.github+json",
        # No version, no path, no machine name: a constant string, so the
        # request carries nothing about this user or this project.
        "User-Agent": "decision-ledger-update-check",
    }
    if etag:
        headers["If-None-Match"] = etag
    req = urllib.request.Request(LATEST_RELEASE_URL, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS) as resp:
            body = resp.read(65536)
            tag = json.loads(body.decode("utf-8")).get("tag_name")
            return (str(tag).strip() or None if tag else None,
                    resp.headers.get("ETag") or etag, True)
    except urllib.error.HTTPError as exc:
        if exc.code == 304:
            return None, etag, True  # unchanged: honour it, keep what we have
        return None, etag, False
    except Exception:
        return None, etag, False


def refresh(force=False):
    """Update the cache if it is stale. Returns the cache either way.

    Called from the session-start path, so it must not raise and must not be
    slow. The attempt is stamped before anything can go wrong with the
    result, so an unreachable network costs one two-second wait every four
    hours rather than one at every session start.
    """
    cache = read_cache()
    if os.environ.get("LEDGER_NO_UPDATE_CHECK") == "1":
        return cache
    if not force and not is_stale(cache):
        return cache

    tag, etag, ok = _fetch(cache.get("etag"))
    cache["checked_at"] = time.time()
    if ok:
        cache["etag"] = etag
        if tag:
            cache["latest"] = tag
    _write_cache(cache)
    return cache


def latest_known(cache=None):
    """The newest published version this machine has heard of, or None."""
    cache = read_cache() if cache is None else cache
    tag = str(cache.get("latest") or "").lstrip("vV").strip()
    return tag or None


def newer_than_installed(cache=None, root=None):
    """The published version, if it is ahead of the one running. Else None."""
    latest = latest_known(cache)
    current = check_version.installed_version(root)
    a, b = check_version.parse(latest), check_version.parse(current)
    if not a or not b or a <= b:
        return None
    return latest


def main():
    L.use_utf8_stdout()
    cache = refresh(force="--force" in sys.argv)
    current = check_version.installed_version()
    latest = latest_known(cache)
    print(f"installed : {current or '(unknown)'}")
    print(f"published : {latest or '(not known yet)'}")
    if cache.get("checked_at"):
        print("checked   : " + time.strftime(
            "%Y-%m-%d %H:%M:%S", time.localtime(float(cache["checked_at"]))))
    if os.environ.get("LEDGER_NO_UPDATE_CHECK") == "1":
        print("\nThe update check is switched off (LEDGER_NO_UPDATE_CHECK=1).")
    if newer_than_installed(cache):
        print("\nTo upgrade:")
        print(check_version.UPDATE_HINT)
        print(f"\nWhat changed: {check_version.RELEASES_URL}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
