# EventHub — Event Ticket Booking System (TDD Kata)

A full-stack **Event Ticket Booking System** built with **FastAPI**, **SQLAlchemy**, **SQLite**, **React**, and **Tailwind CSS**, developed following strict **Test-Driven Development (Red–Green–Refactor)** and clean SOLID architecture.

---

## Table of Contents

- [Project Overview & Architecture](#project-overview--architecture)
- [Core Business Rules Implemented](#core-business-rules-implemented)
- [API Endpoints](#api-endpoints)
- [Local Setup & Running Instructions](#local-setup--running-instructions)
- [Demo Accounts](#demo-accounts)
- [Testing & Test Report](#testing--test-report)
- [Screenshots](#screenshots)
- [My AI Usage](#my-ai-usage)

---

## Project Overview & Architecture

### Tech Stack
- **Backend**: Python 3.14, FastAPI, SQLAlchemy 2.x, Pydantic v2, PyJWT, bcrypt, Uvicorn
- **Database**: File-backed SQLite (`event_booking.db`, configurable via `DATABASE_URL`) with foreign-key enforcement (`PRAGMA foreign_keys=ON`)
- **Frontend**: React 19, Vite, Tailwind CSS v4, Lucide Icons
- **Testing**: `pytest`, `pytest-cov`, `httpx` (backend — 41 tests, 96% coverage); `vitest`, `@testing-library/react`, `jsdom` (frontend — 5 tests)

### Clean Architecture (SOLID)
- `app/models/` — SQLAlchemy ORM models (`User`, `Event`, `Booking`)
- `app/schemas/` — Pydantic v2 request/response schemas with strict validation
- `app/repositories/` — Data-access layer isolating SQL queries and atomic seat deductions
- `app/services/` — Business rule orchestration (`AuthService`, `EventService`, `BookingService`)
- `app/api/routes/` — Thin HTTP route handlers & JWT/admin dependency injection

---

## Core Business Rules Implemented

1. **Unique Event Code**: `event_code` is normalized and enforced as unique on both creation and updates (`409 Conflict` if duplicated).
2. **Strict Ticket Validation**: Ticket counts must be strict positive whole numbers (`>= 1`, rejecting floats/booleans/zero/negatives) and cannot exceed `seats_available`. Invalid requests never mutate `seats_available`.
3. **No Past Bookings**: Events whose `date_time` has already passed cannot be booked.
4. **Immutable Booking Price Snapshot**: Every booking records `user_id`, `event_id`, `tickets`, `total_price` (`ticket_price * tickets` at booking time), `booked_at`, and `status` (`confirmed` / `cancelled`). Subsequent event price edits do not alter past bookings.
5. **Safe Cancellation**: Only the booking owner can cancel (`403 Forbidden` for any other user), only before the event starts, and never twice (`409 Conflict` on repeat cancellation). Cancelling restores the booked tickets back to `seats_available`.
6. **Role-Based Access Control**: JWT Bearer authentication secures all event and booking routes; creating/updating/deleting events and adding seats require the `admin` role.

---

## API Endpoints

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/auth/register` | Public | Register a new standard user account |
| `POST` | `/api/auth/login` | Public | Authenticate and receive JWT access token |
| `GET` | `/api/auth/me` | Authenticated | Fetch current user profile |
| `POST` | `/api/events` | Admin | Create a new event |
| `GET` | `/api/events` | Authenticated | List all upcoming events |
| `GET` | `/api/events/search` | Authenticated | Search by `name`, `venue`, `category`, `start_date`, `end_date`, `min_price`, `max_price` |
| `PUT` | `/api/events/{id}` | Admin | Update event details |
| `DELETE` | `/api/events/{id}` | Admin | Delete an event |
| `POST` | `/api/events/{id}/book` | Authenticated | Book tickets (`{"tickets": 2}`) |
| `POST` | `/api/events/{id}/add-seats` | Admin | Add seat inventory (`{"seats": 50}`) |
| `GET` | `/api/bookings/me` | Authenticated | View logged-in user's bookings |
| `POST` | `/api/bookings/{id}/cancel` | Owner | Cancel booking and restore seats |

---

## Local Setup & Running Instructions

### Prerequisites
- Python 3.11+ (tested on Python 3.14)
- Node.js 20+ & npm

### 1. Backend Setup & Run
```bash
cd backend
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1
# macOS / Linux
# source .venv/bin/activate

pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```
- Backend API runs at `http://127.0.0.1:8000`
- Interactive Swagger docs available at `http://127.0.0.1:8000/docs`

### 2. Frontend Setup & Run
```bash
cd frontend
npm install
npm run dev
```
- Frontend SPA runs at `http://127.0.0.1:5173` (Vite proxies `/api/*` requests directly to `http://127.0.0.1:8000`).

---

## Demo Accounts

On first startup, the backend automatically seeds sample upcoming events and two demo accounts:

| Role | Email | Password |
| :--- | :--- | :--- |
| **Admin** | `admin@eventhub.com` | `Admin@123` |
| **Standard User** | `suyash@eventhub.com` | `User@123` |

---

## Testing & Test Report

Run backend tests with coverage:
```bash
cd backend
.\.venv\Scripts\python -m pytest --cov=app --cov-report=term-missing
```

Run frontend component tests:
```bash
cd frontend
npm test
```

See the full detailed execution output in [TEST_REPORT.md](./TEST_REPORT.md).

---

## Screenshots

Store UI screenshots in [`docs/screenshots/`](./docs/screenshots/) after running the application locally:
- `docs/screenshots/01-auth-login.png` — Login & Registration view with demo credential helper
- `docs/screenshots/02-upcoming-events.png` — Upcoming Events dashboard with Search & Filter bar
- `docs/screenshots/03-book-tickets-modal.png` — Ticket quantity selector & live price calculation modal
- `docs/screenshots/04-my-bookings.png` — My Bookings view with status badges and Cancel action
- `docs/screenshots/05-admin-studio.png` — Admin Studio for creating, editing, deleting events, and adding seats

---

## My AI Usage

### AI Tools Used
- **Antigravity (Google Gemini)**: Used as an AI pair-programming assistant throughout design, TDD test authoring, backend/frontend implementation, and refactoring.

### How I Used AI
1. **Architecture & TDD Planning**: Used Antigravity to break down the kata requirements into clean Repository–Service–Router layers and plan four Red–Green–Refactor backend cycles (`Auth` → `Events CRUD & Search` → `Bookings & Business Rules` → `Refactoring & Edge Cases`).
2. **Test-First Authoring**: Generated comprehensive `pytest` integration tests before writing production modules, verifying failing Red states prior to implementation.
3. **Implementation & Edge-Case Hardening**: Built FastAPI endpoints, strict Pydantic validators (rejecting booleans/floats for ticket counts), UTC datetime normalization for SQLite, atomic conditional seat updates, and the React + Tailwind CSS SPA with Vitest component tests.
4. **Verification**: Ran automated test suites (`41` backend tests at `96%` coverage, `5` frontend tests) and a live end-to-end Vite-to-FastAPI smoke test.

### Reflection on AI Impact
Using AI in a strict Red–Green–Refactor workflow kept velocity high without sacrificing correctness. Writing tests first forced clear API contracts and caught subtle edge cases early—such as preventing SQLite naive/aware datetime comparison issues, rejecting boolean inputs as integers in Pydantic, and enforcing atomic seat deduction. The main discipline required was reviewing every generated business rule against the kata specification and maintaining small, narrative TDD commits.
