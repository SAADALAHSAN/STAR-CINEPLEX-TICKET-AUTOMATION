#!/usr/bin/env python3
"""Direct client for Star Cineplex's Ki Chole API gateway (api.kichole.com).

Discovered via reverse engineering https://starcineplex.com/:
- Catalog service: /catalog/api/{movies,venues,halls,genres,languages}
- Inventory service: /inventory/api/shows, /shows/{id}/availability, /hold-policy, /queue/{id}/active
- Ticketing service: /ticketing/api/payments/methods, /orgs/{orgId}/online-schedule-window
"""
from __future__ import annotations

import threading
import time
from typing import Any

import requests

ORG_ID = "0ab00001-0000-0000-0000-000000000001"
API_BASE = "https://api.kichole.com"
STOREFRONT_BASE = "https://starcineplex.com"

# api.kichole.com rejects bare urllib user-agents with 403; browser headers succeed with 200.
DEFAULT_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    ),
    "Accept": "application/json",
    "Origin": STOREFRONT_BASE,
    "Referer": f"{STOREFRONT_BASE}/",
}

CATEGORY_LABELS: dict[str, str] = {
    "regular": "Regular",
    "premium": "Premium",
    "semi-recliner": "Semi-Recliner",
    "lounger": "Lounger",
    "vip": "VIP",
    "royal": "Royal",
    "recliner": "Recliner",
    "couple": "Couple",
    "standard": "Standard",
    "regular-lounger": "Regular & Lounger",
}

ALL_CATEGORIES = [
    "regular",
    "premium",
    "semi-recliner",
    "lounger",
    "vip",
    "royal",
    "recliner",
]


def normalize_category(cat: str | None) -> str:
    raw = (cat or "regular").strip().lower()
    return raw if raw in CATEGORY_LABELS else "regular"


def format_category(cat: str | None) -> str:
    norm = (cat or "regular").strip().lower()
    return CATEGORY_LABELS.get(norm, norm.replace("-", " ").title())


