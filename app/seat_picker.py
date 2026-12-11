#!/usr/bin/env python3
"""Rule evaluation, show matching, and grid-aware seat-block selection engine.

Handles all user constraints:
- Ordered branch priority (#1, #2, #3...) + Dhaka / Outside Dhaka
- Specific dates, showtime time-window (start/end), format priority (3D/2D/Atmos)
- Hall tier filtering (No VIP/Royal, No Atmos, optional specific halls)
- Exact seat category selection + Semi-Recliner/Recliner skip + Min/Max/Exact ৳ price filters
- Exact ticket quantity (1..10+ with maxSeatsHeld awareness), adjacency without crossing aisles
- Preferred rows, comfort zone (no front A/B, no side wings/corners), and manual seat pins
"""
from __future__ import annotations

from datetime import datetime
from typing import Any

from starcineplex_api import (
    ALL_CATEGORIES,
    StarCineplexClient,
    build_seat_map_view,
    normalize_category,
)


def parse_hhmm(time_str: str | None) -> int:
    if not time_str or ":" not in time_str:
        return -1
    hh, mm = time_str.strip().split(":", 1)
    try:
        return int(hh) * 60 + int(mm[:2])
    except ValueError:
        return -1


def format_time_12h(time_str: str | None) -> str:
    if not time_str or ":" not in time_str:
        return time_str or ""
    hh, mm = time_str.strip().split(":", 1)
    try:
        h = int(hh)
        m = int(mm[:2])
    except ValueError:
        return time_str
    ampm = "PM" if h >= 12 else "AM"
    h12 = h % 12 or 12
    return f"{h12}:{m:02d} {ampm}"


def show_passes_filters(
    show: dict[str, Any],
    venue: dict[str, Any],
    hall: dict[str, Any] | None,
    cfg: dict[str, Any],
) -> tuple[bool, str]:
    """Return (True, '') if the show matches user metadata rules, else (False, reason)."""
    if (show.get("status") or "").lower() != "selling":
        return False, f"Show status is {show.get('status')}"

    if (show.get("effectiveSalesChannel") or "").lower() == "counter":
        return False, "Counter-only show"

    need = max(1, int(cfg.get("seats", 4)))
    avail_count = int(show.get("availableSeats") or 0)
    if avail_count < min(need, 10):
        return False, f"Only {avail_count} seats available"

    # Cutoff time check for today's shows
    now = datetime.now()
    show_date = show.get("date") or ""
    show_time = show.get("time") or ""
    cutoff_mins = int(show.get("effectiveOnlineSalesCutoffMinutes") or 60)
    if show_date and show_time:
        try:
            show_dt = datetime.strptime(f"{show_date} {show_time[:5]}", "%Y-%m-%d %H:%M")
            mins_until = (show_dt - now).total_seconds() / 60.0
            if mins_until <= cutoff_mins:
                return False, f"Within {cutoff_mins}m online cutoff"
        except ValueError:
            pass

    # Date filter
    dates = [d for d in (cfg.get("dates") or []) if d and d != "ANY"]
    if dates and show_date not in dates:
        return False, f"Date {show_date} not in selected dates"

    # Time window filter
    win_start = parse_hhmm(cfg.get("timeStart") or "00:00")
    win_end = parse_hhmm(cfg.get("timeEnd") or "23:59")
    sh_mins = parse_hhmm(show_time)
    if win_start >= 0 and win_end >= 0 and sh_mins >= 0:
        if sh_mins < win_start or sh_mins > win_end:
            return False, f"Time {format_time_12h(show_time)} outside window"

    # Format filter
    fmt = (show.get("format") or "2D").upper()
    fmt_pref = (cfg.get("formatPref") or "3D_FIRST").upper()
    if fmt_pref == "3D_ONLY" and fmt != "3D":
        return False, "Format is 2D (3D only selected)"
    if fmt_pref == "2D_ONLY" and fmt != "2D":
        return False, "Format is 3D (2D only selected)"

    # Hall tier filters
    hall_tier = ((hall or {}).get("tier") or "").strip().lower()
    hall_name = (((hall or {}).get("name") or {}).get("en") or "").lower()
    if cfg.get("noVip") and (
        hall_tier in ("vip", "royal", "recliner")
        or "vip" in hall_name
        or "royal" in hall_name
        or "recliner" in hall_name
    ):
        return False, f"VIP/Royal hall skipped ({(hall or {}).get('name', {}).get('en', hall_tier)})"

    if cfg.get("noAtmos") and (hall_tier == "atmos" or "atmos" in hall_name):
        return False, "Atmos hall skipped"

    allowed_halls = cfg.get("allowedHalls") or []
    if allowed_halls and show.get("hallId") not in allowed_halls:
        return False, "Hall not in selected halls"

    # Quick price/category sanity check before fetching availability
    pricing = show.get("pricing") or []
    if pricing and not any(_pricing_entry_allowed(p, cfg) for p in pricing):
        return False, "No seat tier/price matches your price & category filters"

    return True, ""


