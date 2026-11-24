# ROVEX

**Where Ambition Builds.** Connect. Collaborate. Create.

ROVEX is a student-first collaboration platform where students, developers and professionals discover projects, build teams, join events and hackathons, and turn ideas into real work. Built by **ANIVEX**.

---

## Features

- **Accounts:** sign up as a student or professional, email verification, password reset, profile setup
- **Projects:** post projects, list open positions, apply, accept applicants
- **Teams and workspace:** join a project team and work from a shared workspace
- **Events and hackathons:** browse, register and track upcoming events on a calendar
- **Organizer verification:** clubs and organizers submit documents for admin review
- **Notifications:** updates on applications, teams and events
- **Security:** token authentication, per-endpoint rate limits, production security settings

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React 18, Vite 5, Tailwind CSS 3, React Router 6, Axios |
| Backend | Django, Django REST Framework (token authentication) |
| Database | PostgreSQL on Supabase |
| Email | SMTP (HTML and plain-text verification emails) |
| Server | Gunicorn |

## Project structure

```
ROVEX/
├── backend_main/     Django REST API (manage.py, config/, api/)
├── frontend/         React web app (Vite)
├── .env.example      Backend environment variables (template)
└── README.md
```

## Getting started

### Prerequisites

- Python 3.12 or newer
- Node.js 18 or newer
- A PostgreSQL database (Supabase or local)

### Backend

```bash
cd backend_main
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and fill in your values, then:

```bash
python manage.py migrate
python manage.py runserver
```

The API runs at `http://127.0.0.1:8000`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The app runs at `http://localhost:5173`. In development, Vite forwards `/api` calls to the Django server.

## Environment variables

Backend (`.env`):

| Variable | Purpose |
|---|---|
| `DJANGO_SECRET_KEY` | Django secret key (required) |
| `DJANGO_DEBUG` | `True` for development, `False` in production |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated backend hostnames |
| `CORS_ALLOWED_ORIGINS` | Frontend origin(s) allowed to call the API |
| `FRONTEND_URL` | Used to build links in emails |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | Database connection |
| `EMAIL_HOST`, `EMAIL_PORT`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `EMAIL_USE_TLS`, `DEFAULT_FROM_EMAIL` | SMTP settings |
| `MEDIA_ROOT` | Where uploaded organizer documents are stored |
| `REDIS_URL` | Optional, shared cache for multi-worker deployments |

Frontend (set at build time):

| Variable | Purpose |
|---|---|
| `VITE_API_BASE_URL` | Public backend API URL, for example `https://your-backend.example.com/api` |

## Running tests

```bash
cd backend_main
python manage.py test --settings=config.test_settings
```

The tests use an in-memory SQLite database and never touch the real database.

## Deployment

- **Backend:** any Python host. Start command: `gunicorn config.wsgi:application -w 1 --threads 8 --bind 0.0.0.0:$PORT`. Set all backend environment variables on the host. With `DJANGO_DEBUG=False` the app enforces HTTPS and refuses to start with localhost-only hosts or CORS settings.
- **Frontend:** any static host (Vercel, Netlify). Root directory `frontend`, build command `npm run build`, output `dist`. Set `VITE_API_BASE_URL` before building.

## Links

- Live app: xxxx
- Demo video: xxxx

## About

ROVEX is built by **ANIVEX**.

Team: Rovex

## License

All rights reserved. Contact the team for permission before reuse.