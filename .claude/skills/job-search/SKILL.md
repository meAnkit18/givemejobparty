---
name: job-search
description: Discover and normalize job postings across the configured portals using BrowserOS, storing them in data/jobs.json. Use when the user wants to find/search for jobs or as the first step of an apply run.
---

# Job Search

Search every enabled portal and collect normalized opportunities into `data/jobs.json`.

## Steps

1. Read `config/preferences.json` for keywords (`desired_roles`), locations, remote pref, and
   `enabled_portals`. Read each `job_portals/<id>.md` for its `search URL pattern` and how to read
   result cards.

2. Checkpoint: `python3 bin/state.py checkpoint current_task="searching" current_portal="<id>"`.

3. For each enabled portal:
   - Build the search URL from the pattern (substitute keywords/location/remote). Ensure you're
     logged in first (`login_check`); if not, defer to onboarding / ask the user.
   - `bin/browser.sh nav <search_url>`, then `bin/browser.sh snap` / `text` to read results. Scroll
     or paginate to gather a reasonable batch (respect rate limits; don't hammer).
   - For each card, extract: `company, role, description (snippet ok), salary, location, portal, url`.
     Generate a stable `id` (e.g. `<portal>-<jobid-from-url>`).
   - Upsert (dedupe by url):
     `python3 bin/state.py upsert jobs jobs url '{"id":"...","company":"...","role":"...","description":"...","salary":"...","location":"...","portal":"<id>","url":"..."}'`

4. When done, hand off to **job-scoring** (`python3 bin/score_job.py --all`) and report how many new
   jobs were found.

Tip: capturing a richer `description` (open the posting and `bin/browser.sh text`) improves scoring
and resume tailoring, but is optional for the first pass.
