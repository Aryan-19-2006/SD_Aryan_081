# careersync — Job Portal System

Full-stack Django job portal (Job Seeker / Recruiter / Admin roles).

## Build Plan (generated module-by-module)

| # | Module | Status |
|---|--------|--------|
| 1 | Auth & User Management (User, JobSeekerProfile, RecruiterProfile) | ✅ Done |
| 2 | Job Seeker Dashboard + Resume Upload | ✅ Done |
| 3 | Job Management (Recruiter CRUD) | ✅ Done |
| 4 | Search & Filter | ✅ Done |
| 5 | Application Management | ✅ Done |
| 6 | Recruiter Dashboard | ✅ Done |
| 7 | Saved Jobs | ✅ Done |
| 8 | Company Reviews | ✅ Done |
| 9 | Certificate Management | ✅ Done |
| 10 | Resume Analyzer (spaCy/pdfplumber) | ✅ Done |
| 11 | Job Recommendation System | ✅ Done |
| 12 | Resume Match Score (NLP) | ✅ Done |
| 13 | Interview Scheduler | ✅ Done |
| 14 | Real-time Chat (Django Channels) | ✅ Done |
| 15 | Skill Assessment System | ✅ Done |
| 16 | Job Alerts & Notifications | ✅ Done |
| 17 | Recruiter Verification | ✅ Done |
| 18 | Resume Builder (ReportLab) | ✅ Done |
| 19 | Analytics Dashboard (Chart.js) | ✅ Done |
| 20 | Dark Mode | ✅ This chunk — 🎉 all 20 modules complete |

Each chunk adds a Django app (or extends an existing one) with models, forms,
views, urls, admin, templates, and any JS/CSS it needs — fully wired into the
project so it runs at every stage, not just at the end.

## Tech Stack
- **Backend:** Python 3.11+, Django 5.x
- **DB:** SQLite (dev) — schema is written to be MySQL-compatible (no
  SQLite-only field types) so switching `DATABASES` to `mysqlclient` later is
  a config change, not a rewrite.
- **Frontend:** Django Templates (MVT) + Bootstrap 5 + vanilla JS
- **Auth:** Django's built-in auth system, extended via a custom `User` model
  with a `role` field (Job Seeker / Recruiter / Admin)

## Folder Structure (grows as chunks are added)

```
careersync/
├── manage.py
├── requirements.txt
├── careersync/              # project config
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── accounts/                  # MODULE 1 — auth & profiles
│   ├── models.py
│   ├── forms.py
│   ├── views.py
│   ├── urls.py
│   ├── admin.py
│   └── templates/accounts/
├── templates/
│   └── base.html
├── static/
│   ├── css/style.css
│   └── js/main.js
├── media/                     # uploaded resumes, certificates, logos
└── db/
    └── schema_module1.sql
```

