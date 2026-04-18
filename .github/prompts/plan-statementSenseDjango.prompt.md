# Plan: StatementSense Django Web App

## Overview
Build a Django web app inside `/Users/marek/Documents/Coding/StatementSense/` with:
- Email-only auth (custom user model): login, signup, logout
- Dashboard overview (static placeholder data, Editorial Mint design)
- Split settings for local/production (AWS-ready)

## User answers
- Auth: email only (no username)
- Dashboard data: static/placeholder for now
- Location: /Users/marek/Documents/Coding/StatementSense/ (alongside copilot/)

## Project structure
```
StatementSense/
├── copilot/               # existing, untouched
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
├── statementsense/        # Django project package
│   ├── __init__.py
│   ├── settings/
│   │   ├── __init__.py
│   │   ├── base.py        # shared settings
│   │   ├── local.py       # dev: DEBUG=True, SQLite
│   │   └── production.py  # AWS: DEBUG=False, PostgreSQL, S3 (ready to enable)
│   ├── urls.py
│   └── wsgi.py
├── accounts/              # Custom auth app
│   ├── models.py          # CustomUser(AbstractBaseUser) — EMAIL as USERNAME_FIELD
│   ├── forms.py           # LoginForm (AuthenticationForm subclass), SignupForm
│   ├── views.py           # login_view, signup_view, logout_view
│   └── urls.py
├── dashboard/             # Dashboard app
│   ├── views.py           # overview_view — @login_required, passes static context
│   └── urls.py
└── templates/
    ├── base.html           # Tailwind config, Manrope font, sidebar+topnav, mobile nav
    ├── accounts/
    │   ├── login.html
    │   └── signup.html
    └── dashboard/
        └── overview.html
```

## Phase 1 – Project scaffolding
1. Create `requirements.txt` with: django, python-decouple, whitenoise, psycopg2-binary, boto3, django-storages
2. Create `statementsense/` package with split settings (base / local / production)
3. `base.py`: INSTALLED_APPS, AUTH_USER_MODEL, LOGIN_URL/REDIRECT/LOGOUT_REDIRECT, TEMPLATES, STATICFILES + WhiteNoise
4. `local.py`: DEBUG=True, SQLite, reads SECRET_KEY from .env
5. `production.py`: DEBUG=False, reads DATABASE_URL, ALLOWED_HOSTS, AWS S3 static (commented placeholders ready)
6. Create `.env.example` and `.gitignore`
7. `manage.py` pointing to `statementsense.settings.local`

## Phase 2 – Accounts app
8. `accounts/models.py`: `CustomUser(AbstractBaseUser, PermissionsMixin)` with email as USERNAME_FIELD, `CustomUserManager`
9. `accounts/forms.py`: `SignupForm(UserCreationForm)` with email + first_name + password; `LoginForm(AuthenticationForm)` using email
10. `accounts/views.py`: `signup_view`, `login_view` (uses Django's `authenticate`/`login`), `logout_view` (POST only, CSRF-protected)
11. `accounts/urls.py`: /accounts/signup/, /accounts/login/, /accounts/logout/
12. Wire into `statementsense/urls.py`

## Phase 3 – Dashboard app
13. `dashboard/views.py`: `overview_view` — @login_required, passes static context dict (transactions, balances, etc.)
14. `dashboard/urls.py`: / → overview
15. Wire into `statementsense/urls.py`

## Phase 4 – Templates
16. `templates/base.html`: Tailwind CDN + full config from mockup, Manrope, Material Symbols, sidebar (links wired), topnav with `{{ user }}` display, mobile bottom nav, `{% block content %}` slot, `{% csrf_token %}` in forms
17. `templates/accounts/login.html`: full-page centered card, email+password, CSRF, error display, link to signup — Editorial Mint styled
18. `templates/accounts/signup.html`: same pattern with email+first_name+password+confirm, error display
19. `templates/dashboard/overview.html`: extends base.html, inserts the full dashboard overview HTML (dynamic: `{{ user.first_name }}` in welcome, all other values from context)

## Phase 5 – Tests
20. `accounts/tests.py`:
    - `SignupViewTests`: GET renders signup form; POST with valid data creates user + redirects to dashboard; POST with duplicate email shows error; POST with mismatched passwords shows error
    - `LoginViewTests`: GET renders login form; POST with valid credentials redirects to dashboard; POST with wrong password shows error; POST with unknown email shows error
    - `LogoutViewTests`: POST while authenticated redirects to login; GET is disallowed (405 or redirect)
    - `AuthRedirectTests`: unauthenticated GET / redirects to /accounts/login/; authenticated GET / returns 200
21. `dashboard/tests.py`:
    - `DashboardOverviewTests`: unauthenticated GET / redirects to login; authenticated GET / returns 200 and uses correct template; context contains expected keys (total_spent, remaining_budget, savings_goal, transactions)

## Phase 6 – Migrations & run verification
22. `python manage.py makemigrations accounts`
23. `python manage.py migrate`
24. `python manage.py test` — all tests pass
25. Verify startup: `python manage.py runserver`

## Key decisions
- Custom `AbstractBaseUser` for email-only auth (no username field)
- Tailwind via CDN — no Node/build step needed locally
- WhiteNoise for static files (serves them in both dev and prod without extra config)
- Split settings: `DJANGO_SETTINGS_MODULE=statementsense.settings.local` default in manage.py
- `production.py` has DATABASE_URL parsing, S3 static, ALLOWED_HOSTS — all commented/placeholder, ready to fill for AWS
- All forms use `{% csrf_token %}` (Django built-in CSRF protection)
- Logout is POST-only (CSRF-protected) to prevent logout CSRF attacks
- `LOGIN_REDIRECT_URL = '/'`, `LOGOUT_REDIRECT_URL = '/accounts/login/'`

## Verification
1. `python manage.py check --settings=statementsense.settings.local` — no errors
2. `python manage.py migrate` — all migrations apply cleanly
3. `python manage.py test` — all tests pass
4. Browse to http://127.0.0.1:8000/ — redirects to /accounts/login/ (unauthenticated)
5. Sign up with email → redirected to dashboard
6. Dashboard shows welcome with user's first name, static placeholder data matches mockup
7. Sign out → redirected to login page, /dashboard/ inaccessible without auth

## Excluded scope
- No real transaction data models (placeholder only, marked TODO)
- No email verification for signup
- No password reset flow
- No Statements, Categories, Insights pages (navigation links present but not implemented)
