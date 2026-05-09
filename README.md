# 💼 JobPortal — Django Full Stack Project

A real-world job portal built with Django, Bootstrap 5, and SQLite.
Recruiters can post jobs, Job Seekers can apply, and both get role-based dashboards.

---

## 🚀 Quick Start (5 Minutes)

### Step 1 — Clone / Download & setup
```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Step 2 — Database Setup
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 3 — Create Superuser (Admin)
```bash
python manage.py createsuperuser
# Enter: username, email, password
```

### Step 4 — Run the Server
```bash
python manage.py runserver
```

Open: **http://127.0.0.1:8000**

---

## 📁 Project Structure

```
jobportal/
│
├── jobportal/              ← Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
│
├── accounts/               ← Auth, login, register, dashboard, profile
│   ├── models.py           → UserProfile (role: recruiter/jobseeker)
│   ├── views.py            → register, login, logout, dashboard, profile
│   ├── forms.py            → RegisterForm, ProfileUpdateForm
│   ├── urls.py
│   └── admin.py
│
├── jobs/                   ← Job posting & apply system
│   ├── models.py           → Job, JobApplication
│   ├── views.py            → post, edit, delete, apply, applicants
│   ├── forms.py            → JobForm, JobApplicationForm, JobSearchForm
│   ├── urls.py
│   └── admin.py
│
├── templates/              ← All HTML templates
│   ├── base.html           → Navbar, footer, flash messages
│   ├── home.html           → Landing page with hero + job cards
│   ├── accounts/
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── dashboard.html  → Role-based (recruiter/jobseeker)
│   │   └── profile.html
│   └── jobs/
│       ├── job_list.html   → Search + filter + all jobs
│       ├── job_detail.html → Full job description + apply button
│       ├── post_job.html   → Create/Edit job form
│       ├── my_jobs.html    → Recruiter's job listings
│       ├── apply_job.html  → Cover letter form
│       ├── applied_jobs.html → Jobseeker's applications
│       ├── applicants.html → Recruiter sees all applicants + status update
│       └── confirm_delete.html
│
├── static/                 ← CSS, JS (Bootstrap loaded from CDN)
├── media/                  ← Uploaded files (resumes, profile pics)
├── requirements.txt
└── manage.py
```

---

## 🔗 URL Routes

| URL | View | Who |
|-----|------|-----|
| `/` | Home page | Everyone |
| `/accounts/register/` | Register | Guest |
| `/accounts/login/` | Login | Guest |
| `/accounts/logout/` | Logout | Logged in |
| `/accounts/dashboard/` | Dashboard | Logged in |
| `/accounts/profile/` | Edit profile | Logged in |
| `/jobs/` | Browse jobs | Everyone |
| `/jobs/<id>/` | Job detail | Everyone |
| `/jobs/post/` | Post new job | Recruiter |
| `/jobs/<id>/edit/` | Edit job | Recruiter |
| `/jobs/<id>/delete/` | Delete job | Recruiter |
| `/jobs/my-jobs/` | My jobs list | Recruiter |
| `/jobs/<id>/apply/` | Apply for job | Jobseeker |
| `/jobs/applied/` | My applications | Jobseeker |
| `/jobs/<id>/applicants/` | View applicants | Recruiter |
| `/jobs/application/<id>/status/` | Update status | Recruiter |
| `/admin/` | Django admin | Superuser |

---

## 🗃️ Database Models

### UserProfile
```python
user       → OneToOne(User)
role       → 'recruiter' or 'jobseeker'
phone      → CharField
bio        → TextField
company_name → CharField (for recruiters)
resume     → FileField (for jobseekers)
```

### Job
```python
title, company, location, salary, description, requirements
job_type   → full_time / part_time / contract / internship / remote
experience → fresher / junior / mid / senior
recruiter  → ForeignKey(User)
is_active  → BooleanField
deadline   → DateField (optional)
```

### JobApplication
```python
user    → ForeignKey(User)   [jobseeker]
job     → ForeignKey(Job)
cover_letter → TextField
status  → pending / reviewing / accepted / rejected
applied_at → auto timestamp
```

---

## ✨ Features

### 🔐 Auth System
- Register with role selection (Recruiter / Job Seeker)
- Login / Logout with flash messages
- Role-based dashboard redirect
- `@login_required` protection on all private views

### 👔 Recruiter Features
- Post jobs with full details (title, company, salary, type, experience, deadline)
- Edit & Delete jobs
- View all applicants per job
- Update application status (Pending → Reviewing → Accepted/Rejected)
- Dashboard with stats (total jobs, total applications, pending)

### 💼 Job Seeker Features
- Search & filter jobs by keyword, type, experience level
- View full job details
- Apply with optional cover letter
- Track application status
- Dashboard with application summary

### 🎨 UI
- Bootstrap 5 + Bootstrap Icons
- Gradient hero, navbar, and buttons
- Responsive card layout
- Flash messages for all actions
- Role badges in navbar

---

## 🛠️ Admin Panel

Go to `http://127.0.0.1:8000/admin/`

- **Users** — see role inline with user
- **Jobs** — edit, filter, toggle active status
- **JobApplications** — update status in bulk

---

## 🚀 Phase 3 & 4 Upgrade Ideas

```python
# Phase 3
- Email notifications on application status change
- Resume upload with PDF preview
- Search filters with AJAX (no page reload)
- Pagination for job list

# Phase 4
- Dark mode toggle
- Deployment to Render / PythonAnywhere / Railway
- PostgreSQL instead of SQLite
- Job bookmarking / save for later
- Recruiter company profile page
```

---

## 🐛 Common Issues

**"No module named django"**
→ Make sure virtual environment is activated: `source venv/bin/activate`

**"table not found" error**
→ Run: `python manage.py migrate`

**Profile does not exist error**
→ If you created users before running migrations, run:
```python
python manage.py shell
from accounts.models import UserProfile
from django.contrib.auth.models import User
for u in User.objects.all():
    UserProfile.objects.get_or_create(user=u, defaults={'role':'jobseeker'})
```

---

Built with ❤️ using Django 🐍 + Bootstrap 5
