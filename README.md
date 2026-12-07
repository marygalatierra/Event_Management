# EventFlow — Django Event Management System

A clean, dynamic Django web application for managing events and participant registrations. Features user authentication, a live SQLite-backed dashboard, full CRUD workflows with server-side validation, a protected JSON REST endpoint (`/api/events/`), and real-time Vanilla JavaScript Fetch API search.

## Tech Stack
- **Backend:** Python 3.10+, Django, SQLite (`db.sqlite3`)
- **Frontend:** HTML5, CSS3, Bootstrap 5 (CDN), Vanilla JavaScript (ES6+ Fetch API)

## Quick Start Setup

### 1. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variable (Optional for Local Dev)
`SECRET_KEY` reads from the `DJANGO_SECRET_KEY` environment variable and falls back to `'dev-fallback-key'` locally. For production or custom local runs:

```powershell
# Windows PowerShell
$env:DJANGO_SECRET_KEY = "replace-with-a-strong-random-key"
```

```bash
# macOS / Linux
export DJANGO_SECRET_KEY="replace-with-a-strong-random-key"
```

### 4. Apply Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create a Superuser Account
```bash
python manage.py createsuperuser
```

### 6. Load Sample Data (5 Events & 10 Participants)
```bash
python manage.py seed_data
```

### 7. Start the Development Server
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` in your browser. Unauthenticated visitors are redirected to `/login/`.

## JSON API Usage (`/api/events/`)

The API endpoint requires authentication via **Django session cookies** (used automatically by the live search on `/events/`) or **HTTP Basic Auth** (ideal for Postman / automated tests). Unauthenticated requests return `401 Unauthorized`.

### List or Search Events (`GET /api/events/`)
```bash
curl -u <username>:<password> "http://127.0.0.1:8000/api/events/?q=Summit"
```

### Create an Event (`POST /api/events/`)
```bash
curl -X POST -u <username>:<password> \
  -H "Content-Type: application/json" \
  -d '{
    "event_code": "EVT-2026-100",
    "title": "Django Developers Night",
    "description": "Evening talks and Q&A",
    "venue": "Central Tech Hub",
    "event_date": "2026-11-20",
    "capacity": 75,
    "status": "Upcoming"
  }' \
  http://127.0.0.1:8000/api/events/
```

- Returns `201 Created` with the serialized event JSON on success.
- Returns `400 Bad Request` with validation errors when required fields are missing or invalid.

## Running Automated Tests
```bash
python manage.py test
```