class StarCineplexClient:
    """Thread-safe HTTP client with short TTL caching for catalog and show lookups."""

    def __init__(self, timeout: float = 15.0) -> None:
        self.timeout = timeout
        self._lock = threading.Lock()
        self._cache: dict[str, tuple[float, Any]] = {}
        self._session = requests.Session()
        self._session.headers.update(DEFAULT_HEADERS)

    def _get(self, path: str, params: dict[str, Any] | None = None, ttl: float = 0.0) -> Any:
        key = f"{path}?{sorted(params.items()) if params else ''}"
        now = time.monotonic()
        if ttl > 0:
            with self._lock:
                entry = self._cache.get(key)
                if entry and now - entry[0] < ttl:
                    return entry[1]

        resp = self._session.get(f"{API_BASE}{path}", params=params, timeout=self.timeout)
        resp.raise_for_status()
        data = resp.json()

        if ttl > 0:
            with self._lock:
                self._cache[key] = (now, data)
        return data

    def invalidate_cache(self) -> None:
        with self._lock:
            self._cache.clear()

    def get_movies(self, force: bool = False) -> list[dict[str, Any]]:
        ttl = 0.0 if force else 60.0
        raw = self._get(
            "/catalog/api/movies",
            params={"listing": "active", "orgId": ORG_ID},
            ttl=ttl,
        )
        return sorted(
            raw,
            key=lambda m: (
                0 if m.get("slug") == "avengers-doomsday" else 1 if m.get("isNowShowing") else 2,
                m.get("releaseDate") or "9999-99-99",
                (m.get("title") or {}).get("en", ""),
            ),
        )

    def get_movie(self, slug: str) -> dict[str, Any] | None:
        try:
            return self._get(f"/catalog/api/movies/{slug}", ttl=30.0)
        except requests.HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 404:
                return None
            raise

    def get_venues(self, force: bool = False) -> list[dict[str, Any]]:
        ttl = 0.0 if force else 300.0
        venues = self._get("/catalog/api/venues", ttl=ttl)
        for v in venues:
            v["isDhaka"] = (v.get("cityName") or "").strip().lower() == "dhaka"
        return venues

    def get_halls_for_venue(self, venue_id: str, force: bool = False) -> list[dict[str, Any]]:
        ttl = 0.0 if force else 300.0
        return self._get("/catalog/api/halls", params={"venueId": venue_id}, ttl=ttl)

    def get_all_halls(self, venues: list[dict[str, Any]] | None = None, force: bool = False) -> dict[str, dict[str, Any]]:
        venues = venues or self.get_venues(force=force)
        halls_by_id: dict[str, dict[str, Any]] = {}
        for v in venues:
            for h in self.get_halls_for_venue(v["id"], force=force):
                halls_by_id[h["id"]] = h
        return halls_by_id

    def get_shows(self, force: bool = False) -> list[dict[str, Any]]:
        ttl = 0.0 if force else 10.0
        return self._get("/inventory/api/shows", ttl=ttl)

    def get_show(self, show_id: str) -> dict[str, Any]:
        return self._get(f"/inventory/api/shows/{show_id}", ttl=5.0)

    def get_availability(self, show_id: str) -> dict[str, Any]:
        return self._get(f"/inventory/api/shows/{show_id}/availability", ttl=0.0)

    def get_hold_policy(self, show_id: str) -> dict[str, Any]:
        return self._get(f"/inventory/api/shows/{show_id}/hold-policy", ttl=15.0)

    def get_queue_active(self, show_id: str) -> dict[str, Any]:
        return self._get(f"/inventory/api/queue/{show_id}/active", ttl=0.0)

    def get_payment_methods(self) -> dict[str, Any]:
        return self._get(
            "/ticketing/api/payments/methods",
            params={"orgId": ORG_ID, "inPageQr": "true", "amountPaisa": 65000},
            ttl=300.0,
        )

    def get_schedule_window(self) -> dict[str, Any]:
        return self._get(
            f"/ticketing/api/orgs/{ORG_ID}/online-schedule-window",
            ttl=300.0,
        )

    def get_genres(self, force: bool = False) -> list[dict[str, Any]]:
        ttl = 0.0 if force else 3600.0
        return self._get("/catalog/api/genres", ttl=ttl)

    def get_languages(self, force: bool = False) -> list[dict[str, Any]]:
        ttl = 0.0 if force else 3600.0
        return self._get("/catalog/api/languages", ttl=ttl)

    def get_seat_map(self, seat_map_id: str, force: bool = False) -> dict[str, Any]:
        ttl = 0.0 if force else 3600.0
        return self._get(f"/inventory/api/seat-maps/{seat_map_id}", ttl=ttl)


def _assemble_seat_grid(
    rows_map: dict[str, list[dict[str, Any]]],
    all_cols_set: set[int],
    section_by_row: dict[str, str],
    reverse_cols: bool,
    aisle_layout: dict[str, Any],
    couple_pairs_raw: Any,
) -> tuple[list[int], list[int], list[dict[str, Any]]]:
    """Assemble sorted display columns, aisle markers, couple pairs, and row objects."""
    sorted_cols = sorted(all_cols_set)
    display_cols = list(reversed(sorted_cols)) if reverse_cols else sorted_cols

    couple_partner: dict[str, str] = {}
    if isinstance(couple_pairs_raw, list):
        for pair in couple_pairs_raw:
            seats_pair = pair.get("seats") if isinstance(pair, dict) else pair
            if isinstance(seats_pair, list) and len(seats_pair) == 2:
                a, b = str(seats_pair[0]), str(seats_pair[1])
                couple_partner[a] = b
                couple_partner[b] = a
    elif isinstance(couple_pairs_raw, dict) and isinstance(couple_pairs_raw.get("pairs"), list):
        for pair in couple_pairs_raw["pairs"]:
            if isinstance(pair, list) and len(pair) == 2:
                a, b = str(pair[0]), str(pair[1])
                couple_partner[a] = b
                couple_partner[b] = a

    for row_seats in rows_map.values():
        for st in row_seats:
            if st["label"] in couple_partner:
                st["couplePartner"] = couple_partner[st["label"]]

    def row_sort_key(r_label: str) -> tuple[int, str]:
        return (len(r_label), r_label)

    row_labels = sorted(rows_map.keys(), key=row_sort_key)

    explicit_aisle_cols = set(aisle_layout.get("aisleAfterColumns") or [])
    aisle_after_display_col: set[int] = set()
    for idx in range(len(sorted_cols) - 1):
        c_curr = sorted_cols[idx]
        c_next = sorted_cols[idx + 1]
        if c_curr in explicit_aisle_cols or (c_next - c_curr) > 1:
            aisle_after_display_col.add(c_next if reverse_cols else c_curr)

    rows_out: list[dict[str, Any]] = []
    for r_lbl in row_labels:
        r_seats = sorted(
            rows_map[r_lbl],
            key=lambda x: display_cols.index(x["column"]) if x["column"] in display_cols else x["column"],
        )
        rows_out.append({
            "rowLabel": r_lbl,
            "sectionName": section_by_row.get(r_lbl) or (r_seats[0]["categoryLabel"] if r_seats else ""),
            "seats": r_seats,
        })
    return display_cols, sorted(aisle_after_display_col), rows_out


