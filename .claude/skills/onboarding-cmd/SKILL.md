---
name: onboarding
description: Run (or re-run) the onboarding flow — collect profile, preferences, resume, and connect job portals. Use when the user types /onboarding, wants to update their profile, or onboarding.state.json is incomplete.
---

# /onboarding

Start or resume the onboarding wizard. Safe to run again — already-completed steps are skipped unless the user wants to redo them.

## Steps

1. Read `config/onboarding.state.json`. Tell the user which steps are done (✓) and which remain.
2. Ask: *"Want to redo any completed steps, or continue from where we left off?"*
3. Work through each incomplete step in order (skip confirmed-done ones):

   | Step | Collects | Writes to |
   |------|----------|-----------|
   | Personal info | name, email, phone, country, state, city, work auth | `config/profile.json` |
   | Professional info | role, years exp, experience history, skills, tech, certs, achievements, portfolio, GitHub, LinkedIn | `config/profile.json` |
   | Education | degree, university, grad year, GPA | `config/profile.json` |
   | Job preferences | desired roles, seniority, industries, remote/hybrid/onsite, cities, salary, employment type | `config/preferences.json` |
   | Application preferences | max apps/day, strategy (`balanced`/`aggressive`/`highest_match_only`), min score | `config/preferences.json` |
   | Resume | upload PDF/DOCX/LaTeX or build from answers; extract structured fields; compile test PDF | `config/profile.json` + `resumes/` |
   | Portals | for each selected portal: open login URL via BrowserOS, verify session | `onboarding.state.json` |
   | Gmail _(optional)_ | login, verify | `onboarding.state.json` |
   | Overleaf _(optional)_ | login, verify | `onboarding.state.json` |

4. After each section, flip its flag in `config/onboarding.state.json` (`true`).
5. When all required steps are done, set `completed: true`.
6. Compile a baseline resume: `python3 bin/build_resume.py` — confirm the PDF is produced.
7. Start the dashboard: `nohup python3 bin/dashboard_server.py >logs/dashboard.log 2>&1 &`
8. Finish with: *"Onboarding complete ✓ — say `/apply` to start your job search."*

**Reference schemas:** `config/profile.example.json` and `config/preferences.example.json`.
Never ask the user to edit JSON directly — collect everything through conversation.
