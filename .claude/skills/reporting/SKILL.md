---
name: reporting
description: Generate daily/weekly/monthly job-search reports and surface funnel metrics. Use after an apply batch or when the user asks how the search is going.
---

# Reporting

Summarize the funnel from `data/` into a markdown report and a one‑line chat update.

## Steps

1. Generate: `python3 bin/gen_report.py daily` (or `weekly` / `monthly`). Writes
   `reports/<period>-<ts>.md` with: applications submitted, response/interview/offer rates, top
   portals, and recent applications.

2. For a quick live snapshot without writing a file: `python3 bin/state.py summary`.

3. Tell the user a concise highlight (e.g. *"12 submitted today, 2 interview requests; LinkedIn is
   your best channel"*) and link the dashboard <http://127.0.0.1:8765/dashboard/>.

Metrics come straight from `data/applications.json` and `data/events.json` — to improve report
accuracy, make sure interview/rejection/offer outcomes get appended to `events.json`
(`python3 bin/state.py append events events '{"type":"interview","company":"...","date":"..."}'`)
as they're discovered (e.g. while checking Gmail, if connected).
