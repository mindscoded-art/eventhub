# Test Report — EventHub

Event Ticket Booking System | Incubyte TDD Kata

- **Execution Date**: 2026-12-12
- **Operating System**: Windows
- **Python Version**: 3.14.7
- **Node.js / npm Version**: v26.13.0 / 11.12.1

---

## Summary

This report records the supplied test execution results dated 12 December 2026. The automated suites and production build are reported for the final code changes; the full-stack smoke test predates the final changes.

| Check | Command | Executed | Passed | Failed | Skipped | Status / Coverage |
| :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| Backend API, Concurrency & Schema Tests | `.\.venv\Scripts\python -m pytest --cov=app --cov-report=term-missing` | 65 | 65 | 0 | 0 | **91%** (795 statements) |
| Frontend Component & Workflow Tests | `npm test` (`vitest run`) | 13 | 13 | 0 | 0 | **Passed** |
| Frontend Production Build | `npm run build` (`vite build`) | — | — | — | — | **Succeeded** (`dist/` built) |
| Live Full-Stack E2E Smoke Test *(pre-final polish)* | Vite (`:5173`) → FastAPI (`:8000`) → SQLite | 13 checks | 13 | 0 | 0 | **Passed** |

---

## 1. Backend Test Suite (`pytest --cov=app --cov-report=term-missing`)

