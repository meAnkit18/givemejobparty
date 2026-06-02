---
name: resume-engine
description: Generate a tailored resume PDF for a specific job by compiling a LaTeX template locally with pdflatex. Use before submitting an application or when the user asks for a resume.
---

# Resume Engine

Produce a job‑tailored resume PDF from `config/profile.json` and `templates/resume.tex.tpl`.

## Steps

1. Build for a job: `python3 bin/build_resume.py --job '<job-json>'` (or `--job-id <id>` to pull from
   `data/jobs.json`, or no args for a generic resume).
   - Skills mentioned in the job description are surfaced first; the summary is targeted to the role.
   - Output: `resumes/resume-<company>-<role>-<ts>.pdf` (+ `.tex`), metadata appended to
     `data/resumes.json`.

2. Check the JSON result: `ok:true` means the PDF compiled. If `ok:false`, read the `error`
   (truncated pdflatex log) — usually an unescaped character or a missing LaTeX package. The script
   already escapes user content; if a package is missing, simplify `templates/resume.tex.tpl`.

3. For deeper tailoring (reordering bullets, emphasizing achievements for this role), edit the
   profile's `summary`/experience emphasis or extend the template — keep `{{TOKEN}}` placeholders.

4. Optional Overleaf path (only if the user connected it): upload/compile there via BrowserOS and
   download the PDF into `resumes/`. Local `pdflatex` is the default and needs no login.

Pass the produced PDF path to the **application-engine** for upload.
