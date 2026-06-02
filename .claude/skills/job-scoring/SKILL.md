---
name: job-scoring
description: Score discovered jobs 0-100 against the user's profile and preferences to prioritize applications. Use after job-search or whenever jobs need (re)ranking.
---

# Job Scoring

Assign each job a transparent 0–100 match score so the highest‑fit roles are applied to first.

## Steps

1. Ensure `config/profile.json` and `config/preferences.json` exist (run onboarding otherwise).

2. Score all jobs in place: `python3 bin/score_job.py --all`. This writes `score` and a
   `score_breakdown` (skill / experience / salary / location / remote / title) onto every job in
   `data/jobs.json`.

3. To score a single ad‑hoc job: `python3 bin/score_job.py --job '<job-json>'`.

4. Rank by `score` descending. Selection for applying is driven by `preferences`:
   - `min_score_to_apply` — the floor.
   - `application_strategy`: `highest_match_only` (top of the list only), `balanced` (everything ≥
     floor), `aggressive` (you may lower the effective floor by ~10).

The model weights (sum 100): skill 35, experience 15, salary 15, location 15, remote 10, title 10.
If you change weights, edit `bin/score_job.py` (`WEIGHTS`). Keep scoring deterministic so the
dashboard and reports stay explainable.
