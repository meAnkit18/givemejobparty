#!/usr/bin/env python3
"""score_job.py — deterministic 0-100 job match scoring (stdlib only).

Scores a job against the user's profile + preferences using a transparent weighted model.
Reads config/profile.json and config/preferences.json. A job can be passed as JSON (via
--job '<json>' or stdin), or with --all it (re)scores every job in data/jobs.json and writes
the scores back.

Weights (sum to 100):
  skill match 35 | experience 15 | salary 15 | location 15 | remote 10 | role/title 10

Usage:
  python3 bin/score_job.py --job '{"role":"Backend Engineer","description":"...","salary":"...","location":"Remote"}'
  echo '<job-json>' | python3 bin/score_job.py
  python3 bin/score_job.py --all          # rescore data/jobs.json in place
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bin"))
import state  # noqa: E402

WEIGHTS = {"skill": 35, "experience": 15, "salary": 15, "location": 15, "remote": 10, "title": 10}


def _tokens(text):
    return set(re.findall(r"[a-z0-9+#.]+", (text or "").lower()))


def _first_int(text):
    m = re.search(r"\d[\d,]*", str(text or ""))
    return int(m.group(0).replace(",", "")) if m else None


def score_job(job, profile, prefs):
    """Return (score:int, breakdown:dict). Pure function, no I/O."""
    bd = {}
    desc = " ".join(str(job.get(k, "")) for k in ("role", "title", "description", "company"))
    desc_tok = _tokens(desc)

    # --- skill match: fraction of profile skills/tech present in the description ---
    skills = [s.lower() for s in (profile.get("skills", []) + profile.get("technologies", []))]
    skills = [s for s in skills if s]
    if skills:
        hit = sum(1 for s in skills if _tokens(s) & desc_tok or s in desc.lower())
        bd["skill"] = WEIGHTS["skill"] * hit / len(skills)
    else:
        bd["skill"] = WEIGHTS["skill"] * 0.5  # unknown -> neutral

    # --- experience match ---
    yrs = _first_int(profile.get("years_of_experience"))
    req = _first_int(re.search(r"(\d+)\+?\s*(?:years|yrs)", desc.lower()).group(0)
                     if re.search(r"(\d+)\+?\s*(?:years|yrs)", desc.lower()) else "")
    if yrs is None or req is None:
        bd["experience"] = WEIGHTS["experience"] * 0.7
    elif yrs >= req:
        bd["experience"] = WEIGHTS["experience"]
    else:
        bd["experience"] = WEIGHTS["experience"] * max(0.0, yrs / req)

    # --- salary match ---
    want = _first_int(prefs.get("salary_expectation"))
    got = _first_int(job.get("salary"))
    if want is None or got is None:
        bd["salary"] = WEIGHTS["salary"] * 0.7
    elif got >= want:
        bd["salary"] = WEIGHTS["salary"]
    else:
        bd["salary"] = WEIGHTS["salary"] * max(0.0, got / want)

    # --- location match ---
    loc = (job.get("location") or "").lower()
    pref_locs = [c.lower() for c in (prefs.get("preferred_cities", []) +
                                     prefs.get("preferred_countries", []))]
    if not loc:
        bd["location"] = WEIGHTS["location"] * 0.6
    elif "remote" in loc or any(p and p in loc for p in pref_locs):
        bd["location"] = WEIGHTS["location"]
    else:
        bd["location"] = WEIGHTS["location"] * 0.3

    # --- remote compatibility ---
    remote_ok = bool(prefs.get("remote", True))
    is_remote = "remote" in loc or "remote" in desc.lower()
    bd["remote"] = WEIGHTS["remote"] if (is_remote and remote_ok) or (not is_remote) else WEIGHTS["remote"] * 0.4

    # --- title/role match against desired roles ---
    roles = [r.lower() for r in prefs.get("desired_roles", [])]
    title = (job.get("role") or job.get("title") or "").lower()
    if not roles:
        bd["title"] = WEIGHTS["title"] * 0.7
    elif any(r in title or (set(_tokens(r)) & _tokens(title)) for r in roles):
        bd["title"] = WEIGHTS["title"]
    else:
        bd["title"] = WEIGHTS["title"] * 0.3

    total = round(sum(bd.values()))
    total = max(0, min(100, total))
    return total, {k: round(v, 1) for k, v in bd.items()}


def main(argv):
    profile = state.load(os.path.join(ROOT, "config", "profile.json"), {})
    prefs = state.load(os.path.join(ROOT, "config", "preferences.json"), {})

    if "--all" in argv:
        data = state.load("jobs", {})
        jobs = data.get("jobs", [])
        for j in jobs:
            j["score"], j["score_breakdown"] = score_job(j, profile, prefs)
        state.save("jobs", data)
        print(json.dumps({"rescored": len(jobs)}, indent=2))
        return 0

    if "--job" in argv:
        job = json.loads(argv[argv.index("--job") + 1])
    else:
        raw = sys.stdin.read().strip()
        if not raw:
            print(__doc__)
            return 1
        job = json.loads(raw)

    total, bd = score_job(job, profile, prefs)
    print(json.dumps({"score": total, "breakdown": bd}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
