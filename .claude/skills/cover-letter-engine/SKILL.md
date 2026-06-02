---
name: cover-letter-engine
description: Generate a personalized cover letter PDF for a specific job via pdflatex, with dedupe to avoid regenerating identical letters. Use before submitting an application that needs a cover letter.
---

# Cover Letter Engine

Produce a personalized cover letter PDF from `config/profile.json`, the job, and
`templates/cover_letter.tex.tpl`.

## Steps

1. **Write the letter body yourself** — a genuinely personalized 3–4 paragraph letter that references
   the specific company, role, and 1–2 of the user's most relevant achievements. Don't rely on the
   generic default.

2. Compile: `python3 bin/build_cover_letter.py --job '<job-json>' --body "<your letter>"`.
   - Output: `cover_letters/cover-<company>-<role>-<ts>.pdf` (+ `.tex`), metadata in
     `data/cover_letters.json`.
   - **Dedupe**: identical (company, role, body) returns the existing PDF (`reused:true`) — no waste.

3. If `ok:false`, inspect `error` (pdflatex log). The script escapes content and converts blank lines
   to paragraphs; keep the body as plain text with blank‑line‑separated paragraphs.

Pass the PDF path to the **application-engine**. Some portals (e.g. Wellfound) take the letter as a
text field instead of a file — in that case paste the body text directly rather than uploading.
