# Star Cineplex Ticket Automation Studio

A personal live ticket watcher, interactive hall seat-map explorer, and assisted Playwright + CDP booking studio for [Star Cineplex](https://starcineplex.com/) (`api.kichole.com`).

Built to eliminate manual refreshing during high-demand movie drops while keeping human verification gates (login, Cloudflare Turnstile, waiting rooms, and bKash/SSLCommerz OTP/PIN) strictly under your direct control.

---

## Features

- **Live Star Cineplex Catalog & Inventory Sync (`app/starcineplex_api.py`)**
  - Polls live movies, all **9 branches** (6 in Dhaka, 3 outside Dhaka), **27 halls**, active shows, hold policies (`maxSeatsHeld`), waiting-room state, and real-time seat availability directly from `https://api.kichole.com`.
- **Interactive Visual Seat Map Explorer (`app/ui.py`)**
  - Renders live hall geometry with screen orientation, section price bands, physical aisles, couple seats, sold/locked indicators, and bot-selected seat highlights.
  - Supports **Primary**, **Backup 1**, and **Backup 2** manual seat-pinning sets, or full automatic best-seat selection when no pins are set.
- **Grid-Aware Seat Selection Engine (`app/seat_picker.py`)**
  - **Branch & Show Filtering**: Ordered branch priority (`#1 → #2 → #3...`), Dhaka / outside-Dhaka toggle, specific dates, showtime window (`timeStart`–`timeEnd`), format preference (`ANY`, `3D_FIRST`, `2D_FIRST`, etc.), and hall exclusions (`noVip`, `noSemi`, `noAtmos`).
  - **Pricing & Category Rules**: Exact BDT price chips (`exactPrices`), min/max price caps (`minPrice`, `maxPrice`), and per-category filtering (`regular`, `premium`, `semi-recliner`, `lounger`, `vip`, `royal`, `recliner`).
  - **Smart Contiguous Block Picker**: Evaluates `Primary → Backup 1 → Backup 2` pinned sets first, then picks contiguous seats in the same row without splitting across physical aisles, prioritizing comfort-zone center seats (avoiding front rows `A`/`B` and outer wings) with configurable row and anywhere-together fallbacks.
- **Native Desktop App & Assisted Checkout (`app/booking.py`)**
  - Launches your local Brave/Chrome/Edge in standalone Desktop App mode (`--app=http://127.0.0.1:8765`) with a persistent browser profile (`app/chrome-profile/`) and non-blocking CDP WebSocket auth checks.
  - **Single-Winner Safety Lock**: In `auto` mode, disarms the watcher immediately after the first match to prevent duplicate bookings.
  - **Safe Human Handoff**: Advances through seat selection and checkout up to your chosen payment option (`BKASH` / `SSLCOMMERZ`) and alerts you whenever human action is needed.

---

## Project Structure

```text
.
├── Start Star Cineplex Studio.bat   # Windows one-click launcher (hidden console)
├── Star Cineplex Studio.vbs         # Windows VBS wrapper launching app/bot.py --app
├── requirements.txt                 # Python dependencies (requests, playwright)
├── README.md                        # Project documentation
└── app/
    ├── bot.py                       # Local HTTP server (127.0.0.1:8765) & live watcher loop
    ├── ui.py                        # Embedded web UI (Booking Studio, Seat Map, Theatres & Rates)
    ├── starcineplex_api.py          # Ki Chole API client & seat-map normalizer
    ├── seat_picker.py               # Show filter & grid-aware seat-block selection engine
    ├── booking.py                   # Playwright + CDP browser automation & CLI dry-run tool
    ├── config.example.json          # Sample configuration template
    ├── ARCHITECTURE.md              # Reverse-engineered API & DOM architecture notes
    └── README.md                    # Quick notes inside app/
```

---

## Prerequisites

- **OS**: Windows (uses Brave, Google Chrome, or Microsoft Edge; web UI and CLI also run anywhere Python 3.11+ is supported)
- **Python**: Python `3.11` – `3.13`
- **Browser**: Brave (preferred), Google Chrome, or Microsoft Edge

---

## Installation

1. **Clone the repository**

   ```bash
   git clone https://github.com/SAADALAHSAN/STAR-CINEPLEX-TICKET-AUTOMATION.git
   cd STAR-CINEPLEX-TICKET-AUTOMATION
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Optional: Create your local config**

   The studio automatically loads defaults and writes `app/config.json` when you save settings in the UI, or you can copy the template first:

   ```powershell
   Copy-Item app\config.example.json app\config.json
   ```

---

## Usage

### 1. Launch the Booking Studio

- **Windows Desktop App Mode (Recommended)**:
  Double-click **`Start Star Cineplex Studio.bat`** (or run `python app/bot.py --app`).
  This starts the local server at `http://127.0.0.1:8765` and opens a standalone Brave/Chrome/Edge app window.

- **Server-Only Mode**:
  ```bash
  python app/bot.py --no-browser
  ```
  Then open `http://127.0.0.1:8765` in your browser.

### 2. Sign In Before Ticket Drop

1. Click **Sign In Account** in the top bar.
2. Sign in to your `starcineplex.com` account and complete any Cloudflare Turnstile prompt manually.
3. Your session stays persisted locally inside `app/chrome-profile/` (excluded from Git via `.gitignore`).

### 3. Configure Rules & Arm Watcher

1. Select the target movie, ordered priority branches, date(s), and showtime window.
2. Set ticket count (`1`–`10+`, respecting `maxSeatsHeld`), price/category filters, and optional **Primary / Backup 1 / Backup 2** seat pins (or leave pins cleared for automatic center-row selection).
3. Choose **Check Only** (`practice`) or **Auto-Reserve** (`auto`), then click **Activate Priority Watch**.

### 4. CLI Dry-Run Mode

Test show matching and seat selection against any currently selling movie without proceeding to checkout:

```bash
python app/booking.py --dry-run --movie <movie-slug> --seats 4
```

Use `--no-keep-open` to close the browser tab automatically after capturing `app/dry-run-seats.png`.

---

## Technical Architecture

Full reverse-engineering notes covering `api.kichole.com` endpoints (`/catalog`, `/inventory`, `/ticketing`), pricing in paisa (`price / 100` BDT), DPoP/auth requirements, and seat-grid DOM attributes are documented in [app/ARCHITECTURE.md](app/ARCHITECTURE.md).

---

## Safety & Guardrails

- **No Anti-Bot Bypass**: Never solves or bypasses Cloudflare Turnstile, login prompts, or waiting room queues; always pauses and notifies you when human input is required.
- **No Unattended Payments**: Stops at the payment gateway screen (`bKash` / `SSLCommerz`) so you manually enter your PIN/OTP.
- **Personal Session Privacy**: `app/chrome-profile/`, `app/config.json`, and runtime logs (`*.log`) are gitignored by default so local credentials and personal preferences are never committed.

---

## Disclaimer

This project is intended for personal convenience and educational study of client-server ticketing workflows. Use responsibly and in accordance with Star Cineplex's terms of service.
