#!/usr/bin/env python3
"""build_cover_letter.py — render a tailored cover letter to PDF via pdflatex (stdlib only).

Fills templates/cover_letter.tex.tpl from config/profile.json + the job. The body can be
supplied with --body (the agent writes a personalized letter) or a competent default is
generated. Dedupes: if an identical (company, role, body) letter already exists it is reused
instead of regenerated. Metadata is appended to data/cover_letters.json.

Usage:
  python3 bin/build_cover_letter.py --job '{"company":"Acme","role":"Backend Engineer"}' \
      --body "Dear Hiring Manager, ..."
"""
import json
import os
import re
import shutil
import subprocess
import sys
import hashlib
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bin"))
import state  # noqa: E402
from build_resume import tex_escape, slug  # reuse helpers

TPL = os.path.join(ROOT, "templates", "cover_letter.tex.tpl")
OUT = os.path.join(ROOT, "cover_letters")


def default_body(profile, job):
    role = job.get("role") or job.get("title") or "this role"
    company = job.get("company") or "your company"
    skills = ", ".join((profile.get("skills", []) + profile.get("technologies", []))[:5])
    return (
        "Dear Hiring Manager,\n\n"
        f"I am excited to apply for the {role} position at {company}. As a "
        f"{profile.get('current_role', 'professional')} with {profile.get('years_of_experience', 'several')} "
        f"years of experience, I bring strong skills in {skills or 'the required areas'} and a track "
        "record of delivering results.\n\n"
        f"I am confident my background aligns well with what {company} is looking for, and I would "
        "welcome the opportunity to contribute. Thank you for your consideration.\n\n"
        f"Sincerely,\n{profile.get('full_name', '')}"
    )


def body_to_tex(body):
    paras = [p.strip() for p in re.split(r"\n\s*\n", body.strip()) if p.strip()]
    return "\n\n".join(tex_escape(p).replace("\n", r"\\") for p in paras)


def compile_pdf(tex, base):
    os.makedirs(OUT, exist_ok=True)
    tex_path = os.path.join(OUT, base + ".tex")
    with open(tex_path, "w") as f:
        f.write(tex)
    if not shutil.which("pdflatex"):
        return tex_path, None, "pdflatex not installed"
    err = None
    for _ in range(2):
        p = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
             "-output-directory", OUT, tex_path],
            capture_output=True, text=True)
        if p.returncode != 0:
            err = p.stdout[-1500:]
    for ext in (".aux", ".log", ".out"):
        aux = os.path.join(OUT, base + ext)
        if os.path.exists(aux):
            os.remove(aux)
    pdf = os.path.join(OUT, base + ".pdf")
    return tex_path, (pdf if os.path.exists(pdf) else None), err


def main(argv):
    profile = state.load(os.path.join(ROOT, "config", "profile.json"), {})
    job = json.loads(argv[argv.index("--job") + 1]) if "--job" in argv else {}
    body = argv[argv.index("--body") + 1] if "--body" in argv else default_body(profile, job)

    digest = hashlib.sha1(
        (str(job.get("company")) + str(job.get("role")) + body).encode()).hexdigest()[:10]

    # dedupe
    existing = state.load("cover_letters", {}).get("cover_letters", [])
    for cl in existing:
        if cl.get("digest") == digest and cl.get("pdf"):
            print(json.dumps({"ok": True, "reused": True, **cl}, indent=2))
            return 0

    with open(TPL) as f:
        tpl = f.read()
    tokens = {
        "NAME": tex_escape(profile.get("full_name", "")),
        "CONTACT": " $\\cdot$ ".join(filter(None, [
            tex_escape(profile.get("email", "")), tex_escape(profile.get("phone", ""))])) or "",
        "DATE": tex_escape(datetime.date.today().strftime("%B %d, %Y")),
        "COMPANY": tex_escape(job.get("company", "")),
        "BODY": body_to_tex(body),
    }
    for k, v in tokens.items():
        tpl = tpl.replace("{{%s}}" % k, v)

    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    base = "cover-%s-%s-%s" % (slug(job.get("company", "general")),
                               slug(job.get("role", "letter")), ts)
    tex_path, pdf, err = compile_pdf(tpl, base)

    meta = {
        "id": base, "digest": digest, "company": job.get("company"),
        "role": job.get("role") or job.get("title"), "job_id": job.get("id"),
        "tex": os.path.relpath(tex_path, ROOT),
        "pdf": os.path.relpath(pdf, ROOT) if pdf else None,
        "created_at": datetime.datetime.now().isoformat(timespec="seconds"),
    }
    state.append("cover_letters", "cover_letters", meta)
    print(json.dumps({"ok": pdf is not None, "reused": False, **meta, "error": err}, indent=2))
    return 0 if pdf else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
