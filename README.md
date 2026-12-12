# CineBuzz

CineBuzz is a Django REST Framework API for browsing streaming platforms and catalog titles, managing user accounts, and submitting reviews.

**Live Swagger UI:** `https://<your-render-service>.onrender.com/api/docs/`

## Backend features

- DRF token authentication with registration, login, and logout endpoints.
- Custom object-level permissions for platform, catalog, and review operations.
- User and scoped request throttling.
- Filtering, search, ordering, and pagination on the catalog's `list2/` endpoint, plus review filtering.
- Related-object query optimization with `select_related()` and `prefetch_related()`.
- Automated endpoint coverage using Django REST Framework `APITestCase`.
- OpenAPI schema and interactive Swagger UI.
- SQLite for local development; Neon PostgreSQL through `DATABASE_URL` in production.

## Project structure

```text
CineBuzz/
  settings.py
  urls.py
user_app/
  api/                 # registration, token login, and logout
watchlist_app/
  api/                 # platforms, catalog, reviews, permissions, and throttling
  migrations/
manage.py
requirements.txt
build.sh
```

## Local setup

1. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   # Windows PowerShell
   .venv\Scripts\Activate.ps1
   # macOS/Linux
   source .venv/bin/activate
   ```

2. Install dependencies and apply migrations:

   ```bash
   pip install -r requirements.txt
   python manage.py migrate
   ```

   The project uses SQLite by default. Copy `.env.example` as a reference for environment variables; Django reads these values from the process environment.

3. Start the development server and open the API docs:

   ```bash
   python manage.py runserver
   ```

   Swagger UI is available at `http://127.0.0.1:8000/api/docs/`. Register at `/api/accounts/register/` or obtain a token at `/api/accounts/login/`, then use **Authorize** in Swagger UI.

## API endpoints

- Accounts: `/api/accounts/register/`, `/api/accounts/login/`, `/api/accounts/logout/`
- Platforms: `/api/watch/stream/`
- Catalog: `/api/watch/`, `/api/watch/<id>/`, `/api/watch/list2/`
- Reviews: `/api/watch/<id>/reviews/`, `/api/watch/<id>/reviews/create/`, `/api/watch/reviews/<id>`
- OpenAPI schema and Swagger UI: `/api/schema/`, `/api/docs/`

## Tests

Run the project checks and automated API tests:

```bash
python manage.py check
python manage.py test
```

## Render deployment

Configure `DJANGO_SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, and `DATABASE_URL` in the Render environment. Set `DATABASE_URL` to the Neon PostgreSQL connection string. Use `bash build.sh` as the Render build command and `gunicorn CineBuzz.wsgi:application` as the start command. The build script installs dependencies, collects static files, and runs migrations.
