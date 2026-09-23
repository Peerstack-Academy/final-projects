# Development Log

This document is the phase-by-phase build history of the Movie Rental
System: what was implemented in each phase, exactly how it was tested
(and against what — live servers, real HTTP calls, real cryptographic
verification, or automated test suites), and every bug that was found
and fixed along the way, with root causes.

If you just want to run the project, see the main [README.md](../README.md)
instead. This log is here for anyone who wants the full "how was this
actually built and verified" story, phase by phase.

---

# Movie Rental System — Phases 1–12 (Architecture → Automated Test Suite)

A modular movie rental platform: Django + DRF backend, React/Vite frontend,
PostgreSQL, Redis, and Docker Compose. Built in phases per the technical
specification; this is **Phase 1** — the runnable skeleton every later
phase builds on.

## Architecture

```
movie-rental-system/
├── backend/
│   ├── config/
│   │   ├── settings/        base.py, development.py, production.py
│   │   ├── urls.py          wires every module's /api/... routes
│   │   ├── wsgi.py / asgi.py
│   ├── apps/
│   │   ├── shared/          BaseModel, exception handler, logging middleware,
│   │   │                    storage abstraction — used by every other module
│   │   ├── auth_app/        JWT login/refresh/register/me      (Phase 2)
│   │   ├── users/           base User model, roles              (Phase 2)
│   │   ├── customers/       CustomerProfile                     (Phase 5)
│   │   ├── staff/           StaffProfile, branch scoping         (Phase 5)
│   │   ├── catalog/         Genre, Movie                        (Phase 4)
│   │   ├── inventory/       Branch, MovieCopy, RentalPrice       (Phase 4)
│   │   ├── reservations/    Reservation + Redis holds            (Phase 6)
│   │   ├── rentals/         Rental, RentalItem, pricing service  (Phase 7)
│   │   ├── payments/        PaymentService, Stripe/PayPal        (Phase 8)
│   │   ├── returns_app/     ReturnRecord, late fees               (Phase 9)
│   │   └── reviews/         MovieReview                          (Phase 10)
│   ├── manage.py
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── services/apiClient.js   axios instance: JWT attach + auto-refresh
│   │   ├── context/AuthContext.jsx current user/role, login/logout
│   │   ├── routes/ProtectedRoute.jsx role-based route guard
│   │   ├── pages/{customer,staff,admin}/  dashboards per role
│   │   └── App.jsx           top-level router
│   ├── package.json
│   └── Dockerfile
├── docker-compose.yml
├── .env.example
└── README.md
```

### Why `auth_app` and `returns_app` (not `auth`/`returns`)

Django app labels can't collide with Python/Django internals cleanly —
`auth` shadows `django.contrib.auth` and `returns` is easily confused with
the builtin. The URL prefixes stay exactly as specified
(`/api/auth/...`, `/api/returns/...`); only the Python package names differ.

### Database relationship overview (target — populated across phases 2–10)

```
User (auth) ──1:1── CustomerProfile
     └──1:1── StaffProfile ──*:1── Branch

Genre ──1:*── Movie ──1:*── MovieCopy ──*:1── Branch
Movie ──1:*── RentalPrice (one active per format)

CustomerProfile ──1:*── Reservation ──*:1── MovieCopy
CustomerProfile ──1:*── Rental ──1:*── RentalItem ──*:1── MovieCopy
Rental ──1:1── Payment
Rental ──1:*── ReturnRecord
Rental ──0:*── LateFee
CustomerProfile ──1:*── MovieReview ──*:1── Movie
CustomerProfile ──1:*── Wishlist ──*:1── Movie
```

### API module structure

Each module owns its own `/api/<module>/` prefix (see `config/urls.py`):
`auth`, `users`, `customers`, `staff`, `genres`+`movies` (catalog),
`movie-copies`+`branches` (inventory), `reservations`, `rentals`,
`payments`, `returns`, `reviews`. Entities are never returned directly —
every endpoint uses request/response DTOs (DRF serializers), per spec
section 19.

### Cross-cutting decisions already in place

- **BaseModel** (`apps/shared/models.py`): UUID PK, `created_at`/`updated_at`,
  `is_active`/`is_archived`/`deleted_at` — no hard deletes on rental history.
- **Password hashing**: `BCryptSHA256PasswordHasher` first in
  `PASSWORD_HASHERS` (spec section 6/10 asks for BCrypt).
- **Error envelope**: every API error returns
  `{"success": false, "message": "...", "code": "..."}` via
  `apps/shared/exceptions.py`, including a `DomainError` base class business
  services will raise (`COPY_UNAVAILABLE`, `PERMISSION_DENIED`, etc.).
- **Storage abstraction**: `apps/shared/storage.py` switches between local
  disk and S3 via `STORAGE_BACKEND` env var — no code changes needed later.
- **Logging**: request logging middleware logs method/path/status/duration
  only — never bodies, headers, tokens, or card data.
- **Frontend auth**: `apiClient.js` attaches the JWT access token to every
  request and performs a single silent refresh on 401 before retrying.

## Phase 2 — Authentication (done)

Endpoints (all under `/api/auth/`):

