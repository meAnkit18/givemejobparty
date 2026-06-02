---
name: application-engine
description: Submit a job application end-to-end via BrowserOS — open the posting, fill the form, upload resume + cover letter, submit, and record the outcome. Use for each selected job in an apply run.
---

# Application Engine

Submit one application and record it. **Full‑auto**: submit without per‑application confirmation, up
to the daily cap. Never apply to the same posting twice.

## Steps

1. **Dedupe gate**: `python3 bin/state.py applied <portal> <url>` — if it exits 0 (prints `yes`),
   **skip** this job.

2. **Prereqs**: have the tailored resume PDF (resume-engine) and cover letter (cover-letter-engine)
   ready. Confirm you're logged into the portal (`login_check` from `job_portals/<id>.md`).

3. **Open & fill**: `bin/browser.sh nav <job_url>`, click Apply, then `bin/browser.sh snap` to see
   fields. Follow the portal's `Apply flow`. Map fields from `config/profile.json`:
   - text → `fill`, dropdowns → `select`, checkboxes/radios → `click`, files → `upload <id> <path>`.
   - Upload the resume; attach the cover letter (file `upload`, or paste the body into a text field).
   - Answer screening questions truthfully from the profile. If a required answer is unknown and not
     inferable, ask the user that one question, then continue.
   - On CAPTCHA / 2FA: pause, ask the user to solve it in the BrowserOS window, then resume.

4. **Submit** (full‑auto): click the final submit button. Then
   `bin/browser.sh ss --path logs/applied-<portal>-<id>.png` to capture the confirmation.

5. **Record** every attempt:
   ```
   python3 bin/state.py append applications applications '{
     "portal":"<id>","url":"<job_url>","company":"...","role":"...",
     "status":"submitted",            // or "failed"
     "resume":"resumes/...pdf","cover_letter":"cover_letters/...pdf",
     "screenshot":"logs/applied-...png","submitted_at":"<iso>"}'
   ```
   Also upsert the company into `data/companies.json`. Then
   `python3 bin/state.py checkpoint current_task="applying" current_portal="<id>"`.

6. If submission fails (form error, posting closed), record `status:"failed"` with a short `note`,
   screenshot the error, and move on — don't retry endlessly.

Keep `run-state.json` current throughout so the dashboard shows live activity.
