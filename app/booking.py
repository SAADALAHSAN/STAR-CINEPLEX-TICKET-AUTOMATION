#!/usr/bin/env python3
"""Playwright CDP + Native Brave Desktop App booking engine for Star Cineplex.

Architecture:
- Launches ONE native Brave Desktop App instance (--app=http://127.0.0.1:8765)
  on dedicated app/chrome-profile with --remote-debugging-port=9333.
- Because Brave runs natively (zero Playwright startup binary flags),
  navigator.webdriver stays False and Cloudflare Turnstile + saved credentials work naturally.
- Reads cookies cleanly over lightweight CDP WebSocket (~5ms, non-blocking).
- In Auto-Book mode: grabs seats fast (with live Backup 1 -> Backup 2 -> Anywhere Together fallback),
  advances past /checkout -> Terms -> Cards & more (SSLCommerz) -> Mobile Banking -> bKash,
  and leaves the user directly on the live bKash payment screen for manual PIN/OTP.
"""
from __future__ import annotations

import argparse
import base64
import ctypes
import ctypes.wintypes as wintypes
import json
import os
import re
import socket
import struct
import subprocess
import sys
import threading
import time
import urllib.request
from pathlib import Path
from typing import Any, Callable

from seat_picker import find_best_show_and_seats, pick_seats_on_map
from starcineplex_api import STOREFRONT_BASE, StarCineplexClient

HERE = Path(__file__).parent
PROFILE_DIR = HERE / "chrome-profile"
CONFIG_FILE = HERE / "config.json"

CDP_PORT = 9333
CDP_URL = f"http://127.0.0.1:{CDP_PORT}"
STUDIO_URL = "http://127.0.0.1:8765"

_login_lock = threading.Lock()
_booking_lock = threading.Lock()
_stop_login_poll = threading.Event()
_last_auth_cache: dict[str, Any] = {"signedIn": None, "detail": "Checking Star Cineplex session..."}


def _load_playwright():
    try:
        from playwright.sync_api import sync_playwright

        return sync_playwright
    except ImportError as exc:
        raise RuntimeError(
            "Playwright is required for browser booking. Run: pip install playwright"
        ) from exc


def _find_system_browser() -> str | None:
    """Prefer Brave first, then Chrome, then Edge."""
    candidates = [
        Path(r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe"),
        Path.home() / "AppData/Local/BraveSoftware/Brave-Browser/Application/brave.exe",
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"),
        Path.home() / "AppData/Local/Google/Chrome/Application/chrome.exe",
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
        Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
    ]
    for p in candidates:
        if p.exists():
            return str(p)
    return None


def _get_windows_desktop_name() -> str | None:
    """Return the current Windows thread desktop name (e.g. 'Default' or 'exebox-...'), or None."""
    if sys.platform != "win32":
        return None
    try:
        k32 = ctypes.windll.kernel32
        u32 = ctypes.windll.user32
        h_desk = u32.GetThreadDesktop(k32.GetCurrentThreadId())
        if not h_desk:
            return None
        buf = ctypes.create_unicode_buffer(256)
        needed = wintypes.DWORD()
        if u32.GetUserObjectInformationW(h_desk, 2, buf, ctypes.sizeof(buf), ctypes.byref(needed)):
            return buf.value
    except Exception:
        return None
    return None


def _desktop_visibility_error() -> str | None:
    """Detect if running inside an isolated non-interactive desktop where windows remain hidden."""
    desk = _get_windows_desktop_name()
    if desk and desk.lower() != "default":
        launcher = HERE.parent / "Star Cineplex Studio.lnk"
        return (
            f"Browser windows cannot appear on your screen because this process is running inside a background "
            f"desktop ({desk}). Launch '{launcher.name}' or 'Start Star Cineplex Studio.bat' in "
            f"{HERE.parent} directly from Windows Explorer so Brave opens on your desktop."
        )
    return None


def is_port_open(host: str = "127.0.0.1", port: int = CDP_PORT, timeout: float = 0.4) -> bool:
    try:
        with socket.create_connection((host, port), timeout=timeout):
            return True
    except OSError:
        return False


def is_cdp_up(port: int = CDP_PORT) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/version", timeout=0.6) as resp:
            return resp.status == 200
    except Exception:
        return False


def _cdp_list_targets(port: int = CDP_PORT) -> list[dict[str, Any]]:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=1.0) as resp:
            return json.loads(resp.read().decode("utf-8", "ignore"))
    except Exception:
        return []


def _cdp_activate_target(target_id: str, port: int = CDP_PORT) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/activate/{target_id}", timeout=1.0) as resp:
            return resp.status == 200
    except Exception:
        return False


