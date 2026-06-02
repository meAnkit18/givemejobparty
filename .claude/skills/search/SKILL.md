---
name: search
description: Search job portals and score the results without submitting any applications. Use when the user wants to browse or review opportunities before applying.
---

# /search [role or keywords]

Discover and rank jobs — no applications submitted.

## Steps

1. Parse optional keywords from the user's message (e.g. `/search machine learning`).
2. Ensure BrowserOS is up: `bash bin/bootstrap-browseros.sh --quiet`.
3. Run the job-search skill for all enabled portals, adding any user keywords to `desired_roles`.
4. Score everything: `python3 bin/score_job.py --all`.
5. Show the user the **top 10** results as a table: score, role, company, location, portal.
6. Offer next steps: *"Say `/apply` to start submitting, or name a specific company/role."*
