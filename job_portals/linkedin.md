---
name: linkedin
display_name: LinkedIn
base_url: https://www.linkedin.com
enabled: true
auth_required: true
login_check: "Me menu / avatar in the top nav (presence of a[href*='/in/'] or the profile photo)"
---

# LinkedIn

## Login
- Login URL: https://www.linkedin.com/login
- Confirm authenticated: the top-nav "Me" avatar is present and visiting `/feed` does not redirect to `/login`.
- Prefer LinkedIn **Easy Apply** jobs for full automation; external-ATS jobs require following the apply link.

## Search
- Search URL pattern:
  `https://www.linkedin.com/jobs/search/?keywords={keywords}&location={location}&f_AL=true&f_WT={worktype}`
  - `f_AL=true` filters to Easy Apply.
  - `f_WT=2` = Remote, `1` = On-site, `3` = Hybrid.
- Each job card: `.job-card-container` — read company, title, location, and the job URL (`/jobs/view/<id>`).
- Pagination: scroll the results pane or use the page numbers at the bottom.

## Apply flow (Easy Apply)
1. Open the job URL; click the **Easy Apply** button.
2. Step through the modal: contact fields prefill from the profile; fill any missing answers
   (experience years, work authorization) from `config/profile.json`.
3. Upload resume on the resume step (file input).
4. Continue through "Next" steps; review; click **Submit application**.
5. Confirmation: a "Your application was sent to <company>" dialog — screenshot it.

## Notes / quirks
- Some questions are free-text/numeric screening questions — answer from profile; if unknown, choose the
  safest truthful option.
- Watch for "follow company" checkboxes (leave default) and multi-step modals.