```text
============================= test session starts =============================
platform win32 -- Python 3.14.7, pytest-9.2.0, pluggy-1.7.0
rootdir: backend
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.16.0, cov-7.1.0
collecting ... collected 65 items

tests/test_auth.py::TestUserRegistration::test_register_user_success PASSED [  1%]
tests/test_auth.py::TestUserRegistration::test_register_duplicate_email_rejected PASSED [  3%]
tests/test_auth.py::TestUserRegistration::test_register_invalid_email_rejected PASSED [  4%]
tests/test_auth.py::TestUserRegistration::test_register_short_password_rejected PASSED [  6%]
tests/test_auth.py::TestUserRegistration::test_register_cannot_escalate_role_to_admin PASSED [  7%]
tests/test_auth.py::TestUserRegistration::test_register_password_exceeding_bcrypt_72_bytes_rejected_gracefully PASSED [  9%]
tests/test_auth.py::TestUserLoginAndProfile::test_login_success_returns_jwt_and_user PASSED [ 10%]
tests/test_auth.py::TestUserLoginAndProfile::test_login_wrong_password_returns_401 PASSED [ 12%]
tests/test_auth.py::TestUserLoginAndProfile::test_login_unknown_email_returns_401 PASSED [ 13%]
tests/test_auth.py::TestUserLoginAndProfile::test_login_with_password_exceeding_72_bytes_returns_401_not_500 PASSED [ 15%]
tests/test_auth.py::TestUserLoginAndProfile::test_get_me_authenticated PASSED [ 16%]
tests/test_auth.py::TestUserLoginAndProfile::test_get_me_unauthenticated_returns_401 PASSED [ 18%]
tests/test_auth.py::TestUserLoginAndProfile::test_get_me_invalid_token_returns_401 PASSED [ 20%]
tests/test_bookings.py::TestBookTickets::test_book_tickets_success_updates_seats_and_records_snapshot_price PASSED [ 21%]
tests/test_bookings.py::TestBookTickets::test_book_invalid_ticket_counts_rejected_without_changing_seats PASSED [ 23%]
tests/test_bookings.py::TestBookTickets::test_book_past_event_rejected PASSED [ 24%]
tests/test_bookings.py::TestBookTickets::test_book_nonexistent_event_returns_404 PASSED [ 26%]
tests/test_bookings.py::TestBookTickets::test_book_requires_authentication PASSED [ 27%]
tests/test_bookings.py::TestAddSeats::test_admin_can_add_seats PASSED    [ 29%]
tests/test_bookings.py::TestAddSeats::test_regular_user_cannot_add_seats PASSED [ 30%]
tests/test_bookings.py::TestAddSeats::test_add_seats_invalid_count_rejected PASSED [ 32%]
tests/test_bookings.py::TestAddSeats::test_booking_rolls_back_seat_deduction_when_booking_creation_fails PASSED [ 33%]
tests/test_bookings.py::TestAddSeats::test_monetary_precision_for_decimal_ticket_prices PASSED [ 35%]
tests/test_bookings.py::TestAddSeats::test_booking_rejects_event_moved_to_past_before_atomic_deduction PASSED [ 36%]
tests/test_bookings.py::TestMyBookingsAndCancellation::test_my_bookings_returns_only_current_users_bookings PASSED [ 38%]
tests/test_bookings.py::TestMyBookingsAndCancellation::test_cancel_booking_returns_seats_and_cannot_cancel_twice PASSED [ 40%]
tests/test_bookings.py::TestMyBookingsAndCancellation::test_other_user_or_admin_cannot_cancel_someones_booking PASSED [ 41%]
tests/test_bookings.py::TestMyBookingsAndCancellation::test_cannot_cancel_booking_after_event_starts PASSED [ 43%]
tests/test_bookings.py::TestMyBookingsAndCancellation::test_cancel_rejects_event_moved_to_past_before_atomic_cancellation PASSED [ 44%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_health_check PASSED [ 46%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_boolean_tickets_and_seats_rejected PASSED [ 47%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_booking_all_remaining_seats_marks_sold_out_and_blocks_next PASSED [ 49%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_combined_search_filters_and_delete_event_with_bookings PASSED [ 50%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_seed_initial_data_is_idempotent PASSED [ 52%]
tests/test_business_rules.py::TestEdgeCasesAndIntegrity::test_fresh_sqlite_database_has_monetary_columns_and_constraints PASSED [ 53%]
tests/test_concurrency.py::TestConcurrentUniqueness::test_concurrent_duplicate_user_registration_returns_conflict PASSED [ 55%]
tests/test_concurrency.py::TestConcurrentUniqueness::test_concurrent_duplicate_event_creation_returns_conflict PASSED [ 56%]
tests/test_concurrency.py::TestConcurrentUniqueness::test_concurrent_duplicate_event_code_update_returns_conflict PASSED [ 58%]
tests/test_concurrency.py::TestConcurrentInventoryAndCancellation::test_concurrent_bookings_for_last_available_seats_never_overbook PASSED [ 60%]
tests/test_concurrency.py::TestConcurrentInventoryAndCancellation::test_concurrent_seat_additions_do_not_lose_updates PASSED [ 61%]
tests/test_concurrency.py::TestConcurrentInventoryAndCancellation::test_simultaneous_bookings_and_seat_additions_preserve_inventory PASSED [ 63%]
tests/test_concurrency.py::TestConcurrentInventoryAndCancellation::test_concurrent_cancellations_restore_seats_only_once PASSED [ 64%]
tests/test_concurrency.py::TestConcurrentInventoryAndCancellation::test_concurrent_admin_price_and_date_update_during_booking_stays_consistent PASSED [ 66%]
tests/test_concurrency.py::TestConcurrentInventoryAndCancellation::test_concurrent_admin_moving_event_to_past_during_booking_and_cancel_stays_valid PASSED [ 67%]
tests/test_events.py::TestEventsAuthorization::test_list_events_requires_authentication PASSED [ 69%]
tests/test_events.py::TestEventsAuthorization::test_search_events_requires_authentication PASSED [ 70%]
tests/test_events.py::TestEventsAuthorization::test_create_event_forbidden_for_regular_user PASSED [ 72%]
tests/test_events.py::TestEventsAuthorization::test_update_event_forbidden_for_regular_user PASSED [ 73%]
tests/test_events.py::TestEventsAuthorization::test_delete_event_forbidden_for_regular_user PASSED [ 75%]
tests/test_events.py::TestEventsCrudAndRules::test_admin_create_event_success PASSED [ 76%]
tests/test_events.py::TestEventsCrudAndRules::test_duplicate_event_code_on_create_rejected PASSED [ 78%]
tests/test_events.py::TestEventsCrudAndRules::test_list_events_returns_only_upcoming_sorted PASSED [ 80%]
tests/test_events.py::TestEventsCrudAndRules::test_update_event_success_including_same_code PASSED [ 81%]
tests/test_events.py::TestEventsCrudAndRules::test_update_event_with_another_events_code_rejected PASSED [ 83%]
tests/test_events.py::TestEventsCrudAndRules::test_delete_event_success_and_missing_returns_404 PASSED [ 84%]
tests/test_events.py::TestEventsCrudAndRules::test_invalid_event_price_or_seats_rejected PASSED [ 86%]
tests/test_events.py::TestEventsCrudAndRules::test_update_event_rejects_explicit_null_values_without_mutating_record PASSED [ 87%]
tests/test_events.py::TestEventSearch::test_search_by_name_venue_category_price_and_date_range PASSED [ 89%]
tests/test_events.py::TestEventSearch::test_search_rejects_invalid_price_and_date_ranges PASSED [ 90%]
tests/test_events.py::TestEventSearch::test_search_rejects_non_finite_price_parameters PASSED [ 92%]
tests/test_security_config.py::TestJwtAndConfigSecurity::test_expired_jwt_token_rejected PASSED [ 93%]
tests/test_security_config.py::TestJwtAndConfigSecurity::test_tampered_jwt_signature_rejected PASSED [ 95%]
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
app\core\config.py                          33      3    91%   33, 42-44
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
app\repositories\booking_repository.py      31      3    90%   53-55
app\repositories\event_repository.py        99     12    88%   83-85, 98-101, 109-111, 154-155
app\repositories\user_repository.py         23      0   100%
app\schemas\auth.py                         31      1    97%   23
app\schemas\booking.py                      19      0   100%
app\schemas\event.py                        91      3    97%   12, 26, 32
app\services\auth_service.py                20      0   100%
app\services\booking_service.py             73      3    96%   30, 90, 102
app\services\event_service.py               42      2    95%   41, 65
----------------------------------------------------------------------
TOTAL                                      795     69    91%
======================= 65 passed, 1 warning in 38.06s ========================
```

