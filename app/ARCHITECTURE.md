# Star Cineplex Booking System — Reverse Engineering Findings

Observed via live REA browser capture and client bundle analysis of `https://starcineplex.com/` on 2026-12-09.

## 1. Platform Architecture
- **Frontend**: Next.js (App Router, Turbopack chunks) hosted at `https://starcineplex.com`.
- **Backend Gateway**: Ki Chole microservices at `https://api.kichole.com` (Organization ID: `0ab00001-0000-0000-0000-000000000001`).
- **Note on direct HTTP requests**: Bare `Python-urllib` user-agents receive `403 Forbidden`, while standard browser `User-Agent` + `Origin: https://starcineplex.com` + `Referer: https://starcineplex.com/` headers receive `200 OK` on all public catalog/inventory/ticketing GET endpoints.

### Microservice Prefixes (`https://api.kichole.com/<service>/...`)
| Prefix | Purpose |
|---|---|
| `/catalog` | Movies, venues (branches), halls, cities, genres, languages |
| `/inventory` | Shows, seat availability/maps, SignalR live seat hub (`/hubs/seats?v=2`), hold policy, waiting room queue, seat lock/extend/release |
| `/ticketing` | User bookings, cancellation quotes, payment methods, payment initiation (`sslcommerz`, `sslcommerz-banglaqr`), online schedule horizon (`visibilityHorizonDays`) |
| `/cms` | Checkout terms & conditions |
| `/notification` | Ticket availability alerts & notifications |

---

## 2. Discovered API Endpoints

### Catalog (`/catalog/api/...`)
- `GET /catalog/api/movies?listing=active&orgId=0ab00001-0000-0000-0000-000000000001` — All active `isNowShowing` and `isUpcoming` movies (`id`, `slug`, `title.{en,bn}`, `formats`, `duration`, `releaseDate`, `localReleaseDate`, `bdReleaseMode`, `posterUrl`, `bannerUrl`, `genres`, `language`).
- `GET /catalog/api/movies/{slug}` — Detailed film record including cast, crew, TMDB enrichment, and `bdReleaseMode`.
- `GET /catalog/api/venues` — All 9 branches with `id`, `shortCode`, `name.{en,bn}`, `slug`, `cityName`, `address`, `houseHours`.
- `GET /catalog/api/halls?venueId={venueId}` — Public per-branch hall list (`id`, `name`, `tier`, `capacity`, `seatMapId`, `isActive`). *(Note: querying by `orgId` only returns `403 FORBIDDEN_ORG`; query by `venueId` instead.)*
- `GET /catalog/api/genres`, `/api/cities`, `/api/languages`, `/api/language-display`.

### Inventory & Live Seat Map (`/inventory/api/...`)
- `GET /inventory/api/shows` — All active online-visible shows (currently 3-day horizon, `visibilityHorizonDays: 2`), each containing:
  - `id`, `movieId`, `venueId`, `hallId`, `seatMapId`, `date` (`YYYY-MM-DD`), `time` (`HH:MM`), `language`, `format` (`2D`, `3D`), `status` (`Selling`)
  - `totalSeats`, `availableSeats`, `onlineSeats`, `counterSeats`, `sharedSeats`
  - `pricing`: list of `{category, price}` where **price is in Paisa** (`55000` = `৳550`)
  - `priceRange`: `{minPaisa, maxPaisa}`
  - `holdDurationMinutes`, `effectiveOnlineSalesCutoffMinutes` (typically `60` min before showtime), `effectiveSalesChannel` (`Both`)
- `GET /inventory/api/shows/{showId}` — Full single-show metadata & pricing array.
- `GET /inventory/api/shows/{showId}/availability` — Full seat map & real-time seat states:
  - `seats[]`: `{seatId, row, column, label, category, status, lockedUntil, onlineLocked, width, wheelchair, onlineHold}`
  - `orientation`: `{reverseRowOrder, reverseColumnOrder}`
  - `aisleLayout`: `{aislesAreAuthoritative, aisleAfterRows, aisleAfterColumns}`
  - `sectionBands`: `[{name, rows}]`
  - `coupleSeats`: paired sofa seat definitions (if present)
  - `onlineSalesOpen`, `salesWindowOpen`, `onlineSalesCutoffMinutes`, `onlineAllotmentPercent`
- `GET /inventory/api/shows/{showId}/hold-policy` — `{highDemand, requireSignIn, turnstileRequired, turnstileSiteKey, turnstileAction, turnstileUnavailable, maxSeatsHeld}` (`maxSeatsHeld` observed as `10`).
- `GET /inventory/api/queue/{showId}/active` — Waiting room check (`isActive`, `protected`, `turnstile`, `opensAt`, `holdingPollSeconds`, `waitingPollSeconds`).
- `POST /inventory/api/queue/{showId}/join` / `status` / `leave` — Waiting room queue endpoints.
- `POST /inventory/api/shows/{showId}/lock-seats` / `extend-lock` / `release-seats` — Seat locking APIs; require:
  - Authenticated session (`Authorization: Bearer ...` from `/api/auth/token`, cookie `kc_hint`)
  - **ECDSA P-256 `DPoP` header** (`typ: "dpop+jwt"`, `alg: "ES256"`, stored in browser IndexedDB `kichole-device`)
  - Optional `turnstileToken` / `waitingRoomAdmissionToken` / `waitingRoomDeviceToken` when enabled on high-demand shows.
