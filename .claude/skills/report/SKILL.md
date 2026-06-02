---
name: report
description: Generate and display a job-search performance report. Accepts optional period: /report daily (default), /report weekly, /report monthly.
---

# /report [daily|weekly|monthly]

Generate a performance report for the given period (default: daily).

## Steps

1. Parse the period from the user's message — default to `daily` if not specified.
2. Run: `python3 bin/gen_report.py <period>` — writes to `reports/`.
3. Read the generated file and print it in full (it's short markdown).
4. Offer to generate another period if the user might want it.