| Method | Path | Auth required | Notes |
|---|---|---|---|
| POST | `register/` | No | Public self-registration. Always creates role=CUSTOMER; staff/admin accounts are created by admins in later phases, never here. |
| POST | `login/` | No | Email + password → `{access, refresh}`. Role is embedded as a JWT claim. |
| POST | `refresh/` | No | Exchanges a refresh token for a new access token (rotation + blacklist enabled). |
| POST | `logout/` | Yes | Blacklists the given refresh token. |
| GET | `me/` | Yes | Returns the authenticated user's safe profile (never the password hash). |

Implementation notes:
- `apps/users/models.py` — minimal custom `User` (email login, `role` enum: ADMIN/STAFF/CUSTOMER). Real identity fields (name, DOB, address) land on `CustomerProfile`/`StaffProfile` in Phase 5, per spec section 6 ("Authentication is account-based, personal details are profile-based").
- `apps/shared/permissions.py` — reusable `IsAdmin`, `IsStaffRole`, `IsCustomer`, `IsAdminOrStaff`, `IsOwner` (per-object ownership check), `IsBranchScopedStaff` (per-object branch scoping). Every later module's views import from here rather than redefining role checks.
- Passwords are hashed with `BCryptSHA256PasswordHasher` (verified live: hash prefix `bcrypt_sha256$...`).
- All auth errors use the standard `{"success": false, "message": "...", "code": "..."}` envelope.
- Verified end-to-end with Django's test client: register → login → me → bad-password rejection → refresh → logout (blacklist), all passing.

## Phase 3 — Organization (done)

Reference/lookup data that Phase 4's Movie and MovieCopy models depend on. All follow the same pattern: **public read, admin-only write, soft-archive instead of delete.**

| Resource | Base path | Model |
|---|---|---|
| Genres | `/api/genres/` | `apps/catalog/models.py::Genre` |
| Movie formats | `/api/movie-formats/` | `apps/catalog/models.py::MovieFormat` |
| Age ratings | `/api/age-ratings/` | `apps/catalog/models.py::AgeRating` |
| Branches | `/api/branches/` | `apps/inventory/models.py::Branch` |

Each is a full `ModelViewSet` (list/retrieve/create/update/partial_update) plus:
- `DELETE /{id}/` — archives (`is_archived=True, is_active=False`) instead of deleting the row, so nothing that later references it (e.g. a Movie pointing at a Genre) ever dangles.
- `POST /{id}/reactivate/` — reverses an archive.
- `?search=`, `?ordering=`, and model-specific `?<field>=` filters (e.g. `?city=Baku` on branches).

New shared building blocks other modules will reuse:
- `apps/shared/permissions.py::IsAdminOrReadOnly` — safe methods open to everyone, writes require `role == ADMIN`.
- `apps/shared/views.py::ArchivableModelViewSet` — the archive/reactivate behavior above, as a base class.

Verified end-to-end: anonymous read succeeds; anonymous write → 401; customer write → 403 (`PERMISSION_DENIED`); admin write → 201; duplicate name → 400 with a clear message; search, archive, and reactivate all round-trip correctly.

## Phase 4 — Catalog & Inventory (done)

**`apps/catalog`** — `Movie` model added (title, description, release_year, rating, duration, poster, trailer_url, status, genre FK, age_rating FK). `/api/movies/`:
- Public: list/retrieve only `PUBLISHED`, non-archived movies. Admins see everything (drafts included).
- Filters: `?genre=`, `?release_year=`, `?rating=` (gte), `?available=true`, `?format=`. Plus `?search=` (title/description) and `?ordering=`.
- List responses are compact (`MovieListSerializer`, includes `available_copy_count`); detail/create/update return the full `MovieDetailSerializer` — never a raw model dump.
- `CreateMovieRequestSerializer` rejects genres/age-ratings that are archived, and rejects unreasonable release years.

**`apps/inventory`** — `MovieCopy` and `RentalPrice` added:
- `MovieCopy`: `copy_type` (PHYSICAL_COPY / DIGITAL_LICENSE), `copy_role` (PRIMARY_COPY / BRANCH_COPY / DIGITAL_LICENSE), `status` state machine (AVAILABLE → RESERVED/RENTED → RETURNED, or DAMAGED/LOST/ARCHIVED). A physical copy must have a branch; a digital license must not.
- `/api/movie-copies/{id}/set-status/` — explicit, narrow endpoint for admin status transitions (DAMAGED/LOST/ARCHIVED/AVAILABLE). RENTED/RETURNED transitions are deliberately *not* exposed here — they belong to the rental/return services built in Phases 7 & 9.
- `RentalPrice`: one *current* price per (movie, format) enforced by a **database-level partial unique constraint** (`one_current_price_per_movie_format`), not just application logic — verified live that a duplicate active price is rejected with a clear error.
- `apps/inventory/services.py::AvailabilityService` — `get_available_copy_for_update()` uses `select_for_update(skip_locked=True)` inside `transaction.atomic()` to row-lock a copy before handing it to a caller, which is exactly the mechanism spec section 32 requires ("Only one rental should succeed" under concurrent checkout). It's used standalone here in Phase 4; Phases 6/7 (reservations/rentals) will call into it rather than reimplementing locking.

Verified end-to-end: admin-only movie/copy/price creation, customer creation attempts correctly rejected (403), anonymous catalog browsing only shows published movies, genre/availability filters work, a digital-license-with-branch is rejected, duplicate active pricing is rejected, and the row-locking availability service correctly locks and returns the intended copy inside a transaction (confirmed with a real `transaction.atomic()` block, not mocked).