- `wss://api.kichole.com/inventory/hubs/seats?v=2` — SignalR hub for real-time seat updates.

### Ticketing & Checkout (`/ticketing/api/...`)
- `GET /ticketing/api/orgs/0ab00001-0000-0000-0000-000000000001/online-schedule-window` — Returns `{"visibilityHorizonDays": 2}`.
- `GET /ticketing/api/payments/methods?orgId=0ab00001-0000-0000-0000-000000000001&inPageQr=true` — Returns:
  - `sslcommerz` ("Cards & more" — gateway for bKash, Nagad, cards)
  - `sslcommerz-banglaqr` ("Bangla QR")
  - `guestCheckoutEnabled: false` (sign-in is mandatory to hold/checkout).
- `POST /ticketing/api/payments/initiate` — Initiates payment (requires auth, `DPoP`, and `X-Waiting-Room-Admission` if high demand).
- `GET /ticketing/api/payments/banglaqr/{intentId}` / `GET /ticketing/api/payments/intent/{intentId}` — Payment status polling.
- `GET /ticketing/api/bookings` — User's ticket history.

---

## 3. Branches, Halls, Seat Categories & Pricing Model

### Branches (9 total: 6 in Dhaka, 3 outside Dhaka)
| Code | Branch | City | Halls |
|---|---|---|---|
| `CPU` | Centrepoint, Uttara | Dhaka | Hall 1 (Premium, 332), Hall 2 (Royal, 48), Hall 3 (VIP, 83), Hall 4 (Premium, 175) |
| `BSC` | Bashundhara City Shopping Mall, Panthapath | Dhaka | Hall 1 (Premium, 248), Hall 2 (Premium, 248), Hall 3 (Premium, 248), Hall 5 (VIP, 113), Hall 6 (Atmos, 231) |
| `SKS` | SKS Tower, Mohakhali | Dhaka | Hall 1 (Premium, 264), Hall 2 (Atmos, 264), Hall 3 (VIP, 38) |
| `SS` | Shimanto Shambhar, Dhanmondi 2 | Dhaka | Hall 1 (Regular, 263), Hall 2 (Premium, 253), Hall 3 (Regular, 221) |
| `BMM` | Bangladesh Military Museum, Bijoy Shoroni | Dhaka | Hall 1 (Premium, 183) |
| `SNY` | Sony Square, Mirpur | Dhaka | Hall 1 (Premium, 408), Hall 2 (Premium, 225), Hall 3 (Premium, 136) |
| `BLI` | Bali Arcade, Chattogram | Chittagong | Hall 1 (85), Hall 2 (196), Hall 3 (125) |
| `FLS` | Finlay Square, Chattogram | Chittagong | Hall 1 (Premium, 72), Hall 2 (Royal, 18) |
| `NRG` | Shimanto Tower, Narayanganj | Narayanganj | Hall 1 (177), Hall 2 (177), Hall 3 (75) |

### Observed Seat Categories & Sample Pricing
- Seat categories supported by the client: `regular`, `premium`, `semi-recliner`, `lounger`, `vip`, `royal`, `recliner`, `couple`, `standard`, `regular-lounger`.
- Observed prices across live shows (in BDT `৳`, `price / 100`):
  - `regular`: ৳400 – ৳650
  - `premium`: ৳300 – ৳750
  - `semi-recliner`: ৳500 – ৳750
  - `lounger`: ৳400 – ৳650
  - `vip`: ৳650 – ৳1,200
  - `royal`: ৳1,200 – ৳1,800
  - `recliner`: ৳1,200 – ৳1,600

### Seat Grid & DOM Details (`/shows/{showId}/seats`)
- Each seat button exposes stable attributes:
  - `data-seat-id="{seatId}"` (e.g., `H07`)
  - `data-seat-state="available|selected|sold|counter-only"`
  - `data-status="Available|Booked|Blocked|Locked"`
  - `data-category="premium|semi-recliner|..."`
  - `aria-selected="true|false"`
  - `aria-label="Row A seat A01, available, Premium, ৳400"`
- **Zoom-to-block behavior**: In compact/overview zoom, first pointer click zooms to the block rather than selecting; clicking again when `data-tap-selects="true"` selects the seat (`aria-selected="true"`).
- **Security / Anti-Bot Gates**:
  - `/login` uses **Cloudflare Turnstile** (`challenges.cloudflare.com`).
  - High-demand shows can activate `hold-policy.turnstileRequired` and/or `Waiting Room` (`queue/{showId}/active`).
  - Therefore, the personal bot should **never** attempt to bypass login/Turnstile/waiting rooms; users sign in manually in the persistent browser profile ahead of time, and the bot alerts the user if a Turnstile challenge or checkout payment (Bangla QR / bKash / SSLCommerz OTP/PIN) requires human action.