---

## 2. Frontend Test Suite (`npm test`) & Production Build (`npm run build`)

```text
> eventhub-frontend@1.0.0 test
> vitest run

 ✓ src/App.test.jsx (13 tests) 779ms

 Test Files  1 passed (1)
      Tests  13 passed (13)
   Duration  2.41s

> eventhub-frontend@1.0.0 build
> vite build

✓ 1587 modules transformed.
dist/index.html                   0.79 kB │ gzip:  0.45 kB
dist/assets/index-DobAQm9m.css   42.22 kB │ gzip:  7.22 kB
dist/assets/index-j4hOndAy.js   270.79 kB │ gzip: 81.46 kB
✓ built in 2.69s
```

---

## 3. Reproduction Instructions

Run these commands in separate PowerShell terminals from the repository root after completing the setup in [README.md](README.md).

**Backend:**

```powershell
cd backend
.\.venv\Scripts\python -m pytest -v --cov=app --cov-report=term-missing
```

**Frontend:**

```powershell
cd frontend
npm test
npm run build
```

## 4. Coverage and Verification Notes

- Backend statement coverage: 726 of 795 statements covered (91% rounded); 69 statements missed.
- The backend output reports one warning; its details were not included in the supplied log.
- Frontend coverage percentages were not recorded. The 13 passing tests are a test count, not a coverage measure.
- The full-stack smoke test was reported as passing before the final changes. A new full-stack smoke run would be needed to verify the final revision end to end.

## 5. Known Limitations

- `backend/app/db/create_admin.py` is a standalone CLI helper (`0%` automated coverage).
- Live Chrome UI screenshots were not captured automatically because Chrome remote debugging (`chrome://inspect/#remote-debugging`) was disabled in the local browser environment.
- The 13-step full-stack HTTP smoke test was executed prior to the final search-`NaN` and `AdminStudioView` partial-edit commits; all 65 backend tests and 13 frontend tests ran after those final edits.


## 6. Conclusion

The recorded final automated run reports all 78 backend and frontend tests passing, with no failures or skips reported, and a successful frontend production build. The earlier 13-check smoke test also passed. The limitations above remain applicable.
