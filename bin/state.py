#!/usr/bin/env python3
"""state.py — memory + session-recovery helpers for the workspace (stdlib only).

The "memory system" is a set of JSON files under data/. This module provides atomic
read/modify/write, dedupe, and checkpointing so that engines can record progress after
every unit of work and a crashed/restarted session can resume cleanly.

CLI usage (handy for shell scripts and skills):
  python3 bin/state.py get <file> [dotted.key]
  python3 bin/state.py upsert <file> <list_key> <match_key> <json_object>
  python3 bin/state.py append <file> <list_key> <json_object>
  python3 bin/state.py checkpoint <key=value> [<key=value> ...]
  python3 bin/state.py applied <portal> <url>        # exit 0 if already applied
  python3 bin/state.py summary                        # dashboard-style counts (JSON)
"""
import json
import os
import sys
import tempfile
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")


def _path(name):
    if not name.endswith(".json"):
        name += ".json"
    return name if os.path.isabs(name) else os.path.join(DATA, name)


def load(name, default=None):
    p = _path(name)
    if not os.path.exists(p):
        return {} if default is None else default
    try:
        with open(p) as f:
            return json.load(f)
    except (ValueError, OSError):
        return {} if default is None else default


def save(name, obj):
    """Atomic write (temp file + rename) so a crash never leaves half-written JSON."""
    p = _path(name)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=os.path.dirname(p), suffix=".tmp")
    try:
        with os.fdopen(fd, "w") as f:
            json.dump(obj, f, indent=2)
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.remove(tmp)
    return p


def _now():
    return datetime.datetime.now().isoformat(timespec="seconds")


def normalize_url(url):
    url = (url or "").strip().lower()
    for cut in ("?", "#"):
        if cut in url:
            url = url.split(cut, 1)[0]
    return url.rstrip("/")


def upsert(name, list_key, match_key, obj):
    """Insert obj into data[list_key], replacing any existing item whose match_key matches."""
    data = load(name, {})
    items = data.setdefault(list_key, [])
    mval = obj.get(match_key)
    if match_key == "url":
        mval = normalize_url(mval)
    for i, it in enumerate(items):
        cur = normalize_url(it.get(match_key)) if match_key == "url" else it.get(match_key)
        if cur == mval:
            it.update(obj)
            it["updated_at"] = _now()
            save(name, data)
            return "updated"
    obj.setdefault("created_at", _now())
    items.append(obj)
    save(name, data)
    return "inserted"


def append(name, list_key, obj):
    data = load(name, {})
    obj.setdefault("created_at", _now())
    data.setdefault(list_key, []).append(obj)
    save(name, data)


def already_applied(portal, url):
    apps = load("applications", {}).get("applications", [])
    nurl = normalize_url(url)
    for a in apps:
        if a.get("portal") == portal and normalize_url(a.get("url")) == nurl:
            return True
    return False


def checkpoint(**kw):
    """Update data/run-state.json with the current activity / recovery checkpoint."""
    st = load("run-state", {})
    st.update(kw)
    st["updated_at"] = _now()
    save("run-state", st)
    return st


def summary():
    apps = load("applications", {}).get("applications", [])
    events = load("events", {}).get("events", [])
    jobs = load("jobs", {}).get("jobs", [])

    def count_ev(kind):
        return sum(1 for e in events if e.get("type") == kind)

    submitted = sum(1 for a in apps if a.get("status") == "submitted")
    return {
        "jobs_found": len(jobs),
        "applications_submitted": submitted,
        "applications_attempted": len(apps),
        "interviews": count_ev("interview"),
        "rejections": count_ev("rejection"),
        "offers": count_ev("offer"),
    }


# --- tiny CLI --------------------------------------------------------------
def _main(argv):
    if not argv:
        print(__doc__)
        return 0
    cmd = argv[0]
    if cmd == "get":
        data = load(argv[1], {})
        if len(argv) > 2:
            for k in argv[2].split("."):
                data = (data or {}).get(k) if isinstance(data, dict) else None
        print(json.dumps(data, indent=2))
    elif cmd == "upsert":
        print(upsert(argv[1], argv[2], argv[3], json.loads(argv[4])))
    elif cmd == "append":
        append(argv[1], argv[2], json.loads(argv[3]))
        print("ok")
    elif cmd == "checkpoint":
        kw = dict(a.split("=", 1) for a in argv[1:])
        print(json.dumps(checkpoint(**kw), indent=2))
    elif cmd == "applied":
        ok = already_applied(argv[1], argv[2])
        print("yes" if ok else "no")
        return 0 if ok else 1
    elif cmd == "summary":
        print(json.dumps(summary(), indent=2))
    else:
        print(f"unknown command: {cmd}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(_main(sys.argv[1:]))
