# EventHub — Event Ticket Booking System

A full-stack **Event Ticket Booking System** built for the Incubyte TDD Kata using **FastAPI**, **SQLAlchemy**, **SQLite**, **React**, **Vite**, and **Tailwind CSS**, developed with **Test-Driven Development (Red–Green–Refactor)** and a clean **Repository–Service–Router** architecture.

---

## Table of Contents

- [Project Objective](#project-objective)
- [Core Features](#core-features)
- [Technology Stack](#technology-stack)
- [Architecture & Directory Structure](#architecture--directory-structure)
- [Prerequisites](#prerequisites)
- [Local Setup & Running Instructions (Windows PowerShell)](#local-setup--running-instructions-windows-powershell)
- [Environment Configuration & Admin Access](#environment-configuration--admin-access)
- [API Endpoints](#api-endpoints)
- [Business Rules & Design Decisions](#business-rules--design-decisions)
- [Testing & Actual Results](#testing--actual-results)
- [Application Screenshots](#application-screenshots)
- [Known Limitations](#known-limitations)
- [My AI Usage](#my-ai-usage)

---

## Project Objective

Design, build, and test a full-stack Event Ticket Booking System covering RESTful API design, relational database persistence, JWT authentication and role-based authorization, transactional ticket inventory management, a responsive React SPA, and disciplined TDD workflows.

---

## Core Features

- **User Authentication**: Registration and login with bcrypt password hashing (`<= 72` UTF-8 bytes) and JWT Bearer authentication (`HS256`).
- **Event Discovery & Search**: View upcoming events and filter by name, venue, category, date range, and price range.
- **Ticket Booking & Cancellation**: Select ticket quantities with live price totals, automatic disabling for sold-out or started events, personal booking history (`My Bookings`), and owner-only cancellation prior to event start.
- **Admin Event Studio**: Role-protected forms and controls for creating, updating, and deleting eligible events, plus adding available seats.

---

## Technology Stack

- **Backend**: Python 3.14, FastAPI, SQLAlchemy 2.x, Pydantic v2, Pydantic Settings, PyJWT, bcrypt, Uvicorn
- **Database**: File-backed SQLite (`event_booking.db`, configurable via `DATABASE_URL`) with `PRAGMA foreign_keys=ON` and `PRAGMA journal_mode=WAL`
- **Frontend**: React 19, Vite 7, Tailwind CSS v4, Lucide React
- **Testing**: `pytest`, `pytest-cov`, `httpx` (backend); `vitest`, `@testing-library/react`, `@testing-library/jest-dom`, `jsdom` (frontend)

---

## Architecture & Directory Structure

The backend follows a **Repository–Service–Router** separation of concerns:

```text
tdd project/
├── README.md
├── TEST_REPORT.md
├── .gitignore
├── docs/screenshots/              # Manual UI screenshots for submission
├── prompts/                       # Raw exported AI chat histories
├── backend/
│   ├── .env.example
│   ├── pytest.ini
│   ├── requirements.txt
│   ├── app/
│   │   ├── main.py                # FastAPI app factory & lifespan initialization
│   │   ├── core/                  # Config, JWT/bcrypt security, exceptions, UTC utils
│   │   ├── db/                    # SQLAlchemy Base, session, seed, create_admin CLI
│   │   ├── models/                # User, Event, Booking ORM models + DB constraints
│   │   ├── schemas/               # Pydantic v2 request/response validation schemas
│   │   ├── repositories/          # SQL queries & atomic SQL UPDATE operations
│   │   ├── services/              # AuthService, EventService, BookingService
│   │   └── api/                   # Dependency injection & route handlers
│   └── tests/
│       ├── conftest.py            # Isolated file-backed SQLite fixtures & test JWT secret
│       ├── test_auth.py
│       ├── test_events.py
│       ├── test_bookings.py
│       ├── test_business_rules.py
│       ├── test_concurrency.py
│       └── test_security_config.py
└── frontend/
    ├── .env.example
    ├── index.html
    ├── package.json
    ├── package-lock.json
    ├── vite.config.js             # Dev server & /api proxy to 127.0.0.1:8000
    └── src/
        ├── api/client.js          # Configurable VITE_API_BASE_URL fetch wrapper
        ├── components/            # AuthView, Navbar, SearchFilterBar, EventCard, BookTicketsModal, MyBookingsView, AdminStudioView
        ├── App.jsx
        └── App.test.jsx           # Vitest behavioral workflow tests
```

---

## Prerequisites

Tested on:
- **Python**: `3.14.7` (use the tested version for reproducibility)
- **Node.js**: `v26.13.0` (use the tested version for reproducibility) & **npm** `11.12.1`
- **Git**: `2.56.0`

---

## Local Setup & Running Instructions (Windows PowerShell)

### 1. Backend Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend\.env` and set a strong `SECRET_KEY` (at least 32 characters). Generate one locally with `python -c "import secrets; print(secrets.token_hex(32))"`. Do not commit the `.env` file. For local evaluation with sample events and demo accounts, set `SEED_DEMO_DATA=true`.

Initialize and start the backend API:
```powershell
.\.venv\Scripts\python -m uvicorn app.main:app --reload --port 8000
```
- Backend API: `http://127.0.0.1:8000`
- Swagger UI: `http://127.0.0.1:8000/docs`

> Database tables are created automatically on startup regardless of `SEED_DEMO_DATA`.
>
> **Initialising a Clean Database**: If you are upgrading from an earlier local `backend\event_booking.db` created before the `NUMERIC(10, 2)` and `CHECK`/`RESTRICT` constraints were added, stop the backend and back up the old `.db` file (and any associated WAL/SHM files if present) before creating a fresh database (e.g., `Move-Item event_booking.db event_booking.db.bak`) and restart `uvicorn` (or run `.\.venv\Scripts\python -c "from app.db.base import Base; from app.db.session import engine; from app import models; Base.metadata.create_all(bind=engine)"`) to create a fresh schema with all constraints.

### 2. Frontend Setup

Open a second PowerShell terminal:
```powershell
cd frontend
npm ci
Copy-Item .env.example .env
npm run dev
```
- Frontend SPA: `http://localhost:5173` (requests to `/api/*` are proxied to `http://127.0.0.1:8000` by [vite.config.js](./frontend/vite.config.js)).

---

## Environment Configuration & Admin Access

### Backend Variables (`backend/.env.example`)
| Variable | Required | Default | Description |
| :--- | :---: | :--- | :--- |
| `DATABASE_URL` | No | `sqlite:///./event_booking.db` | SQLAlchemy database URL |
| `SECRET_KEY` | **Yes** | — | JWT signing secret (minimum 32 chars; startup fails if missing/short) |
| `ALGORITHM` | No | `HS256` | JWT signing algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | No | `120` | Token expiration lifetime in minutes |
| `CORS_ORIGINS` | No | `http://localhost:5173,http://127.0.0.1:5173` | Allowed CORS origins |
| `SEED_DEMO_DATA` | No | `false` | Seeds sample events & demo accounts only when `true` |

### Frontend Variables (`frontend/.env.example`)
- `VITE_API_BASE_URL=/api` (override with full backend URL in standalone production deployments).

### Administrator Access
- **Option A — Secure CLI Creation (Recommended outside local demo mode)**:
  ```powershell
  cd backend
  .\.venv\Scripts\python -m app.db.create_admin --name "Admin Name" --email "admin@yourdomain.com"
  ```
  *(You will be prompted securely for the password.)*
- **Option B — Local Assessment Demo Mode**:
  Set `SEED_DEMO_DATA=true` in `backend\.env`. On startup, the app seeds 5 upcoming events and two demo accounts:
  - **Admin**: `admin@eventhub.com` / `Admin@123`
  - **User**: `suyash@eventhub.com` / `User@123`

---

## API Endpoints

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Public | Register a new standard user (`role="user"` enforced) |
| `POST` | `/api/auth/login` | Public | Authenticate credentials and return JWT |
| `GET` | `/api/auth/me` | Authenticated | Return current user profile |
| `POST` | `/api/events` | Admin | Create a new event |
| `GET` | `/api/events` | Authenticated | List upcoming events (`include_past=true` honored for admins only) |
| `GET` | `/api/events/search` | Authenticated | Filter by `name`, `venue`, `category`, `start_date`, `end_date`, `min_price`, `max_price` |
| `PUT` | `/api/events/{id}` | Admin | Partial/full update (rejects explicit `null` fields) |
| `DELETE` | `/api/events/{id}` | Admin | Delete an eligible event (no existing bookings) |
| `POST` | `/api/events/{id}/book` | Authenticated | Book tickets (`{"tickets": 2}`) |
| `POST` | `/api/events/{id}/add-seats` | Admin | Atomically add seats (`{"seats": 50}`) |
| `GET` | `/api/bookings/me` | Authenticated | List logged-in user's bookings |
| `POST` | `/api/bookings/{id}/cancel` | Owner | Cancel booking before event start and restore seats |

---

## Business Rules & Design Decisions

1. **Unique Event Codes**: `event_code` is trimmed and uppercased, enforced at both service and DB unique-index levels, with explicit `IntegrityError` rollback returning `409 Conflict`.
2. **Strict Input Validation**: Ticket quantities and seat counts use `StrictInt` (`>= 1` for bookings/additions, `>= 0` for event capacity), rejecting floats and booleans. `EventUpdate` preserves omitted fields while rejecting explicit `null` values (`422 Unprocessable Entity`). Search rejects non-finite prices and validates `min_price <= max_price` and `start_date <= end_date`.
3. **Atomic Concurrency & Transactions**:
   - **Ticket Booking**: Uses conditional SQL `UPDATE events SET seats_available = seats_available - :tickets WHERE id = :id AND seats_available >= :tickets` followed by booking insertion inside one transaction; any failure rolls back the seat deduction.
   - **Concurrent Event Edits**: Booking and cancellation use an immediate SQLite write transaction where applicable, with SQL-level event-start guards and a booking price consistency check. The admin edit form submits only changed metadata and leaves inventory management to the add-seats action.
   - **Seat Addition**: Uses atomic SQL `UPDATE events SET seats_available = seats_available + :seats` to prevent lost updates under concurrent additions or simultaneous bookings.
   - **Booking Cancellation**: Atomically transitions `status` (`WHERE id = :id AND user_id = :uid AND status = 'confirmed'`) and increments `seats_available` in a single transaction, preventing double seat restoration under concurrent cancel calls.
4. **Event Deletion Policy (Preserving Booking History)**: Events with existing bookings (confirmed or cancelled) cannot be deleted (`409 Conflict`), reinforced with `ForeignKey("events.id", ondelete="RESTRICT")`. Unbooked events can be deleted (`204 No Content`). This avoids silently wiping user booking history while keeping the domain model simple.
5. **Monetary Precision**: Prices and booking totals are stored as `Numeric(10, 2)` and calculated using `Decimal` (`ROUND_HALF_UP`), preserving historical booking totals to two decimal places even if an admin updates an event's ticket price later.

---

## Testing & Actual Results

### Commands
```powershell
# Backend tests + coverage
cd backend
.\.venv\Scripts\python -m pytest --cov=app --cov-report=term-missing

# Frontend tests & production build
cd ../frontend
npm test
npm run build
```

### Recorded Test Results (2026-12-12)
- **Backend (`pytest`)**: **65 / 65 passed**, **91% coverage** across auth, events CRUD/search, validation regressions, security config, schema constraint checks, and multi-threaded SQLite concurrency suites.
- **Frontend (`vitest`)**: **13 / 13 passed** covering login, registration, error handling, search & filter persistence, ticket quantity/total price calculation, Escape-key/focus accessibility, duplicate-submit prevention, cancellation, admin operations, partial metadata edit protection, and 401 session expiry handling.
- **Production Build (`vite build`)**: Succeeded (`dist/` generated).
- **Live Full-Stack Smoke Test**: Executed 13 end-to-end checks through Vite (`127.0.0.1:5173`) → FastAPI (`127.0.0.1:8000`) → SQLite prior to the final partial-edit & search-NaN polish; all 13 passed (automated backend/frontend suites were re-run after the final edits).

These results are recorded in [TEST_REPORT.md](./TEST_REPORT.md). The full-stack smoke test preceded the final fixes; the automated suites and production build were run again afterward, as reported in the project records.

---

## Application Screenshots

### 1. Login & Demo Credentials
![EventHub Login Page](docs/screenshots/Screenshot%20(78).png)

### 2. Upcoming Events Dashboard & Filters (User View)
![Upcoming Events Dashboard](docs/screenshots/Screenshot%20(79).png)

### 3. My Bookings & Cancellation State
![My Bookings Page](docs/screenshots/Screenshot%20(80).png)

### 4. Authenticated Admin Dashboard
![Admin Dashboard Navigation](docs/screenshots/Screenshot%20(81).png)

### 5. Admin Event Studio (Create, Edit, Delete & Add Seats)
![Admin Event Studio](docs/screenshots/Screenshot%20(82).png)

---

## Known Limitations

- SQLite with WAL mode is suitable for this local, single-node application. A multi-instance deployment would require reviewing database and transaction behaviour, and potentially migrating to a client-server database such as PostgreSQL.
- `backend/app/db/create_admin.py` is an interactive CLI utility and does not have automated CLI tests.
- Automated browser screenshot capture was unavailable; the README references manually captured application screenshots.

---

## My AI Usage

### AI Tools Used
- **Antigravity (Google Gemini)**: Used for initial TDD project scaffolding, test authoring, FastAPI/SQLAlchemy/React implementation, concurrency fixes, security configuration, and automated verification.
- **ChatGPT**: Used as an independent code and assessment reviewer to audit the initial implementation against the Incubyte TDD Kata requirements and identify edge-case, concurrency, validation, security, and frontend workflow gaps.

### How Each AI Tool Contributed
1. **Initial Build (Antigravity)**: Designed the Repository–Service–Router architecture, implemented Red–Green–Refactor backend cycles (`Auth`, `Events`, `Bookings`), and built the React + Tailwind CSS SPA.
2. **Audit & Hardening Plan (ChatGPT)**: Flagged critical edge cases and hardening items including `EventUpdate` explicit `null` handling, bcrypt's 72-byte limit, concurrent registration/event-code race conditions, atomic seat additions and booking cancellations, transaction rollback on booking failure, `Numeric(10, 2)` / `Decimal` monetary precision, event deletion history preservation, environment-based `SECRET_KEY` / `SEED_DEMO_DATA`, and expanded frontend error/a11y/filter-persistence handling.
3. **TDD Fix Implementation (Antigravity)**: Reproduced each backend defect with failing regression/concurrency tests first (Red commits), implemented minimal targeted fixes (Green commits), expanded frontend Vitest coverage, and verified everything via pytest, vitest, Vite build, and a live 13-step full-stack smoke test.

### Accepted vs. Modified Suggestions
- **Accepted**: Enforced `StrictInt`, explicit `null` rejection in `EventUpdate`, `Numeric(10, 2)` + `Decimal`, atomic SQL updates for `add_seats` and `cancel_booking`, transaction rollback on booking creation failure, mandatory `SECRET_KEY` from environment, and `SEED_DEMO_DATA=false` default.
- **Modified for Simplicity & API Compatibility**:
  - Kept numeric JSON fields serialized as numbers (`float`) while computing and persisting with `Decimal` / `Numeric(10, 2)` so existing API consumers and frontend currency formatting remained compatible without introducing unnecessary currency-object DTO complexity.
  - Chose preventing deletion of events that have existing bookings (`409 Conflict` + `ondelete="RESTRICT"`) over soft-delete flags so queries and schemas stayed clean and understandable.

### Impact on Workflow & Limitations Encountered
- Writing failing regression and multi-threaded concurrency tests before changing production code caught real issues immediately (such as `add_seats` losing 50 of 80 concurrent seats and concurrent cancellations restoring seats 6 times).
- **Issues Encountered**:
  - `bcrypt` 5.1.0 raised an unhandled `ValueError` for passwords exceeding 72 UTF-8 bytes, resolved with schema validation and a byte-length guard in `verify_password`.
  - Node.js v26 + `jsdom` lacked `localStorage` without `--localstorage-file`, resolved with an isolated storage shim in `frontend/src/test/setup.js`.
  - Automated browser screenshots could not run because Chrome remote debugging was inactive on the host machine.

### Personal Reflection

I used Antigravity to develop EventHub and ChatGPT to review the implementation against the assessment requirements. The review helped identify issues beyond the basic working features, particularly concurrent ticket bookings, cancellation, input validation and secure configuration. The subsequent improvement cycles showed how regression tests can guide targeted fixes rather than requiring a complete rewrite.

AI assistance accelerated implementation and debugging, but generated code and reported results still need to be checked. This project reinforced the importance of understanding database transactions, authorization, and the reasoning behind tests when working with AI-assisted software development.

### AI Conversation History

The `prompts/` directory is designated for the original AI conversation records or public conversation share links used during the assessment. These records should be retained in their original format without summarisation or reconstruction, with only permitted sensitive information redacted. This README describes AI usage and is not a substitute for the original conversation records.