## Phase 5 — Customer & Staff Profiles (done)

**`apps/customers`** — `CustomerProfile` (1:1 with `User`): `customer_number` (auto-generated), name, DOB, phone, billing address, optional `pickup_branch`, emergency contact. `/api/customers/`:
- `POST` — admin-only, creates the `User` + `CustomerProfile` together (`CreateCustomerRequestSerializer`), so an admin can onboard a customer with a full profile in one call. Public self-registration (Phase 2) still only creates the bare `User`.
- `GET /{id}/`, `PATCH /{id}/` — a customer may only reach their **own** profile (`IsOwner`); reaching another customer's ID returns **404, not 403** — confirmed live — so a customer can't even confirm another customer's ID is valid.
- `GET /` (list) — admin only.
- `DELETE /{id}/` — deactivates the linked `User` and archives the profile; never a hard delete.

**`apps/staff`** — `StaffProfile` (1:1 with `User`, FK to `Branch`): mirrors the customer pattern, but every profile is branch-scoped. This is the model `IsBranchScopedStaff` (added in Phase 2) reads from — Phase 7+ rental/return endpoints will use it to block a staff member from touching another branch's rentals.

Shared validation: date of birth must be in the past (spec section 11), duplicate email is rejected before a `User` is even created (checked live).

Verified end-to-end: admin creates customer/staff accounts successfully; a customer attempting to create another account gets 403; a customer can view/edit only their own profile and gets 404 on someone else's; customer listing is admin-only; staff can view their own profile but not list all staff; future DOB and duplicate email are both rejected with clear error messages.

## Phase 6 — Reservations (done)

`apps/reservations` — `Reservation` (customer, movie, movie_copy, status ACTIVE/EXPIRED/CANCELLED/FULFILLED, `reserved_at`, `expires_at`). `/api/reservations/`:

- `POST` — customer only. `apps/reservations/services.py::ReservationService.create_reservation` reuses Phase 4's `AvailabilityService.get_available_copy_for_update` inside one `transaction.atomic()` block: it locks a copy, flips it to `RESERVED`, creates the `Reservation` row, and mirrors the hold in the cache — all atomically, so a crash mid-way can never leave a copy `RESERVED` with no matching reservation.
- `POST /{id}/cancel/` — releases the copy back to `AVAILABLE` and clears the cache mirror. A non-active reservation can't be cancelled twice (`409 RESERVATION_NOT_ACTIVE`).
- `GET /`, `GET /{id}/` — customers see only their own reservations; staff see only reservations for copies at their own branch (uses the branch-scoping introduced in Phase 5); admin sees everything.
- **Expiry** (spec section 12 — "Prevent expired reservations from blocking inventory indefinitely"): `ReservationService.expire_stale_reservations()` releases any `ACTIVE` reservation past `expires_at` back to `AVAILABLE`. It's called two ways — lazily at the top of every list/retrieve so API responses are never stale, and via `python manage.py expire_reservations`, a real management command meant to run on a schedule (cron/celery beat) in production.
- **Redis**: the cache mirrors each active hold (`reservation:hold:{copy_id}` → reservation id) with a TTL matching the hold window, purely as a fast-lookup cache. PostgreSQL rows remain authoritative — the cache is never read as a source of truth (spec section 22). `RESERVATION_HOLD_MINUTES` (default 15) is configurable via `.env`.

Note on this environment: the sandbox has no live Redis server, so the smoke test below ran against Django's `LocMemCache`, which implements the exact same `get`/`set`/`delete`/`timeout` interface `ReservationService` uses — the caching logic itself is fully exercised. `docker-compose.yml` wires the real `redis` service for actual deployment.

Verified end-to-end: reserving locks the copy and creates the cache entry; a second reservation attempt on the same (single-copy) movie correctly fails with `409 COPY_UNAVAILABLE`; staff at the reserving branch sees the reservation, staff at a different branch sees zero; cancel releases the copy and clears the cache; cancelling twice fails; forcing a reservation's `expires_at` into the past and running the expiry service correctly flips it to `EXPIRED`, frees the copy, and a new reservation on that movie then succeeds again.

## Phase 7 — Rentals (done)

`apps/rentals` — `Rental` (checkout session: `checkout_reference`, customer, status, subtotal/discount/deposit/late_fee/tax/total, `rental_duration_days`, `rented_at`/`due_date`/`returned_at`) + `RentalItem` (one row per copy in that checkout). `/api/rentals/`:

