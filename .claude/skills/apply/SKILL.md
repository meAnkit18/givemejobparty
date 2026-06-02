---
name: apply
description: Run the full autonomous job application loop — search → score → resume → cover letter → submit. Accepts an optional role hint, e.g. /apply backend, /apply senior frontend. Use when the user wants to apply for jobs.
---

# /apply [role]

Run the complete autonomous job-acquisition loop.

## Steps

1. Parse the optional role hint from the user's message (e.g. `/apply backend` → add "backend" to keywords).
2. Confirm BrowserOS is up: `bash bin/bootstrap-browseros.sh --quiet`.
3. Check daily cap: count today's `status:submitted` records in `data/applications.json`; if at or above `preferences.max_applications_per_day`, tell the user and stop.
4. **Search** (job-search skill): discover jobs on all enabled portals.
5. **Score** (job-scoring skill): `python3 bin/score_job.py --all`.
6. Tell the user: *"Found N jobs. Top match: Company — Role (score XX). Starting applications…"*
7. **Loop** over jobs sorted by score, skipping already-applied ones, up to today's cap:
   - Build tailored resume: `python3 bin/build_resume.py --job '<json>'`
   - Write + compile cover letter: `python3 bin/build_cover_letter.py --job '<json>' --body "<letter>"`
   - Submit (application-engine skill) — full auto, no per-job confirmation.
   - Checkpoint after each: `python3 bin/state.py checkpoint current_task="applying" current_portal="<p>"`.
8. When done: `python3 bin/gen_report.py daily` and give the user a one-line summary + dashboard link.
