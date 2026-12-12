# Test Report — EventHub Event Ticket Booking System

## Summary

| Suite | Framework | Total Tests | Passed | Failed | Coverage |
| :--- | :--- | :---: | :---: | :---: | :---: |
| Backend API (`backend/tests`) | `pytest` + `pytest-cov` | 41 | 41 | 0 | **96%** |
| Frontend SPA (`frontend/src`) | `vitest` + React Testing Library | 5 | 5 | 0 | — |
| Live Full-Stack E2E Smoke Check | `httpx` via Vite proxy → FastAPI → SQLite | 1 | 1 | 0 | — |

---

## Backend Test Suite (`pytest --cov=app --cov-report=term-missing`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.7, pytest-9.2.0, pluggy-1.7.0
rootdir: backend
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.16.0, cov-7.1.0
collecting ... collected 41 items

tests/test_auth.py::TestUserRegistration::test_register_user_success PASSED [  2%]
tests/test_auth.py::TestUserRegistration::test_register_duplicate_email_rejected PASSED [  4%]
tests/test_auth.py::TestUserRegistration::test_register_invalid_email_rejected PASSED [  7%]
tests/test_auth.py::TestUserRegistration::test_register_short_password_rejected PASSED [  9%]
tests/test_auth.py::TestUserRegistration::test_register_cannot_escalate_role_to_admin PASSED [ 12%]
tests/test_auth.py::TestUserLoginAndProfile::test_login_success_returns_jwt_and_user PASSED [ 14%]
tests/test_auth.py::TestUserLoginAndProfile::test_login_wrong_password_returns_401 PASSED [ 17%]
tests/test_auth.py::TestUserLoginAndProfile::test_login_unknown_email_returns_401 PASSED [ 19%]
tests/test_auth.py::TestUserLoginAndProfile::test_get_me_authenticated PASSED [ 21%]
tests/test_auth.py::TestUserLoginAndProfile::test_get_me_unauthenticated_returns_401 PASSED [ 24%]
tests/test_auth.py::TestUserLoginAndProfile::test_get_me_invalid_token_returns_401 PASSED [ 26%]
tests/test_bookings.py::TestBookTickets::test_book_tickets_success_updates_seats_and_records_snapshot_price PASSED [ 29%]
tests/test_bookings.py::TestBookTickets::test_book_invalid_ticket_counts_rejected_without_changing_seats PASSED [ 31%]
tests/test_bookings.py::TestBookTickets::test_book_past_event_rejected PASSED [ 34%]
tests/test_bookings.py::TestBookTickets::test_book_nonexistent_event_returns_404 PASSED [ 36%]
tests/test_bookings.py::TestBookTickets::test_book_requires_authentication PASSED [ 39%]
tests/test_bookings.py::TestAddSeats::test_admin_can_add_seats PASSED    [ 41%]
tests/test_bookings.py::TestAddSeats::test_regular_user_cannot_add_seats PASSED [ 43%]
tests/test_bookings.py::TestAddSeats::test_add_seats_invalid_count_rejected PASSED [ 46%]
tests/test_bookings.py::TestMyBookingsAndCancellation::test_my_bookings_returns_only_current_users_bookings PASSED [ 48%]
tests/test_bookings.py::TestMyBookingsAndCancellation::test_cancel_booking_returns_seats_and_cannot_cancel_twice PASSED [ 51%]
tests/test_bookings.py::TestMyBookingsAndCancellation::test_other_user_or_admin_cannot_cancel_someones_booking PASSED [ 53%]
tests/test_bookings.py::TestMyBookingsAndCancellation::test_cannot_cancel_booking_after_event_starts PASSED [ 56%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_health_check PASSED [ 58%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_boolean_tickets_and_seats_rejected PASSED [ 60%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_booking_all_remaining_seats_marks_sold_out_and_blocks_next PASSED [ 63%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_combined_search_filters_and_delete_event_with_bookings PASSED [ 65%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_seed_initial_data_is_idempotent PASSED [ 68%]
tests/test_events.py::TestEventsAuthorization::test_list_events_requires_authentication PASSED [ 70%]
tests/test_events.py::TestEventsAuthorization::test_search_events_requires_authentication PASSED [ 73%]
tests/test_events.py::TestEventsAuthorization::test_create_event_forbidden_for_regular_user PASSED [ 75%]
tests/test_events.py::TestEventsAuthorization::test_update_event_forbidden_for_regular_user PASSED [ 78%]
tests/test_events.py::TestEventsAuthorization::test_delete_event_forbidden_for_regular_user PASSED [ 80%]
tests/test_events.py::TestEventsCrudAndRules::test_admin_create_event_success PASSED [ 82%]
tests/test_events.py::TestEventsCrudAndRules::test_duplicate_event_code_on_create_rejected PASSED [ 85%]
tests/test_events.py::TestEventsCrudAndRules::test_list_events_returns_only_upcoming_sorted PASSED [ 87%]
tests/test_events.py::TestEventsCrudAndRules::test_update_event_success_including_same_code PASSED [ 90%]
tests/test_events.py::TestEventsCrudAndRules::test_update_event_with_another_events_code_rejected PASSED [ 92%]
tests/test_events.py::TestEventsCrudAndRules::test_delete_event_success_and_missing_returns_404 PASSED [ 95%]
tests/test_events.py::TestEventsCrudAndRules::test_invalid_event_price_or_seats_rejected PASSED [ 97%]
tests/test_events.py::TestEventSearch::test_search_by_name_venue_category_price_and_date_range PASSED [100%]

=============================== tests coverage ================================
Name                                     Stmts   Miss  Cover   Missing
----------------------------------------------------------------------
app\api\deps.py                             29      2    93%   27, 34
app\api\routes\auth.py                      21      0   100%
app\api\routes\bookings.py                  20      0   100%
app\api\routes\events.py                    46      0   100%
app\core\config.py                          13      0   100%
app\core\datetime_utils.py                   7      0   100%
app\core\exceptions.py                      18      0   100%
app\core\security.py                        20      0   100%
app\db\base.py                               2      0   100%
app\db\seed.py                              18      0   100%
app\db\session.py                           19      7    63%   22-24, 32-36
app\main.py                                 34      5    85%   22-27
app\models\__init__.py                       4      0   100%
app\models\booking.py                       16      0   100%
app\models\event.py                         17      0   100%
app\models\user.py                          13      0   100%
app\repositories\booking_repository.py      22      0   100%
app\repositories\event_repository.py        58      0   100%
app\repositories\user_repository.py         17      0   100%
app\schemas\auth.py                         25      1    96%   16
app\schemas\booking.py                      19      0   100%
app\schemas\event.py                        72      4    94%   11, 18, 25, 89
app\services\auth_service.py                20      0   100%
app\services\booking_service.py             43      3    93%   37, 52, 65
app\services\event_service.py               32      1    97%   50
----------------------------------------------------------------------
TOTAL                                      605     23    96%
======================= 41 passed, 1 warning in 27.43s ========================
```

---

## Frontend Test Suite (`npm test`)

```text
> eventhub-frontend@1.0.0 test
> vitest run

 ✓ src/App.test.jsx (5 tests) 150ms

 Test Files  1 passed (1)
      Tests  5 passed (5)
   Start at  17:04:58
   Duration  2.20s
```
