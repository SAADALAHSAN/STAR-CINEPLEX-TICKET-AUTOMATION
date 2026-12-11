#!/usr/bin/env python3
"""Doomsday Bot: Personal Star Cineplex Watcher, Seat Map Explorer & Assisted Booker.

Run:  python bot.py   then open http://127.0.0.1:8765
"""
from __future__ import annotations

import argparse
import json
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from booking import (
    check_profile_auth_quick,
    ensure_app_browser,
    execute_booking,
    is_cdp_up,
    is_port_open,
    open_login_browser,
)
from seat_picker import find_best_show_and_seats, pick_seats_on_map
from starcineplex_api import (
    ALL_CATEGORIES,
    StarCineplexClient,
    build_physical_hall_seat_map_view,
    build_seat_map_view,
    normalize_category,
)
from ui import UI

HERE = Path(__file__).parent
CONFIG_FILE = HERE / "config.json"

DEFAULT_CONFIG: dict[str, Any] = {
    "movieSlug": "avengers-doomsday",
    "outsideDhaka": False,
    "branches": ["CPU", "BSC", "SKS", "SS"],
    "seats": 6,
    "requireAdjacent": True,
    "minPrice": None,
    "maxPrice": 650,
    "exactPrices": [],
    "allowedCategories": list(ALL_CATEGORIES),
    "noVip": False,
    "noSemi": False,
    "noAtmos": False,
    "comfortOnly": True,
    "prefRows": ["E", "F", "G", "H", "J"],
    "rowFallback": True,
    "anywhereTogetherFallback": True,
    "includeWheelchair": False,
    "pinnedSeatIds": [],
    "backupSeatSets": [[], []],
    "dates": [],
    "timeStart": "14:00",
    "timeEnd": "23:00",
    "formatPref": "3D_FIRST",
    "checkoutPref": "BKASH",
    "mode": "auto",
    "autoStart": False,
    "pollSec": 10,
    "soundAlert": True,
    "armed": False,
}

config: dict[str, Any] = dict(DEFAULT_CONFIG)
if CONFIG_FILE.exists():
    try:
        loaded = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            # Migrate older branch names or partial configs safely
            config.update(loaded)
    except Exception:
        pass

client = StarCineplexClient()
state_lock = threading.Lock()
state: dict[str, Any] = {
    "status": "Ready to watch",
    "phase": "idle",
    "last_check": None,
    "found": False,
    "onSale": False,
    "alertSeq": 0,
    "alertMessage": "",
    "runningBooking": False,
    "auth": {"signedIn": None, "detail": "Click Check Auth or Sign In"},
    "matchedShow": None,
    "lastEvaluation": [],
    "log": [],
}

wake_event = threading.Event()


LOG_FILE = HERE / "bot.log"


