# Autonomous Job Acquisition Workspace (AJAW)

An agent‑native workspace. Open it with **Claude Code** (or another supported agent) and talk to it
in plain language — it runs your whole job search: searches, scores, tailors resumes & cover letters,
submits applications, tracks results, and reports. Your only interfaces are **chat** and a **dashboard**.

## Quick start
1. Open this folder in Claude Code.
2. The agent auto‑starts **BrowserOS** and (first time) walks you through onboarding in chat.
3. Log in once to your job portals when asked (sessions are remembered).
4. Say: **“Apply for backend jobs.”** Watch progress at <http://127.0.0.1:8765/dashboard/>.

## Commands you can type to the agent

| Command | What it does |
|---------|--------------|
| `/apply` | Full loop — search, score, tailor, submit (up to daily cap) |
| `/apply backend` | Same, scoped to a keyword |
| `/search` | Discover & score jobs without submitting |
| `/status` | BrowserOS health, portal logins, today's count |
| `/dashboard` | Start the live dashboard → http://127.0.0.1:8765/dashboard/ |
| `/report` | Daily performance report |
| `/report weekly` | Weekly report |
| `/resume` | Rebuild your resume PDF |
| `/portals` | Check/reconnect portal sessions; add new portals |
| `/onboarding` | Run or re-run the setup wizard (profile, resume, portals) |

## What's inside (you never need to edit these)
- `CLAUDE.md` — the agent's operating manual.
- `bin/` — bootstrap + browser wrapper + scoring / resume / cover‑letter / report / dashboard scripts.
- `config/` — your profile & preferences (written during onboarding; `*.example.json` show the shape).
- `job_portals/` — one markdown file per portal; add more by copying `_TEMPLATE.md`.
- `templates/` — LaTeX resume & cover‑letter templates (compiled locally with `pdflatex`).
- `data/` — the memory system (jobs, applications, events, …) that powers the dashboard.
- `dashboard/` — the simple HTML dashboard.
- `resumes/`, `cover_letters/`, `reports/` — generated output.

## Requirements
Linux with a display, `python3`, and `pdflatex`. All scripts use only the Python standard library.

**BrowserOS:** `BrowserOS.AppImage` is **not** committed (it's ~287 MB, over GitHub's limit).
Download it from <https://browseros.com> (or your release assets) and drop it in the repo root —
the agent makes it executable and starts it for you.

> **Note:** applications are submitted **automatically** up to your configured daily cap. Adjust
> `max_applications_per_day`, `application_strategy`, and `min_score_to_apply` in your preferences any
> time by telling the agent.
