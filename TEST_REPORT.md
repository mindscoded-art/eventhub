# Test Report — EventHub Event Ticket Booking System

- **Execution Date**: 2026-12-12
- **Operating System**: Windows
- **Python Version**: 3.14.7
- **Node.js / npm Version**: v26.13.0 / 11.12.1

---

## Summary

| Check | Command | Executed | Passed | Failed | Skipped | Status / Coverage |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| Backend API & Concurrency Tests | `.\.venv\Scripts\python -m pytest --cov=app --cov-report=term-missing` | 59 | 59 | 0 | 0 | **91%** (770 statements) |
| Frontend Component & Workflow Tests | `npm test` (`vitest run`) | 12 | 12 | 0 | 0 | **Passed** |
| Frontend Production Build | `npm run build` (`vite build`) | — | — | — | — | **Succeeded** (`dist/` built) |
| Live Full-Stack E2E Smoke Test | Vite (`:5173`) → FastAPI (`:8000`) → SQLite | 13 checks | 13 | 0 | 0 | **Passed** |

---

## 1. Backend Test Suite (`pytest --cov=app --cov-report=term-missing`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.7, pytest-9.2.0, pluggy-1.7.0
rootdir: backend
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.16.0, cov-7.1.0
collecting ... collected 59 items

tests/test_auth.py::TestUserRegistration::test_register_user_success PASSED [  1%]
tests/test_auth.py::TestUserRegistration::test_register_duplicate_email_rejected PASSED [  3%]
tests/test_auth.py::TestUserRegistration::test_register_invalid_email_rejected PASSED [  5%]
tests/test_auth.py::TestUserRegistration::test_register_short_password_rejected PASSED [  6%]
tests/test_auth.py::TestUserRegistration::test_register_cannot_escalate_role_to_admin PASSED [  8%]
tests/test_auth.py::TestUserRegistration::test_register_password_exceeding_bcrypt_72_bytes_rejected_gracefully PASSED [ 10%]
tests/test_auth.py::TestUserLoginAndProfile::test_login_success_returns_jwt_and_user PASSED [ 11%]
tests/test_auth.py::TestUserLoginAndProfile::test_login_wrong_password_returns_401 PASSED [ 13%]
tests/test_auth.py::TestUserLoginAndProfile::test_login_unknown_email_returns_401 PASSED [ 15%]
tests/test_auth.py::TestUserLoginAndProfile::test_login_with_password_exceeding_72_bytes_returns_401_not_500 PASSED [ 16%]
tests/test_auth.py::TestUserLoginAndProfile::test_get_me_authenticated PASSED [ 18%]
tests/test_auth.py::TestUserLoginAndProfile::test_get_me_unauthenticated_returns_401 PASSED [ 20%]
tests/test_auth.py::TestUserLoginAndProfile::test_get_me_invalid_token_returns_401 PASSED [ 22%]
tests/test_bookings.py::TestBookTickets::test_book_tickets_success_updates_seats_and_records_snapshot_price PASSED [ 23%]
tests/test_bookings.py::TestBookTickets::test_book_invalid_ticket_counts_rejected_without_changing_seats PASSED [ 25%]
tests/test_bookings.py::TestBookTickets::test_book_past_event_rejected PASSED [ 27%]
tests/test_bookings.py::TestBookTickets::test_book_nonexistent_event_returns_404 PASSED [ 28%]
tests/test_bookings.py::TestBookTickets::test_book_requires_authentication PASSED [ 30%]
tests/test_bookings.py::TestAddSeats::test_admin_can_add_seats PASSED    [ 32%]
tests/test_bookings.py::TestAddSeats::test_regular_user_cannot_add_seats PASSED [ 33%]
tests/test_bookings.py::TestAddSeats::test_add_seats_invalid_count_rejected PASSED [ 35%]
tests/test_bookings.py::TestAddSeats::test_booking_rolls_back_seat_deduction_when_booking_creation_fails PASSED [ 37%]
tests/test_bookings.py::TestAddSeats::test_monetary_precision_for_decimal_ticket_prices PASSED [ 38%]
tests/test_bookings.py::TestMyBookingsAndCancellation::test_my_bookings_returns_only_current_users_bookings PASSED [ 40%]
tests/test_bookings.py::TestMyBookingsAndCancellation::test_cancel_booking_returns_seats_and_cannot_cancel_twice PASSED [ 42%]
tests/test_bookings.py::TestMyBookingsAndCancellation::test_other_user_or_admin_cannot_cancel_someones_booking PASSED [ 44%]
tests/test_bookings.py::TestMyBookingsAndCancellation::test_cannot_cancel_booking_after_event_starts PASSED [ 45%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_health_check PASSED [ 47%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_boolean_tickets_and_seats_rejected PASSED [ 49%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_booking_all_remaining_seats_marks_sold_out_and_blocks_next PASSED [ 50%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_combined_search_filters_and_delete_event_with_bookings PASSED [ 52%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_seed_initial_data_is_idempotent PASSED [ 54%]
tests/test_concurrency.py::TestConcurrentUniqueness::test_concurrent_duplicate_user_registration_returns_conflict PASSED [ 55%]
tests/test_concurrency.py::TestConcurrentUniqueness::test_concurrent_duplicate_event_creation_returns_conflict PASSED [ 57%]
tests/test_concurrency.py::TestConcurrentUniqueness::test_concurrent_duplicate_event_code_update_returns_conflict PASSED [ 59%]
tests/test_concurrency.py::TestConcurrentInventoryAndCancellation::test_concurrent_bookings_for_last_available_seats_never_overbook PASSED [ 61%]
tests/test_concurrency.py::TestConcurrentInventoryAndCancellation::test_concurrent_seat_additions_do_not_lose_updates PASSED [ 62%]
tests/test_concurrency.py::TestConcurrentInventoryAndCancellation::test_simultaneous_bookings_and_seat_additions_preserve_inventory PASSED [ 64%]
tests/test_concurrency.py::TestConcurrentInventoryAndCancellation::test_concurrent_cancellations_restore_seats_only_once PASSED [ 66%]
tests/test_events.py::TestEventsAuthorization::test_list_events_requires_authentication PASSED [ 67%]
tests/test_events.py::TestEventsAuthorization::test_search_events_requires_authentication PASSED [ 69%]
tests/test_events.py::TestEventsAuthorization::test_create_event_forbidden_for_regular_user PASSED [ 71%]
tests/test_events.py::TestEventsAuthorization::test_update_event_forbidden_for_regular_user PASSED [ 72%]
tests/test_events.py::TestEventsAuthorization::test_delete_event_forbidden_for_regular_user PASSED [ 74%]
tests/test_events.py::TestEventsCrudAndRules::test_admin_create_event_success PASSED [ 76%]
tests/test_events.py::TestEventsCrudAndRules::test_duplicate_event_code_on_create_rejected PASSED [ 77%]
tests/test_events.py::TestEventsCrudAndRules::test_list_events_returns_only_upcoming_sorted PASSED [ 79%]
tests/test_events.py::TestEventsCrudAndRules::test_update_event_success_including_same_code PASSED [ 81%]
tests/test_events.py::TestEventsCrudAndRules::test_update_event_with_another_events_code_rejected PASSED [ 83%]
tests/test_events.py::TestEventsCrudAndRules::test_delete_event_success_and_missing_returns_404 PASSED [ 84%]
tests/test_events.py::TestEventsCrudAndRules::test_invalid_event_price_or_seats_rejected PASSED [ 86%]
tests/test_events.py::TestEventsCrudAndRules::test_update_event_rejects_explicit_null_values_without_mutating_record PASSED [ 88%]
tests/test_events.py::TestEventSearch::test_search_by_name_venue_category_price_and_date_range PASSED [ 89%]
tests/test_events.py::TestEventSearch::test_search_rejects_invalid_price_and_date_ranges PASSED [ 91%]
tests/test_security_config.py::TestJwtAndConfigSecurity::test_expired_jwt_token_rejected PASSED [ 93%]
tests/test_security_config.py::TestJwtAndConfigSecurity::test_tampered_jwt_signature_rejected PASSED [ 94%]
tests/test_security_config.py::TestJwtAndConfigSecurity::test_settings_requires_explicit_strong_secret_key PASSED [ 96%]
tests/test_security_config.py::TestJwtAndConfigSecurity::test_startup_initializes_tables_without_seeding_demo_admin_by_default PASSED [ 98%]
tests/test_security_config.py::TestJwtAndConfigSecurity::test_startup_seeds_demo_data_only_when_explicitly_enabled PASSED [100%]

=============================== tests coverage ================================
Name                                     Stmts   Miss  Cover   Missing
----------------------------------------------------------------------
app\api\deps.py                             29      2    93%   27, 34
app\api\routes\auth.py                      21      0   100%
app\api\routes\bookings.py                  20      0   100%
app\api\routes\events.py                    46      0   100%
app\core\config.py                          33      6    82%   33, 40-45
app\core\datetime_utils.py                   7      0   100%
app\core\exceptions.py                      18      0   100%
app\core\security.py                        26      1    96%   14
app\db\base.py                               2      0   100%
app\db\create_admin.py                      35     35     0%   1-54
app\db\seed.py                              18      0   100%
app\db\session.py                           20      4    80%   33-37
app\main.py                                 37      0   100%
app\models\__init__.py                       4      0   100%
app\models\booking.py                       18      0   100%
app\models\event.py                         19      0   100%
app\models\user.py                          13      0   100%
app\repositories\booking_repository.py      26      3    88%   50-52
app\repositories\event_repository.py        95     12    87%   83-85, 98-101, 109-111, 136-137
app\repositories\user_repository.py         23      0   100%
app\schemas\auth.py                         31      1    97%   23
app\schemas\booking.py                      19      0   100%
app\schemas\event.py                        91      3    97%   12, 26, 32
app\services\auth_service.py                20      0   100%
app\services\booking_service.py             60      2    97%   70, 79
app\services\event_service.py               39      1    97%   60
----------------------------------------------------------------------
TOTAL                                      770     70    91%
======================= 59 passed, 1 warning in 35.81s ========================
```

---

## 2. Frontend Test Suite (`npm test`) & Production Build (`npm run build`)

```text
> eventhub-frontend@1.0.0 test
> vitest run

 ✓ src/App.test.jsx (12 tests) 809ms

 Test Files  1 passed (1)
      Tests  12 passed (12)
   Duration  3.55s

> eventhub-frontend@1.0.0 build
> vite build

✓ 1587 modules transformed.
dist/index.html                   0.79 kB │ gzip:  0.45 kB
dist/assets/index-DobAQm9m.css   42.22 kB │ gzip:  7.22 kB
dist/assets/index-CyJfOwPE.js   270.18 kB │ gzip: 81.31 kB
✓ built in 3.41s
```

---

## 3. Live Full-Stack E2E Smoke Test

Executed against live `uvicorn` (`127.0.0.1:8000`) + Vite dev proxy (`127.0.0.1:5173`) backed by an isolated temporary SQLite file with `SEED_DEMO_DATA=true`:

1. User registration (`POST /api/auth/register`) — `201 Created`
2. User login (`POST /api/auth/login`) — `200 OK`
3. Admin login (`POST /api/auth/login`) — `200 OK`
4. Event creation (`POST /api/events`) — `201 Created`
5. Event searching (`GET /api/events/search`) — `200 OK`
6. Ticket booking (`POST /api/events/{id}/book`, `tickets=3`, `ticket_price=1250.50`) — `201 Created`, `total_price=3751.5`
7. Seat inventory verification (`GET /api/events`) — `40 -> 37` seats
8. My Bookings (`GET /api/bookings/me`) — `200 OK`, status `confirmed`
9. Booking cancellation (`POST /api/bookings/{id}/cancel`) — `200 OK`, status `cancelled`
10. Seat restoration (`GET /api/events`) — `37 -> 40` seats
11. Admin seat addition (`POST /api/events/{id}/add-seats`, `seats=25`) — `200 OK`, `40 -> 65` seats
12. Event update (`PUT /api/events/{id}`) — `200 OK`
13. Event deletion policy — `DELETE` on booked event rejected with `409 Conflict`; `DELETE` on unbooked event succeeded with `204 No Content`

---

## 4. Known Limitations

- `backend/app/db/create_admin.py` is a standalone CLI helper (`0%` automated coverage).
- Live Chrome UI screenshots could not be captured automatically because Chrome remote debugging (`chrome://inspect/#remote-debugging`) was disabled in the local browser environment; frontend UI workflows were verified through Vitest + React Testing Library (`12` tests) and live Vite proxy HTTP smoke tests.