def _cdp_ws_call(ws_url: str, method: str, params: dict[str, Any] | None = None, timeout: float = 2.0) -> dict[str, Any]:
    """Minimal pure-stdlib RFC6455 CDP WebSocket RPC call (non-blocking cookie & target queries)."""
    if not ws_url.startswith("ws://"):
        return {}
    rest = ws_url[5:]
    hostport, path = rest.split("/", 1)
    host, port_s = hostport.split(":", 1)
    sock = socket.create_connection((host, int(port_s)), timeout=timeout)
    try:
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET /{path} HTTP/1.1\r\n"
            f"Host: {hostport}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        sock.sendall(req.encode("ascii"))
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = sock.recv(4096)
            if not chunk:
                return {}
            buf += chunk

        payload = json.dumps({"id": 1, "method": method, "params": params or {}}).encode("utf-8")
        mask = os.urandom(4)
        hdr = bytearray([0x81])
        n = len(payload)
        if n < 126:
            hdr.append(0x80 | n)
        elif n < 65536:
            hdr.append(0x80 | 126)
            hdr.extend(struct.pack("!H", n))
        else:
            hdr.append(0x80 | 127)
            hdr.extend(struct.pack("!Q", n))
        hdr.extend(mask)
        sock.sendall(bytes(hdr) + bytes(b ^ mask[i % 4] for i, b in enumerate(payload)))

        def rx(k: int) -> bytes:
            out = bytearray()
            while len(out) < k:
                chunk = sock.recv(k - len(out))
                if not chunk:
                    raise EOFError("WebSocket closed")
                out.extend(chunk)
            return bytes(out)

        while True:
            b1, b2 = rx(2)
            ln = b2 & 0x7F
            if ln == 126:
                ln = struct.unpack("!H", rx(2))[0]
            elif ln == 127:
                ln = struct.unpack("!Q", rx(8))[0]
            if b2 & 0x80:
                m = rx(4)
                data = bytes(b ^ m[i % 4] for i, b in enumerate(rx(ln)))
            else:
                data = rx(ln)
            opcode = b1 & 0x0F
            if opcode == 0x8:
                break
            if opcode == 0x1:
                msg = json.loads(data.decode("utf-8", "ignore"))
                if msg.get("id") == 1:
                    return msg.get("result") or {}
    finally:
        sock.close()
    return {}


def _cdp_get_storefront_cookies() -> list[dict[str, Any]] | None:
    """Query Star Cineplex cookies directly from the live Brave CDP session in ~5ms."""
    targets = _cdp_list_targets()
    if not targets:
        return None
    page_ws = next(
        (t["webSocketDebuggerUrl"] for t in targets if t.get("type") == "page" and t.get("webSocketDebuggerUrl")),
        None,
    )
    if not page_ws:
        page_ws = next((t.get("webSocketDebuggerUrl") for t in targets if t.get("webSocketDebuggerUrl")), None)
    if not page_ws:
        return None
    try:
        res = _cdp_ws_call(page_ws, "Network.getCookies", {"urls": [STOREFRONT_BASE]})
        return res.get("cookies", [])
    except Exception:
        return None


def _cleanup_stale_profile_locks() -> None:
    """Remove stale Edge manifests or dead Singleton locks when no chrome-profile process is alive."""
    edge_junk = PROFILE_DIR / "EdgeOptimizationGuideModelsManifest"
    if edge_junk.exists():
        try:
            import shutil

            shutil.rmtree(edge_junk, ignore_errors=True)
        except Exception:
            pass

    if is_cdp_up():
        return
    # Only delete Singleton* if no running browser points at app/chrome-profile
    has_proc = False
    if sys.platform == "win32":
        try:
            out = subprocess.check_output(
                [
                    "powershell",
                    "-NoProfile",
                    "-Command",
                    "Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -like '*chrome-profile*' } | Measure-Object | Select-Object -ExpandProperty Count",
                ],
                text=True,
                timeout=4,
                creationflags=0x08000000,
            ).strip()
            has_proc = int(out or "0") > 0
        except Exception:
            has_proc = False
    if not has_proc:
        for name in ("SingletonLock", "SingletonCookie", "SingletonSocket"):
            p = PROFILE_DIR / name
            if p.exists():
                try:
                    p.unlink()
                except Exception:
                    pass


