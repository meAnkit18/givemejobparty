---
name: dashboard
description: Start the dashboard server (if not already running) and show the URL. Use when the user wants to open or check the dashboard.
---

# /dashboard

Start the live HTML dashboard and give the user the URL.

## Steps

1. Check if the server is already running:
   `curl -s -m 2 http://127.0.0.1:8765/api/summary >/dev/null 2>&1` — if it succeeds, it's up.
2. If not running, start it in the background:
   `nohup python3 bin/dashboard_server.py >logs/dashboard.log 2>&1 &`
   Wait ~1s and verify: `curl -s -m 3 http://127.0.0.1:8765/api/summary`.
3. Show a quick inline summary from `python3 bin/state.py summary`.
4. Tell the user: **Dashboard is live at http://127.0.0.1:8765/dashboard/** — open it in the browser.
