---
name: onboarding
description: First-run conversational onboarding for the job workspace — collects profile, preferences, resume, and connects job portals. Use when config/onboarding.state.json is incomplete or the user asks to set up / redo onboarding.
---

# Onboarding

Collect everything the workspace needs **through conversation** — the user must never edit files.
Work in short batches of questions; confirm as you go. Persist after each section so progress is
never lost.

## Steps

1. **Detect what's missing.** Read `config/onboarding.state.json`. Skip sections already `true`.

2. **Personal information** → write to `config/profile.json`: full name, email, phone, country,
   state, city, current location, work authorization. (Default email to the user's known address if
   they confirm.) Set `steps.personal_information=true`.

3. **Professional information**: current role, years of experience, previous experience (as
   `experience: [{role, company, dates, bullets[]}]`), skills, technologies, certifications,
   achievements, portfolio, GitHub, LinkedIn.

4. **Education**: `education: [{degree, university, graduation_year, gpa?}]`.

5. **Job preferences** → `config/preferences.json`: desired roles, seniority, industries, remote /
   hybrid / onsite, preferred countries & cities, salary expectation, employment type.

6. **Application preferences**: `max_applications_per_day` (e.g. 10/25/50/unlimited→a high number),
   `application_strategy` (`highest_match_only` | `balanced` | `aggressive`), `min_score_to_apply`,
   `enabled_portals`.

7. **Resume collection.** Accept a PDF/DOCX/LaTeX upload or build one from the answers. If a file is
   provided, extract structured fields (use `pdftotext` if available, else read it via BrowserOS or
   ask). Merge into `config/profile.json`. Optionally generate a baseline PDF with
   `python3 bin/build_resume.py` to confirm the template works. Set `resume_collected=true`.

8. **Portal accounts.** For each portal in `enabled_portals`, read `job_portals/<id>.md`:
   - `bin/browser.sh nav <login_url>`; check `login_check` first — **if already logged in, skip**.
   - If not, guide the user to sign up / log in *in the BrowserOS window*, then confirm the
     `login_check` passes. Add the id to `steps.portals_connected`.

9. **Gmail (optional)** and **Overleaf (optional)**: open, ask the user to log in, verify, mark the
   flags. Explain Gmail enables tracking application replies; Overleaf is an alternative resume
   compiler (local `pdflatex` is the default).

10. **Finish.** When all required sections are done, set `onboarding.state.json` `completed=true`,
    summarize the captured profile in one short message, start the dashboard, and tell the user they
    can now say *"apply for jobs"*.

Use `python3 bin/state.py` only for `data/` files; write `config/*.json` directly (they are
plain config, not memory). Always validate JSON you write.
