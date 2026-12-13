# Event Ticket Booking System

A full-stack event ticket booking application built as a TDD kata for the Incubyte assessment.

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

Key business rules enforced:
- Unique event codes across all events
- Ticket count must be ≥ 1 and ≤ seats available
- Cannot book a past or already-started event
- Cancellation only by the owner, only before event start, only once
- Overbooking prevented with row-level DB locks

---

## Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.12, FastAPI, SQLAlchemy 2, Alembic |
| Auth | JWT (python-jose), bcrypt (passlib) |
| Database | PostgreSQL 16 |
| Frontend | React 18, Vite, Tailwind CSS, React Router v6 |
| Testing (BE) | pytest, pytest-cov, httpx |
| Testing (FE) | Vitest, React Testing Library |
| Containers | Docker, Docker Compose |

---

## Project Structure

```
event-ticket-booking/
├── backend/          # FastAPI application
│   ├── app/
│   │   ├── api/      # Routers + dependency injection
│   │   ├── core/     # Config, security helpers
│   │   ├── db/       # SQLAlchemy engine + session
│   │   ├── models/   # ORM models
│   │   ├── repositories/  # DB access layer
│   │   ├── services/ # Business logic
│   │   └── schemas/  # Pydantic request/response models
│   ├── alembic/      # DB migrations
│   ├── tests/        # pytest test suite
│   └── seed.py       # Seeds admin user on startup
├── frontend/         # React SPA
│   └── src/
│       ├── api/      # Typed axios client
│       ├── components/
│       ├── pages/
│       └── context/  # AuthContext
├── prompts/          # AI chat history (see prompts/README.md)
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Environment Variables

Copy `.env.example` to `.env` and adjust as needed:

```bash
cp .env.example .env
```

| Variable | Default | Description |
|---|---|---|
| `POSTGRES_HOST` | `db` | Postgres hostname (use `localhost` for manual run) |
| `POSTGRES_PORT` | `5432` | Postgres port |
| `POSTGRES_USER` | `postgres` | Postgres user |
| `POSTGRES_PASSWORD` | `postgres` | Postgres password |
| `POSTGRES_DB` | `ticketdb` | Main database name |
| `TEST_POSTGRES_DB` | `ticketdb_test` | Test database name |
| `SECRET_KEY` | *(set this!)* | JWT signing secret — use a long random string |
| `ALGORITHM` | `HS256` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | `60` | Token lifetime |
| `ADMIN_EMAIL` | `admin@example.com` | Seeded admin email |
| `ADMIN_PASSWORD` | `Admin@1234` | Seeded admin password |
| `CORS_ORIGINS` | `http://localhost:5173` | Allowed CORS origins (comma-separated) |

---

## Running with Docker (Recommended)

### Prerequisites

- Docker Desktop (or Docker Engine + Compose plugin) installed and running

### Steps

```bash
# 1. Clone and enter the repo
git clone <repo-url>
cd event-ticket-booking

# 2. Create your .env
cp .env.example .env
# Edit .env — at minimum set a strong SECRET_KEY

# 3. Start everything (db + backend + frontend)
docker compose up --build

# Services:
#   Backend API  → http://localhost:8000
#   API Docs     → http://localhost:8000/docs
#   Frontend     → http://localhost:80
#   PostgreSQL   → localhost:5432
```

Migrations run automatically on backend startup.  
The admin seed user is created on first startup using `ADMIN_EMAIL` / `ADMIN_PASSWORD`.

### Stopping

```bash
docker compose down          # stop containers
docker compose down -v       # stop + remove volumes (deletes DB data)
```

---

## Running Manually (Without Docker)

### Backend

```bash
# Prerequisites: Python 3.12+, PostgreSQL running locally

cd backend

# Create and activate a virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables (copy and edit .env.example → .env at repo root,
# then set POSTGRES_HOST=localhost)
# Or export them manually:
export DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/ticketdb

# Run migrations
alembic upgrade head

# Seed admin user
python seed.py

# Start the server
uvicorn app.main:app --reload --port 8000
```

### Frontend

```bash
# Prerequisites: Node.js 20+

cd frontend

npm install

# Create a .env.local pointing to your backend
echo "VITE_API_BASE_URL=http://localhost:8000" > .env.local

npm run dev
# → http://localhost:5173
```

---

## API Summary

### Auth

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/auth/register` | No | Register a new user |
| POST | `/api/auth/login` | No | Login, returns JWT |

### Events

| Method | Endpoint | Auth | Role | Description |
|---|---|---|---|---|
| GET | `/api/events` | JWT | Any | List all upcoming events |
| GET | `/api/events/search` | JWT | Any | Search events |
| POST | `/api/events` | JWT | Admin | Create event |
| PUT | `/api/events/{id}` | JWT | Admin | Update event |
| DELETE | `/api/events/{id}` | JWT | Admin | Delete event |
| POST | `/api/events/{id}/add-seats` | JWT | Admin | Add seats |
| POST | `/api/events/{id}/book` | JWT | Any | Book tickets |

### Bookings

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| GET | `/api/bookings/me` | JWT | My bookings |
| POST | `/api/bookings/{id}/cancel` | JWT | Cancel a booking |

Full interactive docs at `http://localhost:8000/docs`.

---

## Running Tests

### Backend

```bash
cd backend

# Ensure TEST_POSTGRES_DB exists (pytest will create/drop tables automatically)
# Run all tests with coverage
pytest --cov=app --cov-report=term-missing --cov-report=html tests/

# View HTML report
open htmlcov/index.html   # macOS
start htmlcov/index.html  # Windows
```

### Frontend

```bash
cd frontend
npm run test        # watch mode
npm run test:run    # single run (CI)
```

---

## Test Report

<!-- TODO: paste the output of `pytest --cov=app --cov-report=term-missing tests/` here after running -->

```
Test results will be added here after the test suite is complete.
```

---

## Screenshots

<!-- TODO: add screenshots of the running application here -->

| Page | Screenshot |
|---|---|
| Login | *(coming soon)* |
| Events Dashboard | *(coming soon)* |
| Book Tickets | *(coming soon)* |
| My Bookings | *(coming soon)* |
| Admin Panel | *(coming soon)* |

---

## My AI Usage

> **Note to reviewer:** This section will be completed by the author with their personal reflection.

### Tools Used

- **Kiro** (Agentic AI IDE assistant by AWS) — used as a pair-programming partner throughout this assessment.

### How They Were Used

<!-- Fill this in yourself — examples:
- "I used Kiro to scaffold the initial project structure and generate the Alembic migration files."
- "I asked Kiro to write the failing tests first, then reviewed and adjusted them before proceeding to implementation."
- "Kiro generated the Docker Compose configuration; I then adjusted healthcheck timings and volume mounts."
-->

### Reflection

<!-- Fill this in yourself — e.g.:
- What worked well when using AI?
- Where did you need to correct or override the AI's output?
- How did AI affect your speed, confidence, or code quality?
-->