def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    with state_lock:
        state["log"] = (state["log"] + [line])[-120:]
    try:
        with LOG_FILE.open("a", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        pass
    try:
        print(line, flush=True)
    except (OSError, UnicodeEncodeError):
        pass


def set_status(phase: str, message: str, alert: bool = False) -> None:
    with state_lock:
        state["phase"] = phase
        state["status"] = message
        if alert:
            state["alertSeq"] += 1
            state["alertMessage"] = message


def _run_booking_async(show_id: str, seat_ids: list[str], cfg_snapshot: dict[str, Any], mode: str) -> None:
    with state_lock:
        if state["runningBooking"]:
            log("Booking browser already running; skipping duplicate launch.")
            return
        state["runningBooking"] = True
    try:
        def status_cb(phase: str, msg: str) -> None:
            set_status(phase, msg, alert=(phase in ("ACTION_NEEDED", "PAYMENT_READY", "WAITING_ROOM")))

        res = execute_booking(
            show_id,
            seat_ids,
            cfg_snapshot,
            mode=mode,
            log_cb=log,
            status_cb=status_cb,
            keep_open=True,
        )
        if res.get("ok"):
            set_status(res.get("state", "DONE"), res.get("message", "Completed"), alert=True)
        else:
            set_status(res.get("state", "WARN"), res.get("message", "Did not complete"), alert=True)
        threading.Thread(target=_refresh_auth_status, daemon=True).start()
    except Exception as exc:
        log(f"Booking execution error: {exc}")
        set_status("ERROR", f"Booking error: {exc}", alert=True)
    finally:
        with state_lock:
            state["runningBooking"] = False


def perform_live_check(trigger_booking: bool = False) -> dict[str, Any]:
    with state_lock:
        cfg_snap = json.loads(json.dumps(config))

    res = find_best_show_and_seats(client, cfg_snap, force_refresh=True)
    movie = res.get("movieFound")
    mtitle = ((movie or {}).get("title") or {}).get("en") or cfg_snap.get("movieSlug")
    winner = res.get("winner")

    with state_lock:
        state["last_check"] = time.strftime("%H:%M:%S")
        state["onSale"] = bool(res.get("onSale"))
        state["lastEvaluation"] = res.get("evaluated", [])[:25]
        if winner:
            smap = winner["seatMap"]
            pick = winner["pick"]
            state["found"] = True
            state["matchedShow"] = {
                "showId": smap["show"]["id"],
                "movieSlug": cfg_snap.get("movieSlug"),
                "movieTitle": mtitle,
                "venueCode": smap["venue"]["shortCode"],
                "venueName": smap["venue"]["name"],
                "hallName": smap["hall"]["name"],
                "hallTier": smap["hall"]["tier"],
                "date": smap["show"]["date"],
                "time": smap["show"]["time"],
                "format": smap["show"]["format"],
                "seatIds": pick["seatIds"],
                "totalBdt": pick["totalBdt"],
                "reason": pick["reason"],
            }
        else:
            state["found"] = False
            state["matchedShow"] = None

    if not movie:
        msg = f"Movie '{cfg_snap.get('movieSlug')}' not found in Star Cineplex catalog."
        set_status("idle", msg)
        log(msg)
    elif not res["onSale"]:
        msg = f"Watching {mtitle}. Not on sale yet (0 shows in inventory)."
        set_status("watching", msg)
        log(f"Checked {mtitle}: not on sale yet.")
    elif not winner:
        msg = f"{mtitle} IS ON SALE ({res['candidateShowsCount']} shows), but no show matches all seat/price/row rules."
        set_status("no_match", msg, alert=cfg_snap.get("armed", False))
        log(msg)
    else:
        smap = winner["seatMap"]
        pick = winner["pick"]
        msg = (
            f"MATCH! {mtitle} @ {smap['venue']['shortCode']} {smap['hall']['name']} "
            f"({smap['show']['date']} {smap['show']['time']} {smap['show']['format']}) -> "
            f"{', '.join(pick['seatIds'])} (৳{pick['totalBdt']})"
        )
        log(msg)
        if trigger_booking and cfg_snap.get("armed"):
            mode = cfg_snap.get("mode", "auto")
            set_status("launching", f"Launching browser ({mode} mode): {msg}", alert=True)
            if mode == "auto":
                # Single-winner lock: disarm immediately so we never double-buy
                with state_lock:
                    config["armed"] = False
                    CONFIG_FILE.write_text(json.dumps(config, indent=2), encoding="utf-8")
                log("Auto-disarmed after match to guarantee single-winner safety (no double buying).")
            threading.Thread(
                target=_run_booking_async,
                args=(smap["show"]["id"], pick["seatIds"], cfg_snap, mode),
                daemon=True,
            ).start()
        else:
            set_status("matched", msg, alert=True)

    return res


def watcher_loop() -> None:
    log("Live Star Cineplex API watcher started.")
    # Initial auth check (non-blocking)
    threading.Thread(target=_refresh_auth_status, daemon=True).start()

    while True:
        with state_lock:
            armed = bool(config.get("armed"))
            poll_sec = max(3, int(config.get("pollSec") or 10))
        if armed:
            try:
                perform_live_check(trigger_booking=True)
            except Exception as exc:
                log(f"Watcher check error: {exc}")
                set_status("error", f"Check error: {exc}")
        wake_event.wait(timeout=poll_sec)
        wake_event.clear()


def _refresh_auth_status() -> dict[str, Any]:
    res = check_profile_auth_quick()
    with state_lock:
        state["auth"] = res
    return res


def _build_catalog_payload(force: bool = False) -> dict[str, Any]:
    movies = client.get_movies(force=force)
    venues = client.get_venues(force=force)
    halls_by_id = client.get_all_halls(venues, force=force)
    shows = client.get_shows(force=force)
    pay = client.get_payment_methods()
    window = client.get_schedule_window()
    try:
        genre_map = {g["slug"]: (g.get("name") or {}).get("en") or g["slug"] for g in client.get_genres(force=force)}
    except Exception:
        genre_map = {}
    try:
        lang_map = {l["code"]: (l.get("name") or {}).get("en") or l["code"] for l in client.get_languages(force=force)}
    except Exception:
        lang_map = {}

    show_counts_by_movie: dict[str, int] = {}
    shows_out = []
    all_prices: set[int] = set()
    observed_cats: set[str] = set()
    for s in shows:
        mid = s.get("movieId")
        if mid:
            show_counts_by_movie[mid] = show_counts_by_movie.get(mid, 0) + 1
        pricing = []
        for p in (s.get("pricing") or []):
            cat = normalize_category(p.get("category"))
            amt = int(p.get("price") or 0) // 100
            pricing.append({"category": cat, "priceBdt": amt})
            observed_cats.add(cat)
            all_prices.add(amt)
        h = halls_by_id.get(s.get("hallId") or "") or {}
        shows_out.append({
            "id": s["id"],
            "movieId": mid,
            "venueId": s.get("venueId"),
            "hallId": s.get("hallId"),
            "hallName": (h.get("name") or {}).get("en", "Hall"),
            "hallTier": h.get("tier") or "Standard",
            "date": s.get("date"),
            "time": s.get("time"),
            "format": s.get("format"),
            "status": s.get("status"),
            "availableSeats": s.get("availableSeats"),
            "totalSeats": s.get("totalSeats"),
            "holdDurationMinutes": s.get("holdDurationMinutes"),
            "effectiveOnlineSalesCutoffMinutes": s.get("effectiveOnlineSalesCutoffMinutes"),
            "pricing": pricing,
        })

    halls_by_venue: dict[str, list[dict[str, Any]]] = {}
    for h in halls_by_id.values():
        halls_by_venue.setdefault(h["venueId"], []).append({
            "id": h["id"],
            "name": (h.get("name") or {}).get("en"),
            "tier": h.get("tier") or "Standard",
            "capacity": h.get("capacity"),
            "seatMapId": h.get("seatMapId"),
        })

    venues_out = []
    for v in venues:
        venues_out.append({
            "id": v["id"],
            "shortCode": v.get("shortCode"),
            "name": (v.get("name") or {}).get("en"),
            "slug": v.get("slug"),
            "cityName": v.get("cityName"),
            "isDhaka": bool(v.get("isDhaka")),
            "address": (v.get("address") or {}).get("en"),
            "houseHours": v.get("houseHours") or {},
            "halls": sorted(halls_by_venue.get(v["id"], []), key=lambda x: x["name"] or ""),
        })

    movies_out = []
    for m in movies:
        raw_genres = m.get("genres") or []
        movies_out.append({
            "id": m["id"],
            "slug": m.get("slug"),
            "title": (m.get("title") or {}).get("en"),
            "titleBn": (m.get("title") or {}).get("bn"),
            "posterUrl": m.get("posterUrl"),
            "bannerUrl": m.get("bannerUrl"),
            "backdropUrl": m.get("backdropUrl") or m.get("bannerUrl"),
            "trailerUrl": m.get("trailerUrl"),
            "synopsis": (m.get("synopsis") or {}).get("en"),
            "genreSlugs": raw_genres,
            "genres": [genre_map.get(g, g.replace("-", " ").title()) for g in raw_genres],
            "duration": m.get("duration"),
            "certificate": m.get("certificate"),
            "rating": m.get("rating"),
            "ratingCount": m.get("ratingCount"),
            "releaseDate": m.get("releaseDate"),
            "localReleaseDate": m.get("localReleaseDate"),
            "bdReleaseMode": m.get("bdReleaseMode"),
            "isNowShowing": bool(m.get("isNowShowing")),
            "isUpcoming": bool(m.get("isUpcoming")),
            "formats": m.get("formats") or [],
            "language": m.get("language"),
            "languageName": lang_map.get(m.get("language") or "", (m.get("language") or "").upper()),
            "showCount": show_counts_by_movie.get(m["id"], 0),
        })

    cats_ordered = [c for c in ALL_CATEGORIES if not observed_cats or c in observed_cats]
    for c in sorted(observed_cats):
        if c not in cats_ordered:
            cats_ordered.append(c)

    return {
        "movies": movies_out,
        "venues": venues_out,
        "shows": shows_out,
        "availablePrices": sorted(all_prices),
        "categories": cats_ordered or list(ALL_CATEGORIES),
        "paymentMethods": pay.get("methods") or [],
        "guestCheckoutEnabled": pay.get("guestCheckoutEnabled", False),
        "visibilityHorizonDays": window.get("visibilityHorizonDays", 2),
    }


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, payload: Any, code: int = 200) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _send_html(self, html: str) -> None:
        data = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _read_json_body(self) -> dict[str, Any]:
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length > 0 else b"{}"
        return json.loads(raw.decode("utf-8") or "{}")

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)
        try:
            if parsed.path == "/api/status":
                if is_cdp_up():
                    _refresh_auth_status()
                with state_lock:
                    snap = json.loads(json.dumps(state))
                self._send_json(snap)
            elif parsed.path == "/api/config":
                with state_lock:
                    snap = json.loads(json.dumps(config))
                self._send_json(snap)
            elif parsed.path == "/api/catalog":
                force = qs.get("force", ["0"])[0] == "1"
                self._send_json(_build_catalog_payload(force=force))
            elif parsed.path == "/api/show-seats":
                show_id = (qs.get("showId") or [""])[0].strip()
                if not show_id:
                    self._send_json({"error": "Missing showId"}, 400)
                    return
                show = client.get_show(show_id)
                avail = client.get_availability(show_id)
                policy = client.get_hold_policy(show_id)
                queue_st = client.get_queue_active(show_id)
                venues = client.get_venues()
                venue = next((v for v in venues if v["id"] == show.get("venueId")), None)
                halls = client.get_halls_for_venue(show["venueId"]) if show.get("venueId") else []
                hall = next((h for h in halls if h["id"] == show.get("hallId")), None)
                movies = client.get_movies()
                movie = next((m for m in movies if m["id"] == show.get("movieId")), None)
                smap = build_seat_map_view(
                    show, avail, hall=hall, venue=venue, movie=movie, hold_policy=policy, queue_state=queue_st
                )
                with state_lock:
                    cfg_snap = json.loads(json.dumps(config))
                pick = pick_seats_on_map(smap, cfg_snap)
                self._send_json({"seatMap": smap, "botPick": pick})
            elif parsed.path == "/api/hall-seats":
                hall_id = (qs.get("hallId") or [""])[0].strip()
                movie_slug = (qs.get("movieSlug") or [""])[0].strip()
                if not hall_id:
                    self._send_json({"error": "Missing hallId"}, 400)
                    return
                venues = client.get_venues()
                halls_by_id = client.get_all_halls(venues)
                hall = halls_by_id.get(hall_id)
                if not hall or not hall.get("seatMapId"):
                    self._send_json({"error": "Hall seat map not found"}, 404)
                    return
                venue = next((v for v in venues if v["id"] == hall.get("venueId")), None)
                movies = client.get_movies()
                movie = next((m for m in movies if m.get("slug") == movie_slug), None)
                raw_sm = client.get_seat_map(hall["seatMapId"])
                observed_pricing: dict[str, int] = {}
                for sh in client.get_shows():
                    if sh.get("hallId") == hall_id:
                        for p in sh.get("pricing") or []:
                            cat = normalize_category(p.get("category"))
                            amt = int(p.get("price") or 0)
                            if cat and amt > 0:
                                observed_pricing.setdefault(cat, amt)
                smap = build_physical_hall_seat_map_view(
                    hall, raw_sm, venue=venue, movie=movie, observed_pricing=observed_pricing
                )
                with state_lock:
                    cfg_snap = json.loads(json.dumps(config))
                pick = pick_seats_on_map(smap, cfg_snap)
                self._send_json({"seatMap": smap, "botPick": pick})
            else:
                self._send_html(UI)
        except Exception as exc:
            self._send_json({"error": str(exc)}, 500)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            body = self._read_json_body()
            if parsed.path == "/api/config":
                with state_lock:
                    prev_slug = config.get("movieSlug")
                    config.update(body)
                    new_slug = config.get("movieSlug")
                    CONFIG_FILE.write_text(json.dumps(config, indent=2), encoding="utf-8")
                    was_armed = bool(config.get("armed"))
                    if new_slug != prev_slug:
                        state["found"] = False
                        state["onSale"] = False
                        state["matchedShow"] = None
                        state["lastEvaluation"] = []
                        state["last_check"] = None
                log("Configuration saved.")
                if was_armed:
                    set_status("watching", "Watching Star Cineplex inventory...")
                    wake_event.set()
                else:
                    set_status("idle", "Configuration saved (disarmed)")
                self._send_json({"ok": True})
            elif parsed.path == "/api/live-check":
                if body:
                    with state_lock:
                        config.update(body)
                        CONFIG_FILE.write_text(json.dumps(config, indent=2), encoding="utf-8")
                res = perform_live_check(trigger_booking=False)
                # Simplify response without dumping 200KB seat list unless needed
                winner_brief = None
                if res.get("winner"):
                    smap = res["winner"]["seatMap"]
                    pick = res["winner"]["pick"]
                    winner_brief = {
                        "showId": smap["show"]["id"],
                        "venueCode": smap["venue"]["shortCode"],
                        "venueName": smap["venue"]["name"],
                        "hallName": smap["hall"]["name"],
                        "date": smap["show"]["date"],
                        "time": smap["show"]["time"],
                        "format": smap["show"]["format"],
                        "pick": {
                            "seatIds": pick["seatIds"],
                            "totalBdt": pick["totalBdt"],
                            "reason": pick["reason"],
                        },
                    }
                self._send_json({
                    "ok": True,
                    "onSale": res["onSale"],
                    "candidateShowsCount": res["candidateShowsCount"],
                    "evaluated": res["evaluated"][:25],
                    "winner": winner_brief,
                })
            elif parsed.path == "/api/book-now":
                show_id = (body.get("showId") or "").strip()
                seat_ids = body.get("seatIds") or []
                mode = body.get("mode") or config.get("mode") or "practice"
                if not show_id or not seat_ids:
                    self._send_json({"error": "showId and seatIds are required"}, 400)
                    return
                with state_lock:
                    cfg_snap = json.loads(json.dumps(config))
                threading.Thread(
                    target=_run_booking_async,
                    args=(show_id, seat_ids, cfg_snap, mode),
                    daemon=True,
                ).start()
                self._send_json({"ok": True, "message": f"Started Brave App ({mode} mode) for {', '.join(seat_ids)}"})
            elif parsed.path == "/api/open-login":
                target_url = body.get("url") or "https://starcineplex.com/login"

                def _login_status_cb(phase: str, msg: str) -> None:
                    if phase == "SIGNED_IN":
                        with state_lock:
                            state["auth"] = {"signedIn": True, "detail": "Signed in & saved in App"}
                    set_status(phase, msg, alert=(phase in ("ACTION_NEEDED", "PAYMENT_READY", "WAITING_ROOM")))

                threading.Thread(
                    target=open_login_browser,
                    kwargs={
                        "target_url": target_url,
                        "log_cb": log,
                        "status_cb": _login_status_cb,
                    },
                    daemon=True,
                ).start()
                self._send_json({"ok": True})
            elif parsed.path == "/api/check-auth":
                auth = _refresh_auth_status()
                self._send_json({"ok": True, "auth": auth})
            else:
                self._send_json({"error": "Unknown endpoint"}, 404)
        except Exception as exc:
            self._send_json({"error": str(exc)}, 500)

    def log_message(self, *args: Any) -> None:
        pass


class ExclusiveHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = False


def _ensure_stdio_for_pythonw() -> None:
    """When launched under pythonw.exe (no console), sys.stdout/stderr are None; bind them to app/server.log."""
    log_path = HERE / "server.log"
    if sys.stdout is None:
        sys.stdout = open(log_path, "a", encoding="utf-8", errors="replace")
    if sys.stderr is None:
        sys.stderr = sys.stdout


if __name__ == "__main__":
    _ensure_stdio_for_pythonw()
    ap = argparse.ArgumentParser(description="Star Cineplex Personal Booking Studio")
    ap.add_argument("--app", action="store_true", help="Launch Brave in standalone Desktop App mode")
    ap.add_argument("--no-browser", action="store_true", help="Start HTTP backend only without opening Brave App")
    args, _ = ap.parse_known_args()

    # Single-instance handoff: if Studio server is already running, focus/open the App window and exit cleanly.
    if is_port_open("127.0.0.1", 8765):
        if not args.no_browser:
            ensure_app_browser(open_ui=True)
        sys.exit(0)

    threading.Thread(target=watcher_loop, daemon=True).start()
    print("Doomsday Bot UI: http://127.0.0.1:8765  (Ctrl+C to stop)", flush=True)
    server = ExclusiveHTTPServer(("127.0.0.1", 8765), Handler)

    if not args.no_browser:
        def _open_ui_once() -> None:
            time.sleep(0.35)
            ok, err = ensure_app_browser(open_ui=True)
            if not ok and err:
                log(err)
                set_status("ACTION_NEEDED", err, alert=True)

        threading.Thread(target=_open_ui_once, daemon=True).start()

    server.serve_forever()