def ensure_app_browser(
    open_ui: bool = True,
    start_url: str | None = None,
    headless: bool = False,
) -> tuple[bool, str | None]:
    """Ensure our single unified Brave App instance is running with CDP enabled."""
    if not headless:
        desk_err = _desktop_visibility_error()
        if desk_err:
            return False, desk_err

    exe = _find_system_browser()
    if not exe:
        return False, "Brave or Chrome was not found on this PC."

    PROFILE_DIR.mkdir(parents=True, exist_ok=True)
    target_url = start_url or STUDIO_URL

    if is_cdp_up():
        if open_ui:
            targets = _cdp_list_targets()
            existing = next(
                (t for t in targets if t.get("type") == "page" and (t.get("url") or "").startswith(STUDIO_URL)),
                None,
            )
            if existing and existing.get("id"):
                _cdp_activate_target(existing["id"])
            else:
                subprocess.Popen(
                    [exe, f"--user-data-dir={PROFILE_DIR}", f"--app={target_url}"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
        return True, None

    _cleanup_stale_profile_locks()

    cmd = [
        exe,
        f"--user-data-dir={PROFILE_DIR}",
        f"--remote-debugging-port={CDP_PORT}",
        "--no-first-run",
        "--no-default-browser-check",
        "--window-size=1380,920",
    ]
    if headless:
        cmd.append("--headless=new")
    cmd.append(f"--app={target_url}" if open_ui else "about:blank")

    subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    deadline = time.monotonic() + 12.0
    while time.monotonic() < deadline:
        if is_cdp_up():
            return True, None
        time.sleep(0.2)
    return False, "Could not start Brave App CDP interface on port 9333."


def _evaluate_auth_from_cookies(cookies: list[dict[str, Any]]) -> dict[str, Any]:
    has_hint = any(c.get("name") == "kc_hint" and c.get("value") for c in cookies)
    session_cookies = [
        c
        for c in cookies
        if c.get("name") == "kc_hint"
        or "session" in (c.get("name") or "").lower()
        or "kc_" in (c.get("name") or "").lower()
        or "auth" in (c.get("name") or "").lower()
    ]
    if has_hint or len(session_cookies) > 0:
        return {"signedIn": True, "detail": "Signed in & saved in App"}
    return {"signedIn": False, "detail": "Sign In Required"}


def check_profile_auth_quick() -> dict[str, Any]:
    """Check Star Cineplex login session non-blockingly via live Brave CDP cookies."""
    global _last_auth_cache
    if not PROFILE_DIR.exists():
        res = {"signedIn": False, "detail": "Sign In Required"}
        _last_auth_cache = res
        return res

    # Fast 5ms path when Brave App is already open (works even while user is logging in or booking!)
    if is_cdp_up():
        cookies = _cdp_get_storefront_cookies()
        if cookies is not None:
            res = _evaluate_auth_from_cookies(cookies)
            _last_auth_cache = res
            return res

    # If CDP isn't open yet and no booking lock is active, run a quick headless cookie probe
    if not _booking_lock.acquire(blocking=False):
        return _last_auth_cache
    proc = None
    try:
        exe = _find_system_browser()
        if not exe:
            return _last_auth_cache
        _cleanup_stale_profile_locks()
        test_port = CDP_PORT + 1
        cmd = [
            exe,
            f"--user-data-dir={PROFILE_DIR}",
            f"--remote-debugging-port={test_port}",
            "--headless=new",
            "--no-first-run",
            "--no-default-browser-check",
            "about:blank",
        ]
        proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        for _ in range(25):
            if is_cdp_up(test_port):
                break
            time.sleep(0.15)
        targets = _cdp_list_targets(test_port)
        ws = next((t.get("webSocketDebuggerUrl") for t in targets if t.get("webSocketDebuggerUrl")), None)
        if ws:
            res_cdp = _cdp_ws_call(ws, "Network.getCookies", {"urls": [STOREFRONT_BASE]})
            res = _evaluate_auth_from_cookies(res_cdp.get("cookies", []))
            _last_auth_cache = res
            return res
        return _last_auth_cache
    except Exception:
        return _last_auth_cache
    finally:
        if proc is not None:
            try:
                proc.terminate()
                proc.wait(timeout=3)
            except Exception:
                pass
        _booking_lock.release()


def _focus_studio_tab() -> None:
    targets = _cdp_list_targets()
    st = next(
        (t for t in targets if t.get("type") == "page" and (t.get("url") or "").startswith(STUDIO_URL)),
        None,
    )
    if st and st.get("id"):
        _cdp_activate_target(st["id"])


def open_login_browser(
    target_url: str = f"{STOREFRONT_BASE}/login",
    log_cb: Callable[[str], None] = print,
    status_cb: Callable[[str, str], None] | None = None,
) -> None:
    """Open Star Cineplex login inside the SAME Brave App profile and keep it open until login completes or user closes it."""
    if not _login_lock.acquire(blocking=False):
        # Simply focus an already open login tab if one exists
        targets = _cdp_list_targets()
        existing = next(
            (t for t in targets if t.get("type") == "page" and "/login" in (t.get("url") or "")),
            None,
        )
        if existing and existing.get("id"):
            _cdp_activate_target(existing["id"])
            log_cb("Brought open Star Cineplex login tab to front.")
            return
        _stop_login_poll.set()
        if not _login_lock.acquire(timeout=3.0):
            log_cb("Login window is already opening...")
            return

    _stop_login_poll.clear()
    try:
        ok, err = ensure_app_browser(open_ui=False, headless=False)
        if not ok:
            log_cb(err or "Could not open Brave App.")
            if status_cb:
                status_cb("ACTION_NEEDED", err or "Could not open Brave App.")
            return

        sync_playwright = _load_playwright()
        log_cb(f"Opening Star Cineplex sign-in in Brave App -> {target_url}")
        with sync_playwright() as pw:
            browser = pw.chromium.connect_over_cdp(CDP_URL)
            ctx = browser.contexts[0]

            login_page = next(
                (pg for pg in ctx.pages if not pg.is_closed() and "/login" in (pg.url or "")),
                None,
            )
            if login_page is None:
                login_page = ctx.new_page()
                login_page.goto(target_url, wait_until="domcontentloaded", timeout=30000)

            try:
                login_page.bring_to_front()
            except Exception:
                pass

            log_cb("Sign in inside Brave (complete Turnstile check, then tap Sign In). Window stays open until complete.")

            deadline = time.monotonic() + 600.0
            while time.monotonic() < deadline and not _stop_login_poll.is_set():
                if login_page.is_closed():
                    log_cb("Star Cineplex login tab closed.")
                    break

                try:
                    cur_url = login_page.url or ""
                    cookies = ctx.cookies(STOREFRONT_BASE)
                    has_hint = any(c.get("name") == "kc_hint" and c.get("value") for c in cookies)
                    on_auth_route = any(seg in cur_url for seg in ("/login", "/sign-up", "/forgot-password", "/reset-password"))
                    if has_hint and not on_auth_route:
                        log_cb("Star Cineplex sign-in complete! Account permanently saved in Brave App.")
                        global _last_auth_cache
                        _last_auth_cache = {"signedIn": True, "detail": "Signed in & saved in App"}
                        if status_cb:
                            status_cb("SIGNED_IN", "Star Cineplex account signed in & saved in App!")
                        time.sleep(1.2)
                        try:
                            if not login_page.is_closed():
                                login_page.close()
                        except Exception:
                            pass
                        _focus_studio_tab()
                        break
                    login_page.wait_for_timeout(500)
                except Exception:
                    break
    finally:
        _stop_login_poll.clear()
        _login_lock.release()


def _wait_for_seat_grid_or_gate(
    page: Any,
    log_cb: Callable[[str], None],
    status_cb: Callable[[str, str], None] | None,
    timeout_sec: int = 180,
) -> str:
    """Wait for seat-grid to load; handle waiting room queue and Turnstile alerts cleanly."""
    deadline = time.monotonic() + timeout_sec
    last_wr_msg = ""
    while time.monotonic() < deadline:
        if page.is_closed():
            return "closed"
        if page.locator('[data-testid="seat-grid"]').count() > 0:
            return "grid"
        if page.locator('[data-testid="tenant-seats-booking-closed"]').count() > 0:
            return "closed"

        if page.locator('[data-testid="waiting-room"]').count() > 0:
            pos = ""
            if page.locator('[data-testid="waiting-room-position"]').count() > 0:
                pos = page.locator('[data-testid="waiting-room-position"]').inner_text().strip()
            msg = f"In Star Cineplex Waiting Room queue (position: {pos or '...'}). Waiting fairly..."
            if msg != last_wr_msg:
                last_wr_msg = msg
                log_cb(msg)
                if status_cb:
                    status_cb("WAITING_ROOM", msg)
        elif page.locator('[data-testid="waiting-room-holding"]').count() > 0:
            cd = ""
            if page.locator('[data-testid="waiting-room-countdown"]').count() > 0:
                cd = page.locator('[data-testid="waiting-room-countdown"]').inner_text().strip()
            msg = f"Waiting room holding before drop ({cd or 'soon'}). Keep Brave open..."
            if msg != last_wr_msg:
                last_wr_msg = msg
                log_cb(msg)
                if status_cb:
                    status_cb("WAITING_ROOM", msg)
        elif page.locator('[data-testid="waiting-room-turnstile"]').count() > 0 or page.locator('iframe[src*="turnstile"]').count() > 0:
            msg = "ACTION NEEDED: Complete the Cloudflare security check in Brave!"
            if msg != last_wr_msg:
                last_wr_msg = msg
                log_cb(msg)
                if status_cb:
                    status_cb("ACTION_NEEDED", msg)

        page.wait_for_timeout(400)
    return "timeout"


def _click_seats_fast(page: Any, target_ids: list[str], log_cb: Callable[[str], None]) -> tuple[list[str], bool]:
    """Select target_ids quickly on live [data-testid="seat-grid"]. Returns (selected_ids, any_disabled)."""
    grid = page.locator('[data-testid="seat-grid"]').first
    tap_selects = grid.get_attribute("data-tap-selects")
    first_btn = page.locator(f'button[data-seat-id="{target_ids[0]}"]')
    if tap_selects == "false" and first_btn.count() > 0:
        try:
            first_btn.scroll_into_view_if_needed()
            first_btn.click()
            page.wait_for_timeout(180)
        except Exception:
            pass

    selected: list[str] = []
    saw_disabled = False
    for sid in target_ids:
        btn = page.locator(f'button[data-seat-id="{sid}"]')
        if btn.count() == 0:
            log_cb(f"Seat {sid} not found in rendered grid!")
            continue
        btn.scroll_into_view_if_needed()
        if btn.get_attribute("aria-disabled") == "true":
            log_cb(f"Seat {sid} was just taken (sold/locked).")
            saw_disabled = True
            continue
        for _ in range(3):
            if btn.get_attribute("aria-selected") == "true":
                break
            btn.click()
            page.wait_for_timeout(120)
        if btn.get_attribute("aria-selected") == "true":
            selected.append(sid)
    return selected, saw_disabled


def _deselect_seats(page: Any, seat_ids: list[str]) -> None:
    for sid in seat_ids:
        try:
            btn = page.locator(f'button[data-seat-id="{sid}"]')
            if btn.count() > 0 and btn.get_attribute("aria-selected") == "true":
                btn.click()
                page.wait_for_timeout(80)
        except Exception:
            pass


def _sslcommerz_pick_bkash(page: Any, log_cb: Callable[[str], None]) -> bool:
    """On SSLCommerz hosted checkout, open Mobile Banking tab and click bKash to land directly on bKash."""
    bkash_selectors = [
        'a:has(img[alt*="bkash" i])',
        'a:has(img[src*="bkash" i])',
        'button:has(img[alt*="bkash" i])',
        '[data-channel*="bkash" i]',
        '[onclick*="bkash" i]',
        'a[title*="bkash" i]',
        'li:has-text("bKash") a',
        'a:has-text("bKash")',
        'button:has-text("bKash")',
    ]

    def try_click_bkash() -> bool:
        for sel in bkash_selectors:
            loc = page.locator(sel).first
            try:
                if loc.count() > 0 and loc.is_visible():
                    loc.scroll_into_view_if_needed()
                    loc.click(timeout=3000)
                    log_cb("Clicked bKash option on SSLCommerz!")
                    return True
            except Exception:
                pass
        return False

    # 1. Try clicking bKash directly if already visible
    clicked = try_click_bkash()
    if not clicked:
        # 2. Switch to Mobile Banking tab first
        tab_selectors = [
            'a:has-text("Mobile Banking")',
            'li:has-text("Mobile Banking")',
            'button:has-text("Mobile Banking")',
            '[href*="mobile" i]',
            '[data-target*="mobile" i]',
        ]
        for tsel in tab_selectors:
            tloc = page.locator(tsel).first
            try:
                if tloc.count() > 0 and tloc.is_visible():
                    tloc.click(timeout=3000)
                    log_cb("Opened Mobile Banking tab on SSLCommerz.")
                    page.wait_for_timeout(600)
                    break
            except Exception:
                pass
        clicked = try_click_bkash()

    if clicked:
        page.wait_for_timeout(1200)
        cur = (page.url or "").lower()
        if "bka.sh" not in cur and "bkash" not in cur:
            # Some SSLCommerz layouts highlight bKash and enable a Pay / Proceed submit button
            pay_sel = page.locator('button, input[type="submit"], a').filter(
                has_text=re.compile(r"^\s*(Pay|Pay\s*Now|Proceed|Continue|Confirm)\b", re.I)
            ).first
            try:
                if pay_sel.count() > 0 and pay_sel.is_visible() and pay_sel.is_enabled():
                    pay_sel.click(timeout=3000)
                    log_cb("Confirmed bKash payment gateway launch on SSLCommerz.")
            except Exception:
                pass
    return clicked


def _advance_checkout_and_gateway(
    page: Any,
    checkout_pref: str,
    log_cb: Callable[[str], None],
    status_cb: Callable[[str, str], None] | None,
) -> dict[str, Any]:
    """On Star Cineplex /checkout: select payment method, accept terms, click Pay, and advance to bKash."""
    pref = (checkout_pref or "BKASH").upper()
    if pref == "SEAT_ONLY":
        return {"ok": True, "state": "CHECKOUT_READY", "message": "Stopped on Star Cineplex /checkout (Seat Only preference)."}

    # Wait up to 20s for /checkout payment controls to render
    controls_ready = False
    for _ in range(40):
        if page.is_closed():
            return {"ok": False, "state": "CLOSED", "message": "Checkout tab was closed."}
        if page.locator('button, label, [role="radio"]').filter(has_text=re.compile(r"Bangla\s*QR|Cards|SSLCommerz|Pay|পেমেন্ট|বাংলা", re.I)).count() > 0:
            controls_ready = True
            break
        page.wait_for_timeout(500)

    if controls_ready:
        page.wait_for_timeout(400)
        # 1. Select PSP option
        if pref == "BANGLA_QR":
            loc = page.locator('label, button, [role="radio"]').filter(has_text=re.compile(r"Bangla\s*QR|বাংলা\s*কিউআর", re.I)).first
            try:
                if loc.count() > 0:
                    loc.click(timeout=3000)
                    log_cb("Selected Bangla QR on /checkout.")
            except Exception:
                pass
        else:
            # BKASH or SSLCOMMERZ both route through "Cards & more" (sslcommerz)
            loc = page.locator('label, button, [role="radio"]').filter(has_text=re.compile(r"Cards\s*&\s*more|কার্ড\s*ও\s*অন্যান্য|SSLCommerz", re.I)).first
            try:
                if loc.count() > 0:
                    loc.click(timeout=3000)
                    log_cb("Selected 'Cards & more' (SSLCommerz / bKash gateway) on /checkout.")
            except Exception:
                pass

        # 2. Check any required Terms & Conditions checkbox
        try:
            cbs = page.locator('input[type="checkbox"]')
            for idx in range(cbs.count()):
                cb = cbs.nth(idx)
                if cb.is_visible() and not cb.is_checked():
                    cb.check(timeout=2000)
                    log_cb("Checked Terms & Conditions checkbox.")
        except Exception:
            pass

        # 3. Click Pay / Proceed to Payment on /checkout
        try:
            pay_btn = page.locator("button:not([disabled])").filter(
                has_text=re.compile(r"Pay|Proceed|Continue|Complete|Confirm|পেমেন্ট|পরিশোধ|এগিয়ে", re.I)
            ).filter(has_not_text=re.compile(r"Cancel|Back|Release|Sign\s*out|Logout|Change", re.I))
            if pay_btn.count() > 0:
                pay_btn.last.scroll_into_view_if_needed()
                pay_btn.last.click(timeout=4000)
                log_cb("Clicked Pay / Proceed on Star Cineplex /checkout...")
        except Exception as exc:
            log_cb(f"Could not auto-click Pay button cleanly: {exc}")

    if pref == "BANGLA_QR":
        page.wait_for_timeout(1500)
        msg = "BANGLA QR READY in Brave App! Scan QR in your banking app to finish."
        log_cb(msg)
        if status_cb:
            status_cb("PAYMENT_READY", msg)
        return {"ok": True, "state": "PAYMENT_READY", "message": msg}

    # Wait up to 25s for redirect off starcineplex.com onto SSLCommerz / bKash
    gw_deadline = time.monotonic() + 25.0
    while time.monotonic() < gw_deadline and not page.is_closed():
        cur = (page.url or "").lower()
        if "sslcommerz" in cur or "bka.sh" in cur or "bkash" in cur:
            break
        page.wait_for_timeout(400)

    cur_url = (page.url or "").lower()
    if pref == "BKASH" and "sslcommerz" in cur_url:
        log_cb("Reached SSLCommerz gateway! Switching automatically to bKash...")
        page.wait_for_timeout(700)
        _sslcommerz_pick_bkash(page, log_cb)

        bk_deadline = time.monotonic() + 25.0
        while time.monotonic() < bk_deadline and not page.is_closed():
            if any(k in (page.url or "").lower() for k in ("bka.sh", "bkash")):
                break
            page.wait_for_timeout(400)

    final_url = (page.url or "").lower()
    try:
        page.bring_to_front()
    except Exception:
        pass

    if any(k in final_url for k in ("bka.sh", "bkash")):
        msg = "DIRECT bKash PAGE READY! Enter your bKash number, OTP & PIN manually to complete payment."
    elif "sslcommerz" in final_url:
        msg = "SSLCommerz gateway open! Click bKash to pay and enter OTP & PIN manually."
    else:
        msg = "Checkout open in Brave! Click Pay / bKash to complete payment."
    log_cb(msg)
    if status_cb:
        status_cb("PAYMENT_READY", msg)
    return {"ok": True, "state": "PAYMENT_READY", "message": msg}


def execute_booking(
    show_id: str,
    seat_ids: list[str],
    cfg: dict[str, Any],
    mode: str = "practice",
    log_cb: Callable[[str], None] = print,
    status_cb: Callable[[str, str], None] | None = None,
    keep_open: bool = True,
    screenshot_path: Path | None = None,
) -> dict[str, Any]:
    """Open Star Cineplex seat map in our Brave App and execute practice or Auto-Book -> Direct bKash."""
    if not _booking_lock.acquire(timeout=8.0):
        msg = "Another booking task is currently running. Wait a moment and retry."
        log_cb(msg)
        return {"ok": False, "state": "BUSY", "message": msg}

    # Stop background login watcher cleanly (does NOT close Brave or user tabs!)
    _stop_login_poll.set()
    headless = not keep_open

    try:
        ok, err = ensure_app_browser(open_ui=keep_open, headless=headless)
        if not ok:
            log_cb(err or "Could not launch Brave App.")
            if status_cb:
                status_cb("ACTION_NEEDED", err or "Could not launch Brave App.")
            return {"ok": False, "state": "HIDDEN_DESKTOP", "message": err or "Could not launch Brave App."}

        url = f"{STOREFRONT_BASE}/shows/{show_id}/seats"
        sync_playwright = _load_playwright()

        with sync_playwright() as pw:
            browser = pw.chromium.connect_over_cdp(CDP_URL)
            ctx = browser.contexts[0]
            page = ctx.new_page()
            log_cb(f"Opening seat page in Brave App: {url}")
            page.goto(url, wait_until="domcontentloaded", timeout=30000)
            if keep_open:
                try:
                    page.bring_to_front()
                except Exception:
                    pass

            gate = _wait_for_seat_grid_or_gate(page, log_cb, status_cb, timeout_sec=180)
            if gate == "closed":
                msg = "Online booking is closed for this show."
                log_cb(msg)
                if not keep_open and not page.is_closed():
                    page.close()
                return {"ok": False, "state": "CLOSED", "message": msg}
            if gate != "grid":
                msg = "Timed out waiting for seat map to render."
                log_cb(msg)
                if not keep_open and not page.is_closed():
                    page.close()
                return {"ok": False, "state": "TIMEOUT", "message": msg}

            if page.locator('[data-testid="tenant-seats-turnstile"]').count() > 0:
                msg = "ACTION NEEDED: Complete the security check above the seat map in Brave!"
                log_cb(msg)
                if status_cb:
                    status_cb("ACTION_NEEDED", msg)

            active_seats = list(seat_ids)
            selected_ok, saw_disabled = _click_seats_fast(page, active_seats, log_cb)

            # Live Rush-Hour Fallback: if primary seats were snatched milliseconds before click, grab Backup 1/2/Anywhere live
            if mode == "auto" and (len(selected_ok) != len(active_seats)) and saw_disabled:
                log_cb("Primary seats partially taken during click! Fetching live backup seats immediately...")
                _deselect_seats(page, selected_ok)
                try:
                    smap = StarCineplexClient().get_seat_map(show_id, force=True)
                    new_pick = pick_seats_on_map(smap, cfg)
                    if new_pick.get("matched") and new_pick.get("seatIds"):
                        active_seats = list(new_pick["seatIds"])
                        log_cb(f"Switching to live fallback seats: {', '.join(active_seats)} ({new_pick.get('reason')})")
                        selected_ok, _ = _click_seats_fast(page, active_seats, log_cb)
                except Exception as exc:
                    log_cb(f"Live backup lookup error: {exc}")

            if screenshot_path:
                page.screenshot(path=str(screenshot_path), full_page=False)
                log_cb(f"Saved screenshot: {screenshot_path}")

            if len(selected_ok) != len(active_seats):
                msg = f"Only selected {len(selected_ok)}/{len(active_seats)} seats ({', '.join(selected_ok)}). Check open Brave tab."
                log_cb(msg)
                if status_cb:
                    status_cb("PARTIAL", msg)
                if not keep_open and not page.is_closed():
                    page.close()
                return {"ok": False, "state": "PARTIAL", "selected": selected_ok, "message": msg}

            if mode == "practice" or (cfg.get("checkoutPref") == "SEAT_ONLY"):
                msg = f"PREVIEW READY: Selected {', '.join(selected_ok)} in Brave App without checkout."
                log_cb(msg)
                if status_cb:
                    status_cb("PRACTICE_DONE", msg)
                if not keep_open and not page.is_closed():
                    page.close()
                return {"ok": True, "state": "PRACTICE_DONE", "selected": selected_ok, "message": msg}

            # Dismiss PWA install banner if present
            try:
                dismiss_btn = page.locator('[aria-label="Install Star Cineplex"] button').filter(
                    has_text=re.compile(r"Dismiss|^$|×", re.I)
                ).last
                if dismiss_btn.count() > 0 and dismiss_btn.is_visible():
                    dismiss_btn.click(timeout=1500)
                    page.wait_for_timeout(150)
            except Exception:
                pass

            cont_btn = page.get_by_role("button", name=re.compile(r"Continue|Proceed to checkout|এগিয়ে যান", re.I))
            cont_btn.first.click()
            page.wait_for_timeout(1200)

            # Wait briefly for /checkout or /login
            for _ in range(20):
                cur = page.url or ""
                if "/checkout" in cur or "/login" in cur:
                    break
                page.wait_for_timeout(400)

            # If user wasn't pre-logged in, wait patiently on /login WITHOUT ever closing the tab
            if "/login" in (page.url or ""):
                msg = "LOGIN NEEDED: Sign in inside Brave now — booking will continue to bKash automatically once logged in!"
                log_cb(msg)
                if status_cb:
                    status_cb("ACTION_NEEDED", msg)
                try:
                    page.bring_to_front()
                except Exception:
                    pass
                login_deadline = time.monotonic() + 300.0
                while time.monotonic() < login_deadline and not page.is_closed():
                    cur = page.url or ""
                    if "/checkout" in cur:
                        break
                    if "/seats" in cur:
                        log_cb("Returned to seats after sign-in; confirming seats and continuing to checkout...")
                        if _wait_for_seat_grid_or_gate(page, log_cb, status_cb, timeout_sec=30) == "grid":
                            selected_ok, _ = _click_seats_fast(page, active_seats, log_cb)
                            if len(selected_ok) == len(active_seats):
                                page.get_by_role(
                                    "button", name=re.compile(r"Continue|Proceed to checkout|এগিয়ে যান", re.I)
                                ).first.click()
                                for _ in range(25):
                                    if "/checkout" in (page.url or ""):
                                        break
                                    page.wait_for_timeout(400)
                        break
                    page.wait_for_timeout(600)

            if "/checkout" in (page.url or ""):
                res_gw = _advance_checkout_and_gateway(
                    page, cfg.get("checkoutPref", "BKASH"), log_cb, status_cb
                )
                if not keep_open and not page.is_closed():
                    page.close()
                return {
                    "ok": res_gw.get("ok", True),
                    "state": res_gw.get("state", "PAYMENT_READY"),
                    "selected": selected_ok,
                    "message": res_gw.get("message", "Checkout open in Brave App."),
                }

            msg = f"Seats selected ({', '.join(selected_ok)}); check open Brave tab ({page.url})."
            log_cb(msg)
            if status_cb:
                status_cb("ACTION_NEEDED", msg)
            if not keep_open and not page.is_closed():
                page.close()
            return {"ok": True, "state": "HANDOFF", "selected": selected_ok, "message": msg}
    finally:
        _booking_lock.release()


def main() -> None:
    ap = argparse.ArgumentParser(description="Doomsday Bot CLI dry-run & seat booking")
    ap.add_argument("--dry-run", action="store_true", help="Select seats without clicking Continue")
    ap.add_argument("--movie", default="avengers-doomsday", help="Star Cineplex movie slug")
    ap.add_argument("--seats", type=int, default=None, help="Override seat count")
    ap.add_argument("--no-keep-open", action="store_true", help="Close tab / run headless for CLI dry-run")
    args = ap.parse_args()

    cfg: dict[str, Any] = {}
    if CONFIG_FILE.exists():
        try:
            cfg = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
        except Exception:
            cfg = {}

    cfg["movieSlug"] = args.movie
    if args.seats is not None:
        cfg["seats"] = args.seats

    client = StarCineplexClient()
    res = find_best_show_and_seats(client, cfg, force_refresh=True)
    if not res["movieFound"]:
        print(f"Movie slug '{args.movie}' not found on Star Cineplex.")
        return
    if not res["onSale"]:
        print(f"'{res['movieFound']['title']['en']}' is NOT on sale yet (0 shows in inventory).")
        return

    print(f"Found {res['candidateShowsCount']} shows matching selected branches.")
    for ev in res["evaluated"][:8]:
        mark = "MATCH" if (ev.get("seatPick") or {}).get("matched") else "SKIP "
        print(f"  [{mark}] {ev['venueCode']} {ev['date']} {ev['time12']} {ev['format']} {ev['hallName']} -> {ev['reason']}")

    winner = res.get("winner")
    if not winner:
        print("No show satisfied all seat/tier/price/comfort rules.")
        return

    smap = winner["seatMap"]
    pick = winner["pick"]
    print(f"\nWINNER: {smap['venue']['name']} | {smap['hall']['name']} | {smap['show']['date']} {smap['show']['time']} ({smap['show']['format']})")
    print(f"SEATS: {pick['seatIds']} | Total: Tk {pick['totalBdt']}")

    execute_booking(
        smap["show"]["id"],
        pick["seatIds"],
        cfg,
        mode="practice" if args.dry_run else "auto",
        keep_open=not args.no_keep_open,
        screenshot_path=(HERE / "dry-run-seats.png") if args.dry_run else None,
    )


if __name__ == "__main__":
    main()
