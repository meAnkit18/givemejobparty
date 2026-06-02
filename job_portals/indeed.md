---
name: indeed
display_name: Indeed
base_url: https://www.indeed.com
enabled: true
auth_required: true
login_check: "Account menu in the header (no 'Sign in' link visible)"
---

# Indeed

## Login
- Login URL: https://secure.indeed.com/account/login
- Confirm authenticated: header shows the account avatar, not a "Sign in" link.

## Search
- Search URL pattern: `https://www.indeed.com/jobs?q={keywords}&l={location}&sc=0kf%3Aattr(DSQF7)%3B`
  (the `sc` filter narrows to Indeed Apply where possible; omit if it over-filters.)
- Each result: `.job_seen_beacon` / `.jobTitle` link — read company (`[data-testid='company-name']`),
  title, location (`[data-testid='text-location']`), and the job URL.
- Pagination: `a[data-testid='pagination-page-next']`.

## Apply flow (Indeed Apply)
1. Open the job; click **Apply now**.
2. Choose/upload resume.
3. Fill the multi-step form (contact, experience, screening questions) from `config/profile.json`.
4. Review and **Submit application**.
5. Confirmation: "Application submitted" page — screenshot it.

## Notes / quirks
- Many jobs are "Apply on company site" (external ATS: Greenhouse, Lever, Workday). Follow the link and
  fill that ATS form; record the ATS as the portal-specific apply target.
- Indeed sometimes shows a CAPTCHA — pause and ask the user to solve it, then continue.
