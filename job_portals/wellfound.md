---
name: wellfound
display_name: Wellfound (AngelList Talent)
base_url: https://wellfound.com
enabled: true
auth_required: true
login_check: "Avatar / 'My Profile' in nav; /jobs does not redirect to /login"
---

# Wellfound

## Login
- Login URL: https://wellfound.com/login
- Confirm authenticated: nav shows the user avatar and "Messages"; visiting `/jobs` stays on the page.

## Search
- Search URL pattern: `https://wellfound.com/jobs?q={keywords}&remote={remote}`
- Each result: job cards link to `/jobs/<id>-<slug>` — read company, role, location, and url.
- Many roles list a salary/equity range — capture it for scoring.

## Apply flow
1. Open the job; click **Apply**.
2. Wellfound applications include a short note/message field — paste the tailored cover letter body.
3. Attach resume if prompted.
4. **Submit**.
5. Confirmation: the apply button switches to "Applied" / a confirmation toast — screenshot it.

## Notes / quirks
- Startup roles: emphasize relevant tech and impact in the message field.
- Some companies require answering 1–2 custom questions before submit.