## Running This Chunk

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Visit:
- `/accounts/register/` — choose Job Seeker or Recruiter
- `/accounts/login/`
- `/accounts/profile/`
- `/jobseeker/dashboard/` — job seeker overview (Module 2)
- `/jobseeker/resume/upload/` — resume upload (Module 2)
- `/jobseeker/applications/` — application tracker (renders live once Module 5 lands)
- `/jobs/` — public job listings (homepage)
- `/jobs/manage/mine/` — recruiter: my job postings
- `/jobs/manage/create/` — recruiter: post a job
- `/applications/apply/<job_id>/` — job seeker: apply to a job
- `/applications/job/<job_id>/applicants/` — recruiter: view/manage applicants
- `/dashboard/` — recruiter dashboard (Module 6)
- `/saved-jobs/` — job seeker: saved/bookmarked jobs (Module 7)
- `/reviews/company/<recruiter_id>/` — company reviews (Module 8)
- `/certificates/` — job seeker: manage certificates (Module 9)
- `/resume/analyze/` — resume analyzer + auto-fill (Module 10; PDF only, requires `pip install pdfplumber PyPDF2 spacy` + `python -m spacy download en_core_web_sm` for name detection)
- `/recommendations/` — job seeker: recommended jobs with match score (Module 11)
- `/resume/match/<job_id>/` — resume-to-job match score breakdown (Module 12, shown inline on job detail too)
- `/interviews/mine/` — job seeker: view/confirm scheduled interviews (Module 13)
- `/interviews/schedule/<application_id>/` — recruiter: schedule an interview (Module 13, linked from Applicants page)
- `/chat/` — messages inbox (Module 14)
- `/chat/<application_id>/` — real-time chat room over WebSocket (`ws/chat/<application_id>/`)
- `/assessments/` — skill tests (Python/Java/DBMS/Aptitude) with leaderboard (Module 15; run `python manage.py seed_assessments` first to load sample questions)
- `/notifications/` — notification inbox (bell icon in navbar)
- `/notifications/job-alerts/` — job seeker: manage saved-search job alerts (Module 16)
- `/verification/` — admin-only (`is_staff`): verify/reject/suspend recruiters (Module 17)
- `/resume/builder/` — job seeker: resume builder (summary, template, projects) → PDF download (Module 18; run `python manage.py seed_resume_templates` first)
- `/analytics/admin/` — admin-only (`is_staff`): platform-wide charts (Module 19)
- `/analytics/recruiter/` — recruiter: applicants-per-job / monthly hiring / job performance charts (Module 19)
- **Dark mode toggle** — sun/moon button in the navbar (Module 20). Persists via `localStorage`, applied pre-paint to avoid a flash of the wrong theme.
- `/admin/`

## Theme

The UI ships with a Netflix-inspired look: **Bebas Neue** for headings/buttons (bold, cinematic titling) + **Inter** for body text, a red (`#E50914`) accent replacing the default blue, a subtle animated glow background in dark mode, and a small red cursor-bubble/click-ripple trail (`static/js/main.js` → `initCursorBubbles()`). Dark mode is the default; toggling leverages Bootstrap 5.3's built-in `[data-bs-theme]` support, so most components (cards, tables, forms, navbar) re-color automatically — `static/css/style.css` only fills in the Netflix-specific accents on top. All of this lives in `templates/base.html`, `static/css/style.css`, and `static/js/main.js`, so it applies site-wide with no per-page changes needed.

Navbar icon buttons (theme toggle, notifications, messages) are fixed at a uniform 36×36px regardless of tag type (`<button>` vs `<a>`) — Bootstrap's default reset renders these at slightly different sizes otherwise. Most job-seeker links are grouped under a "Tools" dropdown to keep the navbar from overflowing.

## Demo Data

To populate the app with realistic data instead of starting from an empty database:

```bash
python manage.py migrate
python manage.py seed_assessments
python manage.py seed_resume_templates
python manage.py seed_demo_data
```

`seed_demo_data` creates:
- 25 recruiters (companies, mixed verification status: verified/pending/rejected/suspended — so `/verification/` has real data to test)
- 50 job seekers (with skills, education, location, bio filled in)
- ~60-90 jobs across all categories/types, posted by verified recruiters
- ~125-200 applications with realistic status distribution, some backdated across the last 6 months so Module 19's hiring-trend charts show a real trend line instead of a flat spike
- Saved jobs, company reviews, and certificates (real, valid tiny PDFs attached — not fake placeholders)

**All seeded accounts share the password `DemoPass123!`.** Example logins: `recruiter1@demo.careersync.local`, `seeker1@demo.careersync.local`. Safe to re-run — users are matched by email so it won't create duplicates.

**Module 17 note:** recruiters can't post new jobs until an admin verifies their account (`/verification/`). To test this, mark a superuser's `is_staff=True` (already true for superusers) and log in as that account to access the verification panel; verify a recruiter there before testing job posting as that recruiter.

**Module 14 note:** with `daphne` listed first in `INSTALLED_APPS`, `python manage.py runserver` automatically serves both HTTP and WebSocket traffic — no separate process needed for local dev. The shipped channel layer (`InMemoryChannelLayer`) only works with a single `runserver` process; for production with multiple workers, switch `CHANNEL_LAYERS` in `settings.py` to Redis (`channels_redis`, commented example included) so all workers share chat room state.
