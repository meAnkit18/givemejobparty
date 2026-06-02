#!/usr/bin/env python3
"""build_resume.py — render a tailored resume to PDF via pdflatex (stdlib only).

Fills templates/resume.tex.tpl from config/profile.json, optionally tailored to a job
(matching skills are surfaced first and an objective line is targeted), compiles it with
pdflatex, and saves a versioned PDF + .tex under resumes/. Metadata is appended to
data/resumes.json so the dashboard can list generated resumes.

Templates use {{TOKEN}} placeholders (not str.format) to avoid clashing with LaTeX braces.

Usage:
  python3 bin/build_resume.py                                  # generic resume
  python3 bin/build_resume.py --job '{"company":"Acme","role":"Backend Engineer","description":"..."}'
  python3 bin/build_resume.py --job-id <jobs.json id>
"""
import json
import os
import re
import shutil
import subprocess
import sys
import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "bin"))
import state  # noqa: E402

TPL = os.path.join(ROOT, "templates", "resume.tex.tpl")
OUT = os.path.join(ROOT, "resumes")


def tex_escape(s):
    s = "" if s is None else str(s)
    repl = {
        "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
        "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(repl.get(c, c) for c in s)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", (s or "").lower()).strip("-") or "x"


def _tokens(t):
    return set(re.findall(r"[a-z0-9+#.]+", (t or "").lower()))


def order_skills(skills, job):
    """Put skills mentioned in the job description first (tailoring)."""
    desc = " ".join(str(job.get(k, "")) for k in ("role", "title", "description")).lower()
    dtok = _tokens(desc)
    matched = [s for s in skills if s and (_tokens(s) & dtok or s.lower() in desc)]
    rest = [s for s in skills if s not in matched]
    return matched + rest


def build_sections(profile, job):
    skills = profile.get("skills", []) + profile.get("technologies", [])
    skills = order_skills([s for s in skills if s], job)
    skills_tex = ", ".join(tex_escape(s) for s in skills) or "—"

    # experience: list of {role, company, dates, bullets:[...]}
    exp_tex = []
    for e in profile.get("experience", []):
        head = r"\textbf{%s}, %s \hfill %s\\" % (
            tex_escape(e.get("role", "")), tex_escape(e.get("company", "")),
            tex_escape(e.get("dates", "")))
        bullets = e.get("bullets", []) or ([e.get("summary")] if e.get("summary") else [])
        items = "".join(r"\item %s" % tex_escape(b) for b in bullets if b)
        block = head + (r"\begin{itemize}[leftmargin=1.2em,nosep]%s\end{itemize}" % items if items else "")
        exp_tex.append(block)
    exp_tex = "\n\\smallskip\n".join(exp_tex) or "—"

    # education
    edu_tex = []
    for ed in profile.get("education", []):
        edu_tex.append(r"\textbf{%s}, %s \hfill %s\\" % (
            tex_escape(ed.get("degree", "")), tex_escape(ed.get("university", "")),
            tex_escape(ed.get("graduation_year", ""))))
    edu_tex = "\n".join(edu_tex) or "—"

    target = job.get("role") or job.get("title") or profile.get("current_role", "")
    objective = profile.get("summary") or ""
    if target and job:
        objective = (objective + " ").strip() + " Targeting %s roles." % tex_escape(target)
    elif not objective:
        objective = "Experienced %s." % tex_escape(profile.get("current_role", "professional"))

    contact = " $\\cdot$ ".join(filter(None, [
        tex_escape(profile.get("email", "")),
        tex_escape(profile.get("phone", "")),
        tex_escape(profile.get("current_location") or profile.get("city", "")),
        tex_escape(profile.get("linkedin", "")),
        tex_escape(profile.get("github", "")),
    ]))

    return {
        "NAME": tex_escape(profile.get("full_name", "Your Name")),
        "CONTACT": contact or "—",
        "OBJECTIVE": objective,
        "SKILLS": skills_tex,
        "EXPERIENCE": exp_tex,
        "EDUCATION": edu_tex,
    }


def render(tokens):
    with open(TPL) as f:
        tpl = f.read()
    for k, v in tokens.items():
        tpl = tpl.replace("{{%s}}" % k, v)
    return tpl


def compile_pdf(tex, base):
    os.makedirs(OUT, exist_ok=True)
    tex_path = os.path.join(OUT, base + ".tex")
    with open(tex_path, "w") as f:
        f.write(tex)
    if not shutil.which("pdflatex"):
        return tex_path, None, "pdflatex not installed"
    err = None
    for _ in range(2):  # run twice for layout stability
        p = subprocess.run(
            ["pdflatex", "-interaction=nonstopmode", "-halt-on-error",
             "-output-directory", OUT, tex_path],
            capture_output=True, text=True)
        if p.returncode != 0:
            err = p.stdout[-1500:]
    # clean aux files
    for ext in (".aux", ".log", ".out"):
        aux = os.path.join(OUT, base + ext)
        if os.path.exists(aux):
            os.remove(aux)
    pdf = os.path.join(OUT, base + ".pdf")
    return tex_path, (pdf if os.path.exists(pdf) else None), err


def main(argv):
    profile = state.load(os.path.join(ROOT, "config", "profile.json"), {})
    job = {}
    if "--job" in argv:
        job = json.loads(argv[argv.index("--job") + 1])
    elif "--job-id" in argv:
        jid = argv[argv.index("--job-id") + 1]
        for j in state.load("jobs", {}).get("jobs", []):
            if str(j.get("id")) == str(jid):
                job = j
                break

    tokens = build_sections(profile, job)
    tex = render(tokens)
    ts = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    base = "resume-%s-%s-%s" % (slug(job.get("company", "general")),
                                slug(job.get("role", profile.get("current_role", "cv"))), ts)
    tex_path, pdf, err = compile_pdf(tex, base)

    meta = {
        "id": base, "company": job.get("company"), "role": job.get("role") or job.get("title"),
        "job_id": job.get("id"), "tex": os.path.relpath(tex_path, ROOT),
        "pdf": os.path.relpath(pdf, ROOT) if pdf else None,
        "created_at": datetime.datetime.now().isoformat(timespec="seconds"),
    }
    state.append("resumes", "resumes", meta)
    print(json.dumps({"ok": pdf is not None, **meta, "error": err}, indent=2))
    return 0 if pdf else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
