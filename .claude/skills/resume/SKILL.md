---
name: resume
description: Build or update your resume — generate a fresh PDF, preview the content, or update profile information. Use when the user wants to see, regenerate, or tweak their resume.
---

# /resume [role or company]

Build a tailored resume PDF on demand.

## Steps

1. Parse optional target from the user's message (e.g. `/resume startup CTO`).
2. If `config/profile.json` is missing, redirect to onboarding.
3. Build: `python3 bin/build_resume.py` (no args = generic) or
   `python3 bin/build_resume.py --job '{"role":"...","company":"...","description":""}'` if a target was given.
4. If `ok:true`: confirm the PDF was created and show its path (`resumes/<file>.pdf`).
5. If `ok:false`: show the pdflatex error and suggest a fix (usually a LaTeX special char in the profile).
6. Offer: *"Want me to update a specific section, or is this good to use?"*