def build_physical_hall_seat_map_view(
    hall: dict[str, Any],
    raw_seat_map: dict[str, Any],
    venue: dict[str, Any] | None = None,
    movie: dict[str, Any] | None = None,
    observed_pricing: dict[str, int] | None = None,
) -> dict[str, Any]:
    """Normalize a physical /inventory/api/seat-maps/{id} layout for pre-sale viewing & pinning."""
    import json as _json

    meta: dict[str, Any] = {}
    raw_meta = raw_seat_map.get("layoutMeta")
    if isinstance(raw_meta, str) and raw_meta.strip():
        try:
            meta = _json.loads(raw_meta)
        except ValueError:
            meta = {}
    elif isinstance(raw_meta, dict):
        meta = raw_meta

    section_by_row: dict[str, str] = {}
    for band in meta.get("sections") or []:
        bname = (band.get("name") or "").strip()
        if not bname:
            continue
        for r in band.get("rows") or []:
            rk = str(r).strip().upper()
            if rk and rk not in section_by_row:
                section_by_row[rk] = bname

    orientation = raw_seat_map.get("orientation") or {}
    reverse_rows = bool(orientation.get("reverseRowOrder"))
    reverse_cols = bool(orientation.get("reverseColumnOrder"))

    all_cols_set: set[int] = set()
    rows_map: dict[str, list[dict[str, Any]]] = {}
    pricing_by_cat: dict[str, int] = dict(observed_pricing or {})
    total_seats = 0

    for sec in raw_seat_map.get("sections") or []:
        cat = normalize_category(sec.get("category"))
        sec_price = int(sec.get("price") or 0)
        eff_price = pricing_by_cat.get(cat) or sec_price or 50000
        pricing_by_cat.setdefault(cat, eff_price)
        sec_name = (sec.get("name") or "").strip() or format_category(cat)
        for row in sec.get("rows") or []:
            r_lbl = str(row.get("rowLabel") or "").strip().upper()
            if not r_lbl:
                continue
            section_by_row.setdefault(r_lbl, sec_name)
            for s in row.get("seats") or []:
                col = int(s.get("column") or 0)
                width = max(1, int(s.get("width") or 1))
                for offset in range(width):
                    all_cols_set.add(col + offset)
                label = s.get("label") or f"{r_lbl}{col:02d}"
                rows_map.setdefault(r_lbl, []).append({
                    "seatId": label,
                    "row": r_lbl,
                    "column": col,
                    "width": width,
                    "label": label,
                    "category": cat,
                    "categoryLabel": format_category(cat),
                    "pricePaisa": eff_price,
                    "priceBdt": eff_price // 100 if eff_price % 100 == 0 else round(eff_price / 100, 2),
                    "status": "available",
                    "disabled": False,
                    "onlineLocked": False,
                    "wheelchair": bool(s.get("wheelchair")),
                    "selectable": True,
                    "sectionName": section_by_row.get(r_lbl) or sec_name,
                })
                total_seats += 1

    couple_raw = meta.get("coupleSeats")
    display_cols, aisle_cols, rows_out = _assemble_seat_grid(
        rows_map, all_cols_set, section_by_row, reverse_cols, meta, couple_raw
    )

    pricing_summary = [
        {
            "category": cat,
            "categoryLabel": format_category(cat),
            "pricePaisa": p,
            "priceBdt": p // 100,
        }
        for cat, p in sorted(pricing_by_cat.items(), key=lambda x: x[1])
    ]

    fmts = (movie or {}).get("formats") or ["2D"]
    return {
        "isPreSaleLayout": True,
        "show": {
            "id": None,
            "date": (movie or {}).get("localReleaseDate") or (movie or {}).get("releaseDate"),
            "time": None,
            "format": "/".join(fmts),
            "language": (movie or {}).get("language"),
            "status": "Pre-Sale Hall Layout",
            "holdDurationMinutes": 2,
            "availableSeats": total_seats,
            "totalSeats": hall.get("capacity") or total_seats,
            "lockedSeats": 0,
            "bookedSeats": 0,
            "onlineSalesOpen": False,
            "salesWindowOpen": False,
            "onlineSalesCutoffMinutes": 60,
            "pricing": pricing_summary,
        },
        "movie": {
            "id": (movie or {}).get("id"),
            "slug": (movie or {}).get("slug"),
            "title": ((movie or {}).get("title") or {}).get("en", "Selected Movie"),
            "posterUrl": (movie or {}).get("posterUrl"),
        },
        "venue": {
            "id": (venue or {}).get("id") or hall.get("venueId"),
            "shortCode": (venue or {}).get("shortCode"),
            "name": ((venue or {}).get("name") or {}).get("en", "Branch"),
            "slug": (venue or {}).get("slug"),
        },
        "hall": {
            "id": hall["id"],
            "name": (hall.get("name") or {}).get("en", "Hall"),
            "tier": hall.get("tier") or "Standard",
            "capacity": hall.get("capacity") or total_seats,
        },
        "holdPolicy": {"maxSeatsHeld": 10},
        "queue": {},
        "orientation": {"reverseRowOrder": reverse_rows, "reverseColumnOrder": reverse_cols},
        "displayColumns": display_cols,
        "aisleAfterColumns": aisle_cols,
        "rows": rows_out,
    }


