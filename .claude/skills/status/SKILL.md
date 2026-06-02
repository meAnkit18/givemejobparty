---
name: status
description: Show a quick health-check of the workspace — BrowserOS, portal logins, today's application count, and any in-progress task. Use when the user asks "what's going on" or wants a status check.
---

# /status

Snapshot of the whole workspace in one short reply.

## Steps

1. **BrowserOS**: `bash bin/browser.sh health 2>&1` → report OK / offline.
2. **Today's activity**: read `data/applications.json`, count `status:submitted` for today.
   Run `python3 bin/state.py summary` for total counts.
3. **In-progress task**: read `data/run-state.json` → show `current_task` and `current_portal` if set.
4. **Onboarding**: if `config/onboarding.state.json` `completed` is `false`, flag it.
5. **Portals**: list files in `job_portals/*.md` (excluding `_TEMPLATE.md`) as enabled portals.
6. **Report format** — keep it tight, like:

   ```
   BrowserOS    ✓ ready (port 9200)
   Onboarding   ✓ complete
   Portals      linkedin, indeed, wellfound
   Today        8 submitted  |  47 total  |  2 interviews
   Active task  —
   Dashboard    http://127.0.0.1:8765/dashboard/
   ```
