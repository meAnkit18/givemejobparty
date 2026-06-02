---
name: portals
description: Check login status across all configured job portals and guide reconnection for any that are logged out. Use when the user asks about portals, wants to add a portal, or check connections.
---

# /portals

Check every configured portal and fix any broken sessions.

## Steps

1. List all `job_portals/*.md` files (exclude `_TEMPLATE.md`). For each:
   - `bin/browser.sh nav <base_url>` → `bin/browser.sh snap` and check the portal's `login_check`
     selector/text.
   - Report ✓ logged in or ✗ logged out.

2. For any ✗ portal, offer to reconnect: open the login URL, wait for the user to sign in in the
   BrowserOS window, then verify and mark as connected.

3. **Adding a portal**: if the user names a portal not in `job_portals/`, copy `_TEMPLATE.md` to
   `job_portals/<id>.md` and guide them through filling in: display name, base URL, login URL,
   login check, search URL pattern, and apply flow. Once saved, it's auto-discovered next search.

4. **Toggling**: if the user wants to disable a portal, set `enabled: false` in its `.md` frontmatter.

Show a clean summary table of name → status at the end.
