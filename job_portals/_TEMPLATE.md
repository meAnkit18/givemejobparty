---
name: portal_id
display_name: Portal Name
base_url: https://example.com
enabled: true
auth_required: true
login_check: "selector or text that only appears when logged in"
---

# Portal Name

> Copy this file to `<portal_id>.md` to add a portal. The agent discovers every `*.md` here
> automatically — no code changes needed.

## Login
- Login URL: https://example.com/login
- How to confirm authenticated: describe the element/text that proves a live session
  (e.g. the avatar menu, "Sign out" link). The agent checks this before ever asking the user
  to log in, and relies on BrowserOS's persistent profile to keep the session.

## Search
- Search URL pattern: `https://example.com/jobs?q={keywords}&l={location}&remote={remote}`
- Result item selector / how to read each job card (company, role, location, url).
- Pagination: how to go to the next page.

## Apply flow
- Click "Apply".
- Fields to fill (map to profile keys).
- Resume upload: file input selector.
- Cover letter: how it is attached (upload / textarea).
- Submit button: selector/text.
- Confirmation: what proves the application went through (screenshot this).

## Notes / quirks
- Rate limits, CAPTCHAs, "Easy Apply" vs external ATS, etc.