def _pricing_entry_allowed(entry: dict[str, Any], cfg: dict[str, Any]) -> bool:
    cat = normalize_category(entry.get("category"))
    price_bdt = int(entry.get("price") or 0) // 100
    return _seat_price_cat_allowed(cat, price_bdt, cfg)


def _seat_price_cat_allowed(cat: str, price_bdt: float | int, cfg: dict[str, Any]) -> bool:
    allowed_cats = cfg.get("allowedCategories")
    if allowed_cats:
        allowed_set = {normalize_category(c) for c in allowed_cats}
        if cat not in allowed_set:
            return False

    if cfg.get("noVip") and cat in ("vip", "royal", "recliner"):
        return False
    if cfg.get("noSemi") and cat in ("semi-recliner", "recliner"):
        return False

    min_price = cfg.get("minPrice")
    max_price = cfg.get("maxPrice")
    exact_prices = cfg.get("exactPrices") or []

    if exact_prices:
        if int(price_bdt) not in {int(x) for x in exact_prices}:
            return False
    if min_price is not None and str(min_price).strip() != "":
        if float(price_bdt) < float(min_price):
            return False
    if max_price is not None and str(max_price).strip() != "":
        if float(price_bdt) > float(max_price):
            return False

    return True


def _is_comfort_seat(
    seat: dict[str, Any],
    row_seats: list[dict[str, Any]],
    display_cols: list[int],
    cfg: dict[str, Any],
) -> bool:
    if not cfg.get("comfortOnly"):
        return True
    row_lbl = seat["row"]
    # Front rows A and B are too close to the screen
    if row_lbl in ("A", "B"):
        return False
    # Side wings / far corners: outer ~15% of columns in rows with >= 10 seats
    if len(row_seats) >= 10:
        cols_in_row = sorted(s["column"] for s in row_seats)
        min_c, max_c = cols_in_row[0], cols_in_row[-1]
        span = max_c - min_c
        if span >= 8:
            wing_margin = max(2, round(span * 0.14))
            if seat["column"] < min_c + wing_margin or seat["column"] > max_c - wing_margin:
                return False
    return True


