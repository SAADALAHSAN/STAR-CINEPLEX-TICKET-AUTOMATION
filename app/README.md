# Doomsday Bot — Personal Star Cineplex Ticket Helper

Personal watcher, interactive live Seat UI checker, and assisted Playwright booking tool built from reverse engineering `https://starcineplex.com/` (`api.kichole.com`).

## Quick Start

1. Double-click **`Star Cineplex Studio.lnk`** (or `Start Star Cineplex Studio.bat`) in `doomsday-bot/` — launches the standalone Brave Desktop App window directly at `http://127.0.0.1:8765` with no background console clutter.
2. Click **Sign In Account** in the top bar once BEFORE release day and sign into your `starcineplex.com` account (completing Cloudflare Turnstile). Your session and device key stay saved permanently inside `chrome-profile/`.

## Features

- **Live Star Cineplex Sync (`starcineplex_api.py`)**: Pulls live movies, all 9 branches, all 27 halls + tiers, live shows, exact pricing tiers, hold policies, waiting room status, and real-time seat maps directly from `api.kichole.com`.
- **Full Rule Control**:
  - Branch priority ordering (`↑` / `↓`) + Dhaka / Outside Dhaka toggle.
  - Custom ticket quantity (`1`–`10+`, noting Star Cineplex's `maxSeatsHeld=10` per booking) + adjacent non-aisle-splitting requirement.
  - Exact ticket price chips (e.g. pick only `৳500` or only `৳850`), Min/Max price cap, and per-category filtering (`Regular`, `Premium`, `Semi-Recliner`, `Lounger`, `VIP`, `Royal`, `Recliner`, `Couple`).
  - Preferred rows (`A`–`N`), comfort-zone protection (no front `A`/`B` or side wings), and hall exclusions (`No VIP/Royal`, `No Atmos`).
- **Interactive Seat UI Checker**: Inspect live hall layouts with the curved screen arc, section price bands, physical aisles, couple seats, sold/locked indicators, and bot-selected seat highlights — or click seats manually to pin them.
- **Safety & Guardrails**: Never solves or bypasses Cloudflare Turnstile, login, waiting rooms, or bKash/SSLCommerz PIN/OTP. Always pauses and alerts you on human gates or checkout payment.

## CLI Dry-Run Test (Currently Selling Movie)

```powershell
python booking.py --dry-run --movie spider-man-brand-new-day
```