def build_seat_map_view(
    show: dict[str, Any],
    availability: dict[str, Any],
    hall: dict[str, Any] | None = None,
    venue: dict[str, Any] | None = None,
    movie: dict[str, Any] | None = None,
    hold_policy: dict[str, Any] | None = None,
    queue_state: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Normalize live show + availability payloads into a rich UI-ready grid layout.

    Mirrors the column/aisle/orientation logic of Star Cineplex's TenantSeatPicker chunk.
    """
    pricing_map: dict[str, int] = {}
    for p in show.get("pricing") or []:
        cat = normalize_category(p.get("category"))
        pricing_map[cat] = int(p.get("price") or 0)

    section_by_row: dict[str, str] = {}
    for band in availability.get("sectionBands") or []:
        bname = (band.get("name") or "").strip()
        if not bname:
            continue
        for r in band.get("rows") or []:
            rk = str(r).strip().upper()
            if rk and rk not in section_by_row:
                section_by_row[rk] = bname

    orientation = availability.get("orientation") or {}
    reverse_rows = bool(orientation.get("reverseRowOrder"))
    reverse_cols = bool(orientation.get("reverseColumnOrder"))

    raw_seats = availability.get("seats") or []
    all_cols_set: set[int] = set()
    rows_map: dict[str, list[dict[str, Any]]] = {}

    for s in raw_seats:
        cat = normalize_category(s.get("category"))
        price_paisa = int(s.get("priceOverride") or pricing_map.get(cat) or 40000)
        col = int(s.get("column") or 0)
        width = max(1, int(s.get("width") or 1))
        for offset in range(width):
            all_cols_set.add(col + offset)

        status_raw = (s.get("status") or "Blocked").strip()
        status_norm = status_raw.lower()
        disabled = bool(s.get("disabled"))
        online_locked = bool(s.get("onlineLocked"))
        selectable = (
            not disabled
            and not online_locked
            and status_norm == "available"
        )

        seat_obj = {
            "seatId": s.get("seatId") or s.get("id") or s.get("label"),
            "row": str(s.get("row") or "").strip().upper(),
            "column": col,
            "width": width,
            "label": s.get("label") or s.get("seatId"),
            "category": cat,
            "categoryLabel": format_category(cat),
            "pricePaisa": price_paisa,
            "priceBdt": price_paisa // 100 if price_paisa % 100 == 0 else round(price_paisa / 100, 2),
            "status": status_norm,
            "disabled": disabled,
            "onlineLocked": online_locked,
            "wheelchair": bool(s.get("wheelchair")),
            "selectable": selectable,
            "sectionName": section_by_row.get(str(s.get("row") or "").strip().upper()) or format_category(cat),
        }
        rows_map.setdefault(seat_obj["row"], []).append(seat_obj)

    # Sort columns and build rows via shared grid builder
    couple_pairs_raw = (
        (availability.get("aisleLayout") or {}).get("coupleSeats")
        or availability.get("coupleSeats")
    )
    aisle_layout = availability.get("aisleLayout") or {}
    display_cols, aisle_cols, rows_out = _assemble_seat_grid(
        rows_map, all_cols_set, section_by_row, reverse_cols, aisle_layout, couple_pairs_raw
    )

    pricing_summary = [
        {
            "category": normalize_category(p.get("category")),
            "categoryLabel": format_category(p.get("category")),
            "pricePaisa": int(p.get("price") or 0),
            "priceBdt": int(p.get("price") or 0) // 100,
        }
        for p in (show.get("pricing") or [])
    ]

    return {
        "isPreSaleLayout": False,
        "show": {
            "id": show["id"],
            "date": show.get("date"),
            "time": show.get("time"),
            "format": show.get("format"),
            "language": show.get("language"),
            "status": show.get("status"),
            "holdDurationMinutes": show.get("holdDurationMinutes"),
            "availableSeats": availability.get("availableSeats", show.get("availableSeats")),
            "totalSeats": availability.get("totalSeats", show.get("totalSeats")),
            "lockedSeats": availability.get("lockedSeats", 0),
            "bookedSeats": availability.get("bookedSeats", 0),
            "onlineSalesOpen": availability.get("onlineSalesOpen", True),
            "salesWindowOpen": availability.get("salesWindowOpen", True),
            "onlineSalesCutoffMinutes": availability.get("onlineSalesCutoffMinutes"),
            "pricing": pricing_summary,
        },
        "movie": {
            "id": (movie or {}).get("id") or show.get("movieId"),
            "slug": (movie or {}).get("slug"),
            "title": ((movie or {}).get("title") or {}).get("en", "Selected Movie"),
            "posterUrl": (movie or {}).get("posterUrl"),
        },
        "venue": {
            "id": (venue or {}).get("id") or show.get("venueId"),
            "shortCode": (venue or {}).get("shortCode"),
            "name": ((venue or {}).get("name") or {}).get("en", "Branch"),
            "slug": (venue or {}).get("slug"),
        },
        "hall": {
            "id": (hall or {}).get("id") or show.get("hallId"),
            "name": ((hall or {}).get("name") or {}).get("en", "Hall"),
            "tier": (hall or {}).get("tier") or "Standard",
            "capacity": (hall or {}).get("capacity"),
        },
        "holdPolicy": hold_policy or {},
        "queue": queue_state or {},
        "orientation": {"reverseRowOrder": reverse_rows, "reverseColumnOrder": reverse_cols},
        "displayColumns": display_cols,
        "aisleAfterColumns": aisle_cols,
        "rows": rows_out,
    }
