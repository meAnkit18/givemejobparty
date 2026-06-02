#!/usr/bin/env python3
"""gen_report.py — generate daily / weekly / monthly markdown reports from data/ (stdlib only).

Computes funnel metrics (applications submitted, response/interview/offer rates, best portals)
over a window and writes a markdown file into reports/.

Usage:
  python3 bin/gen_report.py daily
  python3 bin/gen_report.py weekly
  python3 bin/gen_report.py monthly
"""
import os
import sys
import datetime
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bin"))
import state  # noqa: E402

WINDOWS = {"daily": 1, "weekly": 7, "monthly": 30}


def _parse(ts):
    try:
        return datetime.datetime.fromisoformat(ts)
    except (ValueError, TypeError):
        return None


def main(argv):
    period = argv[0] if argv else "daily"
    days = WINDOWS.get(period, 1)
    cutoff = datetime.datetime.now() - datetime.timedelta(days=days)

    apps = state.load("applications", {}).get("applications", [])
    events = state.load("events", {}).get("events", [])

    def in_window(rec):
        ts = _parse(rec.get("created_at") or rec.get("submitted_at"))
        return ts is None or ts >= cutoff

    apps_w = [a for a in apps if in_window(a)]
    ev_w = [e for e in events if in_window(e)]
    submitted = [a for a in apps_w if a.get("status") == "submitted"]
    n_sub = len(submitted)

    def n_ev(kind):
        return sum(1 for e in ev_w if e.get("type") == kind)

    interviews, offers, rejections = n_ev("interview"), n_ev("offer"), n_ev("rejection")
    responses = interviews + offers + rejections

    def pct(a, b):
        return f"{100*a/b:.0f}%" if b else "—"

    portals = Counter(a.get("portal", "?") for a in submitted)
    best = portals.most_common(5)

    now = datetime.datetime.now()
    lines = [
        f"# {period.capitalize()} Report — {now:%Y-%m-%d %H:%M}",
        "",
        f"_Window: last {days} day(s)_",
        "",
        "## Funnel",
        f"- Applications submitted: **{n_sub}**",
        f"- Responses received: **{responses}**  (response rate {pct(responses, n_sub)})",
        f"- Interviews: **{interviews}**  (interview rate {pct(interviews, n_sub)})",
        f"- Offers: **{offers}**  (offer rate {pct(offers, n_sub)})",
        f"- Rejections: **{rejections}**",
        "",
        "## Top portals",
    ]
    lines += [f"- {p}: {c} submitted" for p, c in best] or ["- (none)"]
    lines += ["", "## Recent applications"]
    for a in sorted(submitted, key=lambda x: x.get("created_at", ""), reverse=True)[:15]:
        lines.append(f"- {a.get('created_at','')[:16]} — {a.get('company','?')} / "
                     f"{a.get('role','?')} ({a.get('portal','?')})")
    if not submitted:
        lines.append("- (none in window)")

    os.makedirs(os.path.join(ROOT, "reports"), exist_ok=True)
    fname = f"{period}-{now:%Y%m%d-%H%M%S}.md"
    path = os.path.join(ROOT, "reports", fname)
    with open(path, "w") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {os.path.relpath(path, ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
