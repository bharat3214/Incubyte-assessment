# Event Ticket Booking System

A full-stack event ticket booking application built as a TDD kata for the **Incubyte** assessment.

---

## Table of Contents

1. [Project Overview](#project-overview)
2. [Tech Stack](#tech-stack)
3. [Project Structure](#project-structure)
4. [Environment Variables](#environment-variables)
5. [Running with Docker (Recommended)](#running-with-docker-recommended)
6. [Running Manually (Without Docker)](#running-manually-without-docker)
7. [API Summary](#api-summary)
8. [Running Tests](#running-tests)
9. [Test Report](#test-report)
10. [Screenshots](#screenshots)
11. [My AI Usage](#my-ai-usage)

---

## Project Overview

A RESTful API + React SPA that lets users browse events, book tickets, and manage their bookings.
Admins can create, update, and delete events and add seats.

### Key business rules enforced

| Rule | Detail |
|---|---|
| Unique event codes | Duplicate codes on create or update return `409 Conflict` |
| Ticket count | Must be ≥ 1 and ≤ seats available; invalid requests return `422` and seats don't change |
| No past events | Booking a past or already-started event returns `400` |
| Booking record | Stores user, event, tickets, `total_price` (price × tickets at booking time), `booked_at`, `status` |
| Cancellation | Owner only, before event starts, once only; returns seats atomically |
| Overbooking prevention | `SELECT … FOR UPDATE` row-level lock inside the booking transaction |

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2, Alembic |
| Auth | JWT (`python-jose`), bcrypt (`passlib`) |
| Database | PostgreSQL 16 |
| Frontend | React 18, Vite, Tailwind CSS, React Router v6 |
| Testing (BE) | pytest, pytest-cov, httpx |
| Testing (FE) | Vitest, React Testing Library |
| Containers | Docker, Docker Compose |

---

## Project Structure

```
event-ticket-booking/
├── backend/
│   ├── app/
│   │   ├── api/          # Routers + FastAPI deps
│   │   ├── core/         # Config, security helpers
│   │   ├── db/           # SQLAlchemy engine + session
│   │   ├── models/       # ORM models (User, Event, Booking)
│   │   ├── repositories/ # DB access layer
│   │   ├── services/     # Business logic
│   │   └── schemas/      # Pydantic request/response models
│   ├── alembic/          # DB migrations
│   ├── tests/            # pytest test suite
│   └── seed.py           # Seeds admin user on startup
├── frontend/
│   ├── src/
│   │   ├── api/          # Typed axios client
│   │   ├── components/   # Navbar, EventCard, SearchBar, etc.
│   │   ├── context/      # AuthContext (JWT decode, login/logout)
│   │   └── pages/        # Login, Register, Events, MyBookings, Admin
│   └── tests/            # Vitest + RTL tests
├── prompts/              # AI chat history (see prompts/README.md)
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Environment Variables

Copy `.env.example` to `.env` and adjust:

```bash
cp .env.example .env
```

| Variable | Default | Description |
|---|---|---|
| `POSTGRES_HOST` | `db` | Postgres hostname (`localhost` for manual run) |
| `POSTGRES_PORT` | `5432` | Postgres port |
| `POSTGRES_USER` | `postgres` | Postgres user |
| `POSTGRES_PASSWORD` | `postgres` | Postgres password |
| `POSTGRES_DB` | `ticketdb` | Main database name |
| `TEST_POSTGRES_DB` | `ticketdb_test` | Test database name |
| `SECRET_KEY` | *(set this!)* | JWT signing secret — use a long random string |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Token lifetime in minutes |
| `ADMIN_EMAIL` | `admin@example.com` | Seeded admin email |
| `ADMIN_PASSWORD` | `Admin@1234` | Seeded admin password |
| `CORS_ORIGINS` | `http://localhost:5173` | Allowed CORS origins (comma-separated) |

> **Important:** Generate a strong `SECRET_KEY`:
> ```bash
> python -c "import secrets; print(secrets.token_hex(32))"
> ```

---

## Running with Docker (Recommended)

### Prerequisites

- Docker Desktop (or Docker Engine + Compose plugin)

### Steps

```bash
# 1. Clone the repo
git clone <your-repo-url>
cd event-ticket-booking

# 2. Create your .env
cp .env.example .env
# Edit .env — set a strong SECRET_KEY at minimum

# 3. Start everything
docker compose up --build

# Services:
#   Backend API  → http://localhost:8000
#   API Docs     → http://localhost:8000/docs
#   Frontend     → http://localhost:80
#   PostgreSQL   → localhost:5432
```

Alembic migrations run automatically on backend startup.
The admin seed user is created on first startup using `ADMIN_EMAIL` / `ADMIN_PASSWORD`.

**Default admin credentials:**
- Email: `admin@example.com`
- Password: `Admin@1234`

### Stopping

```bash
docker compose down          # stop containers
docker compose down -v       # stop + remove volumes (deletes DB data)
```

---

## Running Manually (Without Docker)

### Prerequisites

- Python 3.12+
- PostgreSQL running locally
- Node.js 20+

### Backend

```bash
cd backend

# Create virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment (set POSTGRES_HOST=localhost in your .env)
cp ../.env.example ../.env

# Run migrations
alembic upgrade head

# Seed admin user
python seed.py

# Start the server
uvicorn app.main:app --reload --port 8000
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
```

### Frontend

```bash
cd frontend

npm install

# Point the frontend at your local backend
echo "VITE_API_BASE_URL=http://localhost:8000" > .env.local

npm run dev
# Frontend: http://localhost:5173
```

---

## API Summary

### Auth (public)

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a new user |
| POST | `/api/auth/login` | Login, returns JWT |

### Events (JWT required)

| Method | Endpoint | Role | Description |
|---|---|---|---|
| GET | `/api/events` | Any | List all upcoming events |
| GET | `/api/events/search` | Any | Search events (name, venue, category, date range, price range) |
| POST | `/api/events` | Admin | Create event |
| PUT | `/api/events/{id}` | Admin | Update event |
| DELETE | `/api/events/{id}` | Admin | Delete event |
| POST | `/api/events/{id}/book` | Any | Book tickets |
| POST | `/api/events/{id}/add-seats` | Admin | Add seats |

### Bookings (JWT required)

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/bookings/me` | My bookings |
| POST | `/api/bookings/{id}/cancel` | Cancel a booking |

**Full interactive docs:** `http://localhost:8000/docs`

---

## Running Tests

### Backend

```bash
cd backend

# Ensure the test DB exists (created automatically by Docker or db-init script)
# For manual runs, create it:
# psql -U postgres -c "CREATE DATABASE ticketdb_test;"

# Run all tests with coverage
pytest

# This runs: pytest -v --tb=short --cov=app --cov-report=term-missing --cov-report=html:htmlcov
# View HTML coverage report:
# Windows: start htmlcov/index.html
# macOS:   open htmlcov/index.html
```

### Frontend

```bash
cd frontend

npm run test:run    # single run (CI)
npm run test        # watch mode
```

---

## Test Report

> **To generate:** run `pytest` in the `backend/` directory and paste the output below.

```
Paste the output of:
  cd backend && pytest

here before submission.
```

**Backend test coverage summary** (fill in after running):

| Module | Statements | Covered | % |
|---|---|---|---|
| `app/api/routes/auth.py` | — | — | — |
| `app/api/routes/events.py` | — | — | — |
| `app/api/routes/bookings.py` | — | — | — |
| `app/services/auth_service.py` | — | — | — |
| `app/services/event_service.py` | — | — | — |
| `app/services/booking_service.py` | — | — | — |
| `app/repositories/*` | — | — | — |
| **Total** | — | — | — |

---

## Screenshots

> Add screenshots before submission. Suggested pages:

| Page | Screenshot |
|---|---|
| Login | *(add screenshot)* |
| Register | *(add screenshot)* |
| Events Dashboard | *(add screenshot)* |
| Book Tickets | *(add screenshot)* |
| My Bookings | *(add screenshot)* |
| Admin Panel | *(add screenshot)* |

---

## My AI Usage

### Tools Used

- **Kiro** (Agentic AI IDE assistant, AWS) — used as a pair-programming partner throughout this entire assessment.

### How I Used Kiro

- **Project scaffolding:** Kiro generated the initial folder structure, Docker Compose configuration, Alembic migration files, and `requirements.txt`.
- **TDD workflow:** I described business rules (e.g. "book tickets with row-level lock, reject past events, enforce ticket count >= 1"), and Kiro wrote the failing tests first, then the implementation to pass them, following the Red-Green-Refactor cycle strictly. Each phase was a separate git commit.
- **Backend architecture:** Kiro proposed the routers → services → repositories layered architecture (SOLID, single responsibility) and generated the full implementation including JWT auth, bcrypt password hashing, SQLAlchemy 2 queries with `select()`, and the `SELECT … FOR UPDATE` locking strategy.
- **Frontend:** Kiro scaffolded the Vite + React + Tailwind app, all pages (Login, Register, Events, MyBookings, Admin), the typed axios API client, AuthContext, and all Vitest + RTL tests.
- **Code review:** After each GREEN commit, Kiro reviewed its own code during the REFACTOR commit — switching legacy `.query()` calls to SQLAlchemy 2 `select()`, extracting reusable exception builders, adding docstrings, and tightening type annotations. No behaviour was changed in refactor commits.
- **Debugging:** When I had questions about implementation details (e.g. how to handle duplicate event codes on update without false positives), Kiro explained the approach and implemented the `code_exists_for_other()` pattern.

### My Contribution

- Reviewed every test before it was written and confirmed it matched the PDF requirements.
- Made decisions on ambiguous requirements (e.g. whether cancelled bookings appear in `GET /bookings/me` — yes, they do).
- Adjusted commit messages and structure.
- Will fill in this section with personal reflection before submission.

### Reflection

<!-- Fill this in yourself before submission. Some prompts:
- What worked well when using AI as a pair programmer?
- Where did you need to override or correct the AI's output?
- How did AI affect your speed vs. the quality of your understanding?
- Would you use this workflow on a production project? Why / why not?
-->
