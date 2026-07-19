# StatementSense

A personal finance dashboard built with Django. Users can sign up and log in with their email to view a spending overview, track transactions, monitor savings goals, and receive budget insights.

**Current stack:** Python 3.13, Django 5.2 LTS, SQLite (local) / PostgreSQL (production), WhiteNoise for static files, AWS S3 via django-storages (production).

---

## Local setup

```bash
# 1. Clone and enter the project
git clone https://github.com/marcol9/StatementSense.git
cd StatementSense

# 2. Create and activate a virtual environment (Python 3.13+)
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set the Django settings module (local)
export DJANGO_SETTINGS_MODULE=statementsense.settings.local

# 5. Apply migrations
python manage.py migrate

# 6. Seed the default development user
python manage.py seed

# 7. Run the development server
python manage.py runserver
```

The app will be available at http://127.0.0.1:8000/.

**Default dev credentials:**

| Field | Value |
|---|---|
| Email | `dev@statementsense.local` |
| Password | `devpass123` |

> These credentials are for local development only. Do not use them in production.

---

## Running tests

```bash
python manage.py test
```

---

## Environment variables

For production, set the following variables (e.g. in a `.env` file read by `python-decouple`):

| Variable | Description |
|---|---|
| `SECRET_KEY` | Django secret key |
| `DATABASE_URL` | PostgreSQL connection string |
| `AWS_ACCESS_KEY_ID` | S3 access key |
| `AWS_SECRET_ACCESS_KEY` | S3 secret key |
| `AWS_STORAGE_BUCKET_NAME` | S3 bucket name |