- `POST` — customer checkout. Body: `{"items": [{"movie": "<id>"} | {"reservation": "<id>"}, ...]}` — either fulfil an existing Phase 6 reservation or lock a fresh copy directly. Runs in one `transaction.atomic()`: locks/holds a copy per item (reusing Phase 4's `AvailabilityService`), snapshots each item's price, and creates one `Rental` in `PENDING_PAYMENT` covering the whole cart.
- `POST /{id}/cancel/` — only while `PENDING_PAYMENT`; releases every held copy back to `AVAILABLE`.
- `GET /`, `GET /{id}/` — customer sees only their own; staff see rentals touching their branch's copies; admin sees all.
- **`apps/rentals/services.py::RentalPricingService`** — the single place subtotal/deposit/tax/total are computed (spec section 10/11: "Do not duplicate rental calculation logic across multiple views"). Also owns `calculate_late_fee()`, reused unchanged by the Returns module in Phase 9.
- **`RentalService.mark_rented()`** — flips `PENDING_PAYMENT → RENTED`, sets `due_date`, flips every item's copy to `RENTED`. Deliberately **not** exposed as a public endpoint in this phase — payment confirmation is what's supposed to trigger it, and that's Phase 8's job. It's ready for Phase 8 to call directly.
- **Overdue flagging**: `RentalService.flag_overdue_rentals()` flips `RENTED` rentals past `due_date` to `OVERDUE` — called lazily before every list/retrieve (like Phase 6's reservation expiry) and via `python manage.py flag_overdue_rentals` for scheduling.

**Bug found and fixed during testing:** `RentalItem` has a database constraint allowing only one *active* item per copy (so a copy can't be double-booked). Cancelling a rental was releasing the copy back to `AVAILABLE` but not archiving its `RentalItem` rows — so trying to rent that same copy again immediately failed with a `UNIQUE constraint` error. Fixed by archiving each `RentalItem` on cancellation; re-tested and confirmed the copy can be checked out again right after a cancel.

Verified end-to-end: checkout without a configured price correctly fails (`409 PRICE_NOT_CONFIGURED`); checkout succeeds and correctly totals subtotal+deposit+tax; a copy goes `AVAILABLE → RESERVED` on checkout; a third checkout with no copies left fails (`409 COPY_UNAVAILABLE`); cancelling releases the copy *and* it becomes checkout-able again (the bug above, now fixed); `mark_rented` correctly sets the due date and flips the copy to `RENTED` (verified against the actual copy id returned by the API, not assumed); an already-`RENTED` rental can't be cancelled (`409 RENTAL_NOT_MODIFIABLE`); forcing a due date into the past and running the overdue command correctly flips status to `OVERDUE`; a customer can't view another customer's rental (404); staff branch-scoping returns only rentals touching their own branch.

## Phase 8 — Payments (done)

`apps/payments` — clean provider abstraction (spec section 2/13): `PaymentProvider` base class, `StripePaymentProvider` (real `stripe` SDK integration), `PayPalPaymentProvider` (real PayPal REST Orders API v2 via `requests`). Rental/business logic never imports Stripe or PayPal directly — only `PaymentService`, which looks providers up through a registry.

- `POST /api/payments/` — customer pays for their own `PENDING_PAYMENT` rental. Body: `{"rental": "<id>", "provider": "STRIPE"|"PAYPAL", "payment_method_token": "..."}`. **Never accepts card numbers, CVV, or any raw payment credential** — only a provider-issued token created client-side (a Stripe PaymentMethod id or an approved PayPal Order id), per spec section 10/20/27. On success, calls Phase 7's `RentalService.mark_rented()` — the exact hook that phase left ready.
- `POST /api/payments/{id}/refund/` — admin only. Calls the provider's refund API, flips `Payment` to `REFUNDED` and `Rental` to `REFUNDED`.
- `POST /api/payments/webhooks/stripe/` — verifies the signature via pure local HMAC-SHA256 against `STRIPE_WEBHOOK_SECRET` (Stripe's actual signing scheme requires no network call to verify), then processes `payment_intent.succeeded` / `payment_intent.payment_failed`.
- `POST /api/payments/webhooks/paypal/` — verifies via PayPal's `verify-webhook-signature` API (PayPal's scheme, unlike Stripe's, does require an outbound call), then processes `PAYMENT.CAPTURE.COMPLETED` / `PAYMENT.CAPTURE.DENIED`.

**Testing note (important, please read):** this sandbox's network egress is restricted to package registries (pypi, npm, etc.) — it cannot reach `api.stripe.com` or `api-m.paypal.com`. So:
- The **unconfigured-provider path** (`STRIPE_SECRET_KEY` empty → `503 PAYMENT_PROVIDER_NOT_CONFIGURED`, never a fake success) was tested live, exactly as it behaves with a blank `.env`.
- The **Stripe webhook signature check** was tested live end-to-end with a genuinely valid HMAC signature (computed locally using Stripe's real algorithm) *and* a tampered one correctly rejected — this required no network call, so it's fully verified, not assumed.
- The **charge/refund success and failure paths** (`initiate_payment`, `mark_rented` on success, `refund_payment`) were verified by substituting a test double into `PaymentService.PROVIDER_REGISTRY` for the duration of the test — standard dependency-injection testing, done only in the throwaway test script, never in shipped code. This confirmed: successful charge → `Payment SUCCEEDED` + `Rental RENTED` with due date set; a second payment attempt on an already-`RENTED` rental is correctly rejected (rental no longer matches the `PENDING_PAYMENT` queryset filter); admin refund → `Payment REFUNDED` + `Rental REFUNDED`; a customer cannot refund (`403`, admin-only); failed charge → `Payment FAILED` with the failure reason recorded, rental stays `PENDING_PAYMENT` so the customer can retry; a customer cannot pay for another customer's rental.
- The real Stripe/PayPal SDK calls themselves (`stripe.PaymentIntent.create`, PayPal's OAuth + capture calls) are genuine, unmodified library/API calls — they'll work as-is once real API keys are set in production, but couldn't be exercised against the live APIs from this environment.

**Bug found and fixed during this phase:** the "not your rental" and "not your reservation" errors (in `payments/views.py` and `rentals/services.py`) were raising a generic `DomainError`, which defaults to HTTP 400 — semantically wrong for a permission failure. Added `apps/shared/exceptions.py::PermissionDeniedError` (403) and switched both call sites to it; re-verified the response is now `403` with `code: PERMISSION_DENIED`, matching how `IsOwner`/DRF permission failures already behave elsewhere in the API.

## Phase 9 — Returns (done)

`apps/returns_app` — `ReturnRecord` (one row per (rental, movie_copy) — a multi-item rental gets one record per copy as each is handed back, so partial returns are representable). `/api/returns/`:

- `POST` — staff/admin only. Body: `{"rental": "<id>", "movie_copy": "<id>", "condition": "GOOD"|"DAMAGED"|"LOST", "notes": "..."}`. `apps/returns_app/services.py::ReturnService.process_return` follows spec section 14's exact sequence in one `transaction.atomic()`: verify the rental is `RENTED`/`OVERDUE`, verify the copy is genuinely an active item on that rental, calculate late days/fee by calling **Phase 7's `RentalPricingService.calculate_late_fee`** (not reimplemented — spec section 15), accumulate the fee into the rental's `late_fee_amount`/`total_amount`, set the copy's new status from the reported condition (`GOOD → AVAILABLE`, `DAMAGED → DAMAGED`, `LOST → LOST`), archive the now-fulfilled `RentalItem`, and create the `ReturnRecord`. Once every item on a rental has a return record, the rental itself flips to `RETURNED`.
- Staff can only process/view returns for copies at **their own branch** — enforced explicitly in the view (403 `PERMISSION_DENIED`) in addition to the queryset scoping, since a `POST` has no object to run `IsBranchScopedStaff`'s object-level check against yet.
- Customers get read-only access to return records on their own rentals (spec section 4.3 — "Confirm returns/status"); they cannot create one.
- A copy can't be returned twice for the same rental — enforced both by a DB constraint and by the `RentalItem` being archived the first time (returning it again correctly fails with `400 COPY_NOT_PART_OF_RENTAL`, since it's no longer an active item).

Verified end-to-end with a real two-item rental: staff from a *different* branch is correctly blocked (403); returning on time with `GOOD` condition produces a `0.00` late fee and the copy becomes immediately `AVAILABLE` again; the rental correctly stays `RENTED` after only one of two items is returned; forcing the rental overdue and returning the second copy as `DAMAGED` correctly calculates a late fee (3 days × $0.80/day = $2.40) and folds it into the rental's total ($6.00 → $8.40); once both items are returned the rental flips to `RETURNED`; the `GOOD`-returned copy can immediately be checked out again with no constraint errors (confirms the Phase 7 archive-on-release pattern was applied correctly here too); a customer can list their own return records but gets 403 trying to create one.

## Phase 10 — Reviews & Wishlist (done)

`apps/reviews` — `MovieReview` (customer, movie, `rating` 1–10, `comment`, `is_flagged` moderation) and `Wishlist` (customer, movie), both under one app since they're the two remaining customer-facing catalog interactions.

**Reviews** — `/api/reviews/`:
- `POST` — customer only, one active review per customer per movie (enforced by both a DB constraint and an explicit `DuplicateReviewError` check → `409`).
- `PATCH /{id}/`, `DELETE /{id}/` — owner or admin only (`403` for anyone else who *can* see the review; a review outside your visibility — e.g. someone else's flagged review — correctly 404s instead, matching the visibility-then-ownership pattern used everywhere else in this API).
- `POST /{id}/moderate/` — admin only; flags/unflags a review (hides it from public listings without deleting it, preserving history).
- **`apps/reviews/services.py::ReviewService.recalculate_movie_rating()`** — `Movie.rating` is a derived field, never set directly; it's the average of active, non-flagged reviews, recalculated after every create/update/delete/moderate action. Verified live through a full sequence: 1 review → rating 8.0; 2nd review (rating 4) → average recalculates to 6.0; owner edits their rating to 10 → recalculates to 7.0; admin flags the other review → recalculates to just 10.0 (flagged review excluded); deleting the remaining review → back to 0.0. Every step matched the expected math exactly.
- Public (including anonymous) visitors can browse non-flagged reviews; a customer can still see their *own* flagged review; only admin sees everything.

**Wishlist** — `/api/wishlist/` (separate top-level prefix per spec section 18): customer-only, strictly scoped to their own entries — another customer's wishlist is invisible (`GET` returns 0 items) and unreachable (`DELETE` on someone else's entry 404s, confirmed live). Duplicate adds are rejected (`400 ALREADY_WISHLISTED`); removing and re-adding the same movie works cleanly (the same archive-on-release pattern from Phases 7/9, applied here too).

## Phase 11 — Full Frontend Integration (done)

Every page now talks to the real backend — no mock data anywhere in `frontend/src`.

**Service layer** (`src/services/`): one thin module per resource (`catalogService`, `inventoryService`, `reservationService`, `rentalService`, `paymentService`, `returnService`, `reviewService`, `wishlistService`, `customerService`, `staffService`), all built on the JWT-aware `apiClient` from Phase 1.

**Pages wired to real endpoints:**
- **Public** — `Home` (search/genre/availability filters + pagination against `/api/movies/`), `MovieDetail` (movie + reviews + reserve + wishlist), `Login`, `Register`.
- **Customer** — `Profile` (view/edit own `CustomerProfile`), `Wishlist` (add/remove), `Reservations` (list/cancel/checkout-into-rental), `Rentals` + `RentalDetail` (view totals, pay via `/api/payments/`, cancel).
- **Staff** — `ReturnsDesk` (process a return with condition), `StaffReservations`, `OverdueRentals` — all branch-scoped by the backend automatically.
- **Admin** — `MoviesAdmin`, `CatalogAdmin` (genres/formats/age ratings), `BranchesAdmin`, `PeopleAdmin` (create customer/staff accounts).

**Reusable components** (`src/components/`): `Navbar`, `MovieCard`/`MovieGrid`, `SearchBar`, `FilterPanel`, `Pagination`, `StatusBadge`, `LoadingSpinner`, `ErrorMessage`, `ConfirmDialog`, `Table` — plus a proper dark-theme stylesheet (cards, badges, tables, forms) so it doesn't read as unstyled HTML.

### How this was actually verified

`api.stripe.com`/`api-m.paypal.com` aside (see Phase 8), this sandbox *does* have npm registry access, so verification here went further than "the code looks right":

1. **`npm run build`** — a genuine Vite production build compiling all 130 modules with zero errors, both before and after the bug fixes below.
2. **Live server integration testing** — started the real Django dev server (SQLite) and the real Vite dev server, confirmed `curl` against both, and confirmed CORS headers are actually present for `Origin: http://localhost:5173` (not just configured — verified in the response).
3. **Contract testing against the live backend** — since no browser-automation tool is available in this environment to literally click through the UI, I wrote Node scripts using `axios` that send **the exact same requests, in the exact same shapes, that each page's service call sends** (e.g. `POST /api/rentals/ {"items":[{"reservation": id}]}` exactly as `Reservations.jsx`'s checkout button does), and asserted on the response shapes each component reads (`data.results`, `data.count`, `data.next`, etc.). This traced the full customer journey (register → browse → wishlist → reserve → checkout → pay-attempt → review) and the full admin/staff journey (create movie/genre/branch/staff → branch-scoped reservation and rental lists) end-to-end against live endpoints.

**Two real bugs this surfaced (neither existed in isolated backend testing — they only appear once the actual frontend user journey is traced end-to-end):**

1. **Self-registration produced an unusable account.** `POST /api/auth/register/` (Phase 2) only ever created a bare `User` — never a `CustomerProfile`. Since wishlist, reservations, rentals, and reviews all require `request.user.customer_profile` to exist, a customer who signed up through the public registration form could log in but literally couldn't use the site until an admin separately created their profile. Fixed by having `RegisterRequestSerializer` collect `first_name`/`last_name`/`date_of_birth` and create the `User` + `CustomerProfile` together in one transaction (mirroring how Phase 5's admin-created accounts work) — updated `Register.jsx` to collect the same fields. Re-verified live: a freshly self-registered customer can now wishlist/reserve/checkout/review immediately.
2. **`Profile.jsx` called an admin-only endpoint.** It called `GET /api/customers/` (list) to "find my own profile" — but `list` is admin-only (`403` for a customer). Fixed by adding `customer_profile_id`/`staff_profile_id` to `/api/auth/me/`'s response (`UserResponseSerializer`), so the frontend already has the profile id after login and can call `GET /api/customers/{id}/` directly (which correctly allows owner access). Re-verified live.

A smaller fix along the way: `Movie.rating`'s validators were plain Python `int`s on a `DecimalField`, which DRF warns about — switched to `Decimal("0")`/`Decimal("10")`.

**What wasn't verified:** actual mouse-click/rendering behavior in a real browser (no browser-automation tool is available here) — the build compiling and the exact request/response contracts matching is strong evidence the pages work, but it isn't the same as a human clicking through Chrome. Also not built in this phase: image uploads for posters (the `poster` field is wired but no file-upload UI was added), and full CRUD (edit/delete) on every single admin list — admin screens here cover create + list, matching the phase's time budget; extending to inline edit/delete would follow the same pattern already established.

## Phase 12 — Automated Test Suite (done)

**83 tests, all passing, ~89% statement coverage across `apps/`** (`coverage report --omit="*/migrations/*,*/tests/*"`). Run with:

```bash
docker compose exec backend python manage.py test --settings=config.settings.test
```

(or `DJANGO_SETTINGS_MODULE=config.settings.test python manage.py test` outside Docker). A new `config/settings/test.py` swaps PostgreSQL/Redis for SQLite/LocMemCache so the suite runs fast and standalone, without needing `docker compose up` first — production and local dev are untouched, still on real Postgres/Redis.

**Coverage by spec section 31's checklist:**
- **Authentication** (`apps/auth_app/tests`) — register (+ that it creates a *usable* profile, not a bare account), bcrypt hash verification, duplicate email, future DOB, login success/failure, JWT refresh, logout blacklisting a token against reuse, `/me/` never leaking the password.
- **Permissions** (spread across each app's tests) — admin/staff/customer role checks, cross-customer and cross-branch isolation (404 vs 403 verified precisely, not just "some 4xx"), owner-only edit/delete.
- **Movies/Catalog** (`apps/catalog/tests`) — create/archive/reactivate, genre/search filters, archived-genre rejection, DTO shape (nested objects, not raw model dumps).
- **Inventory** (`apps/inventory/tests`) — copy-type/branch validation, rental-price uniqueness (serializer *and* DB constraint, tested separately), and — using `TransactionTestCase` (required for `select_for_update` to behave realistically instead of being masked by Django's test-transaction wrapping) — the row-locking availability service.
- **Reservations** (`apps/reservations/tests`) — hold creation, double-booking rejection, cancel, double-cancel rejection, expiry releasing the copy and permitting re-reservation, branch-scoped staff visibility.
- **Rentals** (`apps/rentals/tests`) — price-missing rejection, checkout totals, **the exact Phase 7 cancel/re-checkout regression** (kept as a permanent test so it can never silently return), `mark_rented`, already-rented can't cancel, overdue flagging, cross-customer/cross-branch isolation.
- **Payments** (`apps/payments/tests`) — unconfigured-provider rejection (never a fake success), success/failure paths via a test-double provider substituted into `PaymentService.PROVIDER_REGISTRY`, refund (admin-only), cross-customer rejection, **and a real Stripe webhook HMAC signature test** — computes a genuinely valid signature locally and confirms it's accepted, then confirms a tampered one is rejected.
- **Returns** (`apps/returns_app/tests`) — branch-scoped staff rejection, on-time zero-fee return, partial-return keeps the rental `RENTED`, late-fee math on a `DAMAGED` return, double-return rejection, returned-copy-rentable-again (the Phase 9 regression), customer read-only access.
- **Reviews/Wishlist** (`apps/reviews/tests`) — duplicate rejection, invalid rating, the full rating-recalculation sequence, owner-only edit, admin-only moderation, wishlist privacy and duplicate/re-add handling.

**Shared test infrastructure:** `apps/shared/test_utils.py` — one factory function per entity (`create_customer`, `create_staff`, `create_rentable_movie`, etc.) so every test file sets up state in one line instead of re-deriving "how do I make a rentable movie" from scratch. Also added `apps/shared/management/commands/seed_data.py` (spec section 30 — this was never actually built in an earlier phase) with its own idempotency test, plus tests for the `expire_reservations` and `flag_overdue_rentals` commands from Phases 6/7.

**Two real bugs this surfaced (only visible once the app is exercised programmatically end-to-end, not just via manual curl/shell scripts like earlier phases):**
1. **`apps/__init__.py` was missing since Phase 1.** `apps` was working as a namespace package for Django's app loading, but Python's `unittest` test discovery specifically requires `__file__` on the package (namespace packages don't have one) — `manage.py test` crashed with `TypeError: expected str, bytes or os.PathLike object, not NoneType` before a single test could even run. One empty file fixed it.
2. **`MovieReviewViewSet.get_permissions()` silently ignored `@action(permission_classes=[IsAdmin])` on `moderate`.** The custom override hardcoded `[IsAuthenticated()]` for any action other than list/retrieve, so a **customer could flag/unflag any review** — the `@action` decorator's permission override was simply never consulted. Caught by `test_customer_cannot_moderate` failing with `200` instead of `403`. Fixed by handling `moderate` explicitly in the override.

A few tests also caught bugs in the tests themselves (not the app) during development — default factory names colliding within a single test method, and one wrong assertion about late fees being per-item rather than per-rental — both fixed and documented in the test code itself.

## Phase 13 — Final Documentation Polish (done)

**API documentation was tested live, not just assumed to work.** `/api/schema/` and `/api/docs/` (Swagger UI) were both verified to return `200` from a real running server. Generating the schema explicitly (`manage.py spectacular`) surfaced **6 real errors and 15+ warnings** — not cosmetic, but functional gaps in the generated schema:

- Six `get_queryset()` overrides (`CustomerProfileViewSet`, `PaymentViewSet`, `RentalViewSet`, `ReservationViewSet`, `ReturnRecordViewSet`, `StaffProfileViewSet`) crashed under schema generation's anonymous "fake" request because they unconditionally accessed `request.user.role` — fixed by adding the standard `if getattr(self, "swagger_fake_view", False): return Model.objects.none()` guard to each.
- Four auth `APIView`s (`register`, `refresh`, `logout`, `me`) had no way for drf-spectacular to infer their request/response shape since they aren't `GenericAPIView`s — fixed with explicit `@extend_schema(...)` annotations.
- The Stripe/PayPal webhook endpoints were flagged the same way; since they're server-to-server receivers, not something a developer would ever call from Swagger UI, they were excluded from the interactive schema with `@extend_schema(exclude=True)` rather than forced to fit a request/response shape that doesn't really apply to them.

End result: **0 errors, 1 harmless warning** (an enum-naming collision that doesn't affect functionality), confirmed by regenerating the schema after the fixes.

**Also verified `docker-compose.yml`'s YAML is actually valid** (Docker itself isn't available in this sandbox, so `docker compose config` couldn't be run — but the YAML was parsed and validated with Python's `yaml` module as the next-best check), and every claim in the new README (`seed_data`'s idempotency, the full test suite, the frontend build) was re-run live rather than assumed correct after editing.

**Restructured the docs:** the phase-by-phase build log (this file) moved out of the root `README.md` into `docs/DEVELOPMENT_LOG.md`, and `README.md` was rewritten from scratch as an actual project README — Quick Start, environment configuration reference, API docs pointer, testing instructions, project structure, architecture notes — the kind of document someone cloning the repo fresh actually needs, rather than a chronological build diary.

## Phase 14 — Future Expansion Items (done)

Implemented all four items from the original spec's "Future expansion opportunities" list (section 13):

### Membership plans & discount codes (`apps/promotions`, new app)

- `MembershipPlan` (admin-managed subscription tier: monthly price + a flat rental-discount percentage) and `CustomerMembership` (one active membership per customer, enforced by a DB constraint — subscribing again while active correctly fails with `409 MEMBERSHIP_ALREADY_ACTIVE`; cancelling and resubscribing works).
- `DiscountCode` (admin-only CRUD; percentage or fixed-amount, optional expiry window, optional max-redemption count, redemption counter incremented atomically via `F("times_redeemed") + 1`).
- Both wired into `RentalService.checkout()` via a new `discount_code` parameter — an active membership's percentage and an optional one-off code are computed independently against the pre-discount subtotal and summed (never stacked multiplicatively, and never allowed to discount below zero), so the math on a customer's receipt is easy to verify by hand.
- Verified live: a 20%-off membership correctly turns a $10.00 subtotal into an $8.00 total; a 10%-off code and a flat-$5-off code both compute correctly; an expired code and a fully-redeemed code are both rejected with `400 INVALID_DISCOUNT_CODE`; the redemption counter increments exactly once per successful checkout; only admins can create discount codes.

### Recommendation engine (`apps/catalog/services.py::RecommendationService`)

A real, explainable (not black-box ML) algorithm: finds the genres a customer has rented most, recommends other well-rated published movies in those genres that they haven't already rented, and tops up with overall top-rated movies if there aren't enough genre matches — so a brand-new customer with no rental history still gets a sensible (top-rated) list instead of an empty one. Exposed at `GET /api/movies/recommended/` (customer-only). Verified live: a customer with an action-movie rental gets other action movies recommended, never the one they already rented again; a customer with no history gets the highest-rated movies first.

### Real-time inventory sync (Django Channels + WebSocket)

`apps/inventory/consumers.py::InventoryConsumer` + a `post_save` signal on `MovieCopy` (`apps/inventory/signals.py`) broadcast every copy status change to connected WebSocket clients — a global feed (`ws://.../ws/inventory/`) and a per-branch feed (`ws://.../ws/inventory/branch/<id>/`), so an open catalog or rental-desk page updates instantly instead of polling. PostgreSQL stays the single source of truth; a broadcast failure is caught and logged, never allowed to break the database write that triggered it. `daphne` was added as the ASGI server (replacing `gunicorn` in the Docker image) so both HTTP and WebSocket traffic are served by the same process.

**This was tested with a real, live WebSocket connection** — not just code review. Using `channels.testing.WebsocketCommunicator` against the actual `config.asgi.application`, a test connects a real socket, performs a real database write through the same `MovieCopy.save()` path checkout/returns use, and asserts the exact broadcast payload received on the other end. Both the global and branch-scoped feeds were verified this way.

**Two real bugs found and fixed while building this:**

1. **The branch-scoped WebSocket route also joined the global broadcast group.** `InventoryConsumer.connect()` unconditionally added every connection to the global group *in addition to* the branch group when a `branch_id` was present — so a client connected to `/ws/inventory/branch/<branch-A-id>/` was still receiving every other branch's changes too, defeating the entire point of branch scoping. Caught by `test_branch_scoped_feed_only_receives_its_own_branch` (a change on branch B was reaching branch A's supposedly-scoped feed). Fixed by making the group membership mutually exclusive: branch-scoped connections join *only* their branch's group, global connections join *only* the global group.
2. **SQLite + async DB access deadlocked under Django's default `TestCase`.** The WebSocket consumer's `sync_to_async`-wrapped database writes run on a separate thread with a separate DB connection; Django's regular `TestCase` wraps each test in an outer transaction on the *main* thread's connection, which that other thread can't see — resulting in `OperationalError: database table is locked`. This is a known, documented Channels/Django interaction, not specific to this codebase, but it only surfaces when you actually try to run DB-touching async tests (which is exactly what real verification here required). Fixed by switching to `TransactionTestCase` for the WebSocket tests specifically, per Channels' own testing guidance.

## What's left

Nothing from the original roadmap or the spec's "Future expansion" list remains unimplemented. Possible next steps, if wanted: connecting the frontend to the WebSocket feed for live availability badges, a proper `LICENSE` file, and CI pipeline wiring (GitHub Actions running the test suite on every push).

## Running Phase 1

```bash
cp .env.example .env
docker compose up --build
```

- Backend: http://localhost:8000 (API docs at `/api/docs/` once `drf-spectacular` is registered — available now)
- Frontend: http://localhost:5173
- Postgres: localhost:5432, Redis: localhost:6379

Since no domain models exist yet (they arrive in Phase 2+), there's nothing
to migrate yet beyond Django's built-in tables:

```bash
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py createsuperuser
```

## Verifying Phase 1

- `docker compose up --build` starts all four services without errors.
- `docker compose exec backend python manage.py check` passes.
- Visiting `http://localhost:8000/api/docs/` renders the (currently empty)
  Swagger UI.
- Visiting `http://localhost:5173` renders the Home page; `/login` renders
  the login form (will 404 against the API until Phase 2 implements
  `/api/auth/login/`).

Phase 2 (authentication) is next.