def pick_seats_on_map(
    seat_map: dict[str, Any],
    cfg: dict[str, Any],
) -> dict[str, Any]:
    """Select the optimal seat group on a normalized seat_map_view according to cfg.

    Returns:
      {
        "matched": bool,
        "seats": [...],
        "seatIds": [...],
        "totalPaisa": int,
        "totalBdt": int,
        "reason": str,
        "pinnedUsed": bool,
        "usedFallbackRow": bool,
      }
    """
    need_requested = max(1, int(cfg.get("seats", 4)))
    max_held = int((seat_map.get("holdPolicy") or {}).get("maxSeatsHeld") or 10)
    need = min(need_requested, max_held)
    require_adjacent = cfg.get("requireAdjacent", True)
    pref_rows = [str(r).strip().upper() for r in (cfg.get("prefRows") or []) if str(r).strip()]
    row_fallback = cfg.get("rowFallback", True)
    anywhere_fallback = cfg.get("anywhereTogetherFallback", True)
    comfort_only = bool(cfg.get("comfortOnly", True))
    include_wheelchair = bool(cfg.get("includeWheelchair", False))
    display_cols: list[int] = seat_map.get("displayColumns") or []
    aisle_after_cols = set(seat_map.get("aisleAfterColumns") or [])

    all_seats_by_id: dict[str, dict[str, Any]] = {}
    for row_obj in seat_map.get("rows") or []:
        for st in row_obj.get("seats") or []:
            all_seats_by_id[st["seatId"]] = st

    # 1. Check Primary pinned set, then Backup Set 1, then Backup Set 2
    backup_sets = cfg.get("backupSeatSets") or []
    pin_slots: list[tuple[str, list[str]]] = [
        ("Primary", [str(x).strip() for x in (cfg.get("pinnedSeatIds") or []) if str(x).strip()]),
        ("Backup 1", [str(x).strip() for x in (backup_sets[0] if len(backup_sets) > 0 else []) if str(x).strip()]),
        ("Backup 2", [str(x).strip() for x in (backup_sets[1] if len(backup_sets) > 1 else []) if str(x).strip()]),
    ]
    for slot_idx, (slot_name, slot_ids) in enumerate(pin_slots):
        if not slot_ids:
            continue
        pinned_seats = [
            all_seats_by_id[sid]
            for sid in slot_ids
            if sid in all_seats_by_id and all_seats_by_id[sid]["selectable"]
        ]
        if len(pinned_seats) == len(slot_ids) and len(pinned_seats) <= max_held:
            total_paisa = sum(s["pricePaisa"] for s in pinned_seats)
            label_msg = (
                f"Matched your {len(pinned_seats)} manually pinned seats"
                if slot_idx == 0
                else f"Higher seat set taken, matched {slot_name} ({len(pinned_seats)} seats)"
            )
            return {
                "matched": True,
                "seats": pinned_seats,
                "seatIds": [s["seatId"] for s in pinned_seats],
                "totalPaisa": total_paisa,
                "totalBdt": total_paisa // 100,
                "reason": label_msg,
                "pinnedUsed": True,
                "pinSetIndex": slot_idx,
                "usedFallbackRow": slot_idx > 0,
            }

    # Build display-column index map
    col_pos = {c: idx for idx, c in enumerate(display_cols)}

    # Row order preference rank
    pref_rank = {r: idx for idx, r in enumerate(pref_rows)}

    def row_candidates(
        row_obj: dict[str, Any],
        allow_non_pref: bool,
        ignore_comfort: bool = False,
    ) -> list[tuple[float, list[dict[str, Any]], str]]:
        r_lbl = row_obj["rowLabel"]
        is_pref = (not pref_rows) or (r_lbl in pref_rank)
        if not is_pref and not allow_non_pref:
            return []
        if comfort_only and not ignore_comfort and r_lbl in ("A", "B"):
            return []

        row_seats = row_obj.get("seats") or []
        eligible: list[dict[str, Any]] = []
        for s in row_seats:
            if not s["selectable"]:
                continue
            if s.get("wheelchair") and not include_wheelchair:
                continue
            if not _seat_price_cat_allowed(s["category"], s["priceBdt"], cfg):
                continue
            if not ignore_comfort and not _is_comfort_seat(s, row_seats, display_cols, cfg):
                continue
            eligible.append(s)

        if len(eligible) < need:
            return []

        # Sort eligible seats in visual left-to-right display order
        eligible.sort(key=lambda x: col_pos.get(x["column"], x["column"]))
        row_center_pos = (len(display_cols) - 1) / 2.0 if display_cols else 10.0

        # Row preference penalty
        if r_lbl in pref_rank:
            row_pen = pref_rank[r_lbl] * 2.5
        else:
            ideal_ord = ord(pref_rows[len(pref_rows) // 2]) if pref_rows else ord("G")
            row_pen = 40.0 + abs(ord(r_lbl[0]) - ideal_ord) * 4.0

        fallback_tag = "anywhere" if ignore_comfort else ("row" if not is_pref else "")
        found: list[tuple[float, list[dict[str, Any]], str]] = []
        if require_adjacent:
            for i in range(len(eligible) - need + 1):
                blk = eligible[i : i + need]
                if not _is_contiguous_without_aisle(blk, display_cols, col_pos, aisle_after_cols):
                    continue
                avg_pos = sum(col_pos.get(b["column"], 0) for b in blk) / need
                center_dist = abs(avg_pos - row_center_pos)
                score = row_pen + center_dist
                found.append((score, blk, fallback_tag))
        else:
            # Pick `need` seats closest to row center
            eligible_by_center = sorted(
                eligible,
                key=lambda x: abs(col_pos.get(x["column"], 0) - row_center_pos),
            )
            blk = sorted(eligible_by_center[:need], key=lambda x: col_pos.get(x["column"], x["column"]))
            avg_pos = sum(col_pos.get(b["column"], 0) for b in blk) / need
            score = row_pen + abs(avg_pos - row_center_pos)
            found.append((score, blk, fallback_tag))

        return found

    # Pass 1: Preferred rows + comfort zone
    candidates: list[tuple[float, list[dict[str, Any]], str]] = []
    for row_obj in seat_map.get("rows") or []:
        candidates.extend(row_candidates(row_obj, allow_non_pref=False, ignore_comfort=False))

    # Pass 2: Fallback comfort rows if allowed and Pass 1 had none
    if not candidates and row_fallback and pref_rows:
        for row_obj in seat_map.get("rows") or []:
            candidates.extend(row_candidates(row_obj, allow_non_pref=True, ignore_comfort=False))

    # Pass 3: Anywhere-together fallback (relaxes preferred rows & comfort wing/front restrictions, still keeps need together)
    if not candidates and anywhere_fallback:
        for row_obj in seat_map.get("rows") or []:
            candidates.extend(row_candidates(row_obj, allow_non_pref=True, ignore_comfort=True))

    # If non-adjacent allowed and single-row failed, allow multi-row spread
    if not candidates and not require_adjacent:
        pool: list[tuple[float, dict[str, Any]]] = []
        center_pos = (len(display_cols) - 1) / 2.0 if display_cols else 10.0
        for row_obj in seat_map.get("rows") or []:
            r_lbl = row_obj["rowLabel"]
            if comfort_only and not anywhere_fallback and r_lbl in ("A", "B"):
                continue
            row_seats = row_obj.get("seats") or []
            for s in row_seats:
                if not s["selectable"]:
                    continue
                if s.get("wheelchair") and not include_wheelchair:
                    continue
                if not _seat_price_cat_allowed(s["category"], s["priceBdt"], cfg):
                    continue
                if not anywhere_fallback and not _is_comfort_seat(s, row_seats, display_cols, cfg):
                    continue
                r_pen = pref_rank[r_lbl] * 2.5 if r_lbl in pref_rank else 40.0 + abs(ord(r_lbl[0]) - ord("G")) * 4.0
                pool.append((r_pen + abs(col_pos.get(s["column"], 0) - center_pos), s))
        if len(pool) >= need:
            pool.sort(key=lambda x: x[0])
            blk = [x[1] for x in pool[:need]]
            candidates.append((pool[0][0] + 100.0, blk, "anywhere"))

    if not candidates:
        return {
            "matched": False,
            "seats": [],
            "seatIds": [],
            "totalPaisa": 0,
            "totalBdt": 0,
            "reason": f"No {need} matching seats found in this show under your row/tier/price/comfort rules",
            "pinnedUsed": False,
            "usedFallbackRow": False,
        }

    _, best_blk, fallback_tag = min(candidates, key=lambda x: x[0])
    total_paisa = sum(s["pricePaisa"] for s in best_blk)
    labels = [s["label"] for s in best_blk]
    cats = sorted(set(s["categoryLabel"] for s in best_blk))
    used_fallback = bool(fallback_tag)
    fb_note = (
        " [anywhere-together backup]" if fallback_tag == "anywhere"
        else " [fallback comfort row]" if fallback_tag == "row"
        else ""
    )
    return {
        "matched": True,
        "seats": best_blk,
        "seatIds": [s["seatId"] for s in best_blk],
        "totalPaisa": total_paisa,
        "totalBdt": total_paisa // 100,
        "reason": (
            f"Picked {', '.join(labels)} ({', '.join(cats)}) · ৳{total_paisa // 100}"
            + fb_note
            + (f" [capped at {max_held}/order]" if need_requested > max_held else "")
        ),
        "pinnedUsed": False,
        "usedFallbackRow": used_fallback,
    }


def _is_contiguous_without_aisle(
    block: list[dict[str, Any]],
    display_cols: list[int],
    col_pos: dict[int, int],
    aisle_after_cols: set[int],
) -> bool:
    """Verify consecutive seats in display order sit directly beside each other with no aisle/seat gap."""
    for idx in range(len(block) - 1):
        curr = block[idx]
        nxt = block[idx + 1]
        c1 = curr["column"]
        c2 = nxt["column"]
        w1 = max(1, int(curr.get("width") or 1))
        if c1 not in col_pos or c2 not in col_pos:
            return False
        p1 = col_pos[c1]
        p2 = col_pos[c2]
        if p2 - p1 != w1:
            return False
        for step in range(w1):
            if p1 + step < len(display_cols) and display_cols[p1 + step] in aisle_after_cols:
                return False
    return True


def find_best_show_and_seats(
    client: StarCineplexClient,
    cfg: dict[str, Any],
    force_refresh: bool = False,
) -> dict[str, Any]:
    """Scan live shows according to branch priority, format priority, and seat rules.

    Returns:
      {
        "movieFound": dict | None,
        "onSale": bool,
        "candidateShowsCount": int,
        "evaluated": [...],
        "winner": {"seatMap": ..., "pick": ...} | None,
      }
    """
    movies = client.get_movies(force=force_refresh)
    slug = (cfg.get("movieSlug") or "avengers-doomsday").strip()
    movie = next((m for m in movies if m.get("slug") == slug), None)
    if not movie:
        movie = client.get_movie(slug)

    if not movie:
        return {
            "movieFound": None,
            "onSale": False,
            "candidateShowsCount": 0,
            "evaluated": [],
            "winner": None,
        }

    venues = client.get_venues(force=force_refresh)
    halls_by_id = client.get_all_halls(venues, force=force_refresh)
    shows = client.get_shows(force=force_refresh)

    movie_shows = [s for s in shows if s.get("movieId") == movie["id"]]
    on_sale = len(movie_shows) > 0

    if not on_sale:
        return {
            "movieFound": movie,
            "onSale": False,
            "candidateShowsCount": 0,
            "evaluated": [],
            "winner": None,
        }

    # Build ordered branch priority map from shortCode or venue name
    venue_by_id = {v["id"]: v for v in venues}
    branch_order = cfg.get("branches") or []
    branch_rank: dict[str, int] = {}
    for idx, entry in enumerate(branch_order):
        key = str(entry).strip().lower()
        for v in venues:
            sc = (v.get("shortCode") or "").lower()
            nm = ((v.get("name") or {}).get("en") or "").lower()
            vslug = (v.get("slug") or "").lower()
            if key in (sc, nm, vslug, v["id"].lower()) or key.split(",")[0].strip() in nm:
                branch_rank[v["id"]] = idx

    fmt_pref = (cfg.get("formatPref") or "3D_FIRST").upper()
    date_order = {d: idx for idx, d in enumerate(cfg.get("dates") or [])}

    def show_sort_key(sh: dict[str, Any]) -> tuple[Any, ...]:
        vid = sh.get("venueId", "")
        b_rk = branch_rank.get(vid, 999)
        d_str = sh.get("date") or "9999-99-99"
        d_rk = date_order.get(d_str, 50)
        fmt = (sh.get("format") or "2D").upper()
        hall_tier = ((halls_by_id.get(sh.get("hallId") or "") or {}).get("tier") or "").lower()
        if fmt_pref == "3D_FIRST":
            f_rk = 0 if fmt == "3D" else 1
        elif fmt_pref == "2D_FIRST":
            f_rk = 0 if fmt == "2D" else 1
        elif fmt_pref == "ATMOS_FIRST":
            f_rk = 0 if hall_tier == "atmos" else 1
        else:
            f_rk = 0
        return (b_rk, d_rk, d_str, f_rk, sh.get("time") or "99:99")

    # Filter to selected branches if any are checked
    selected_shows = [
        s for s in movie_shows
        if not branch_rank or s.get("venueId") in branch_rank
    ]
    selected_shows.sort(key=show_sort_key)

    evaluated: list[dict[str, Any]] = []
    winner: dict[str, Any] | None = None

    for sh in selected_shows:
        venue = venue_by_id.get(sh.get("venueId") or "", {})
        hall = halls_by_id.get(sh.get("hallId") or "")
        ok, skip_reason = show_passes_filters(sh, venue, hall, cfg)
        entry_summary = {
            "showId": sh["id"],
            "venueCode": venue.get("shortCode"),
            "venueName": (venue.get("name") or {}).get("en"),
            "hallName": ((hall or {}).get("name") or {}).get("en", "Hall"),
            "hallTier": (hall or {}).get("tier") or "Standard",
            "date": sh.get("date"),
            "time": sh.get("time"),
            "time12": format_time_12h(sh.get("time")),
            "format": sh.get("format"),
            "availableSeats": sh.get("availableSeats"),
            "pricing": [
                {"category": normalize_category(p["category"]), "priceBdt": int(p["price"]) // 100}
                for p in (sh.get("pricing") or [])
            ],
            "passedMeta": ok,
            "reason": skip_reason,
            "seatPick": None,
        }
        if not ok:
            evaluated.append(entry_summary)
            continue

        # Only fetch full seat availability until we find a winner (or up to 12 shows in preview)
        if winner is None:
            avail = client.get_availability(sh["id"])
            policy = client.get_hold_policy(sh["id"])
            queue_st = client.get_queue_active(sh["id"])
            smap = build_seat_map_view(
                sh, avail, hall=hall, venue=venue, movie=movie, hold_policy=policy, queue_state=queue_st
            )
            pick = pick_seats_on_map(smap, cfg)
            entry_summary["reason"] = pick["reason"]
            entry_summary["seatPick"] = {
                "matched": pick["matched"],
                "seatIds": pick["seatIds"],
                "totalBdt": pick["totalBdt"],
            }
            if pick["matched"]:
                winner = {"seatMap": smap, "pick": pick}
        else:
            entry_summary["reason"] = "Passed filters (higher-priority branch/show already matched)"
        evaluated.append(entry_summary)

    return {
        "movieFound": movie,
        "onSale": True,
        "candidateShowsCount": len(selected_shows),
        "evaluated": evaluated,
        "winner": winner,
    }
