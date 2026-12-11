"""Personal luxury cinema booking studio UI for Star Cineplex."""

UI = r"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Star Cineplex | Personal Booking Studio</title>
<link rel="icon" href="https://starcineplex.com/brands/star-cineplex/icon-192.png" />
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<style>
:root {
  color-scheme: light;
  --bg: #F6F7FB;
  --surface: #FFFFFF;
  --surface-2: #F2F4F8;
  --surface-3: #E7EAF2;
  --border: rgba(35,31,32,.10);
  --border-hi: rgba(35,31,32,.20);
  --text: #231F20;
  --muted: #52525B;
  --primary: #7F3E98;
  --gold: #7F3E98;
  --gold-bright: #934BB0;
  --gold-soft: #F5EEF8;
  --gold-line: rgba(127,62,152,.38);
  --gold-grad: linear-gradient(135deg, #934BB0 0%, #7F3E98 55%, #612678 100%);
  --emerald: #059669;
  --emerald-soft: #ECFDF5;
  --coral: #DC2626;
  --cyan: #0284C7;
  --violet: #7C3AED;
  --rose: #DB2777;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  background: radial-gradient(1200px 520px at 50% -180px, rgba(127,62,152,.08), transparent 65%), var(--bg);
  color: var(--text);
  font-family: "Plus Jakarta Sans", "Segoe UI", system-ui, -apple-system, sans-serif;
  font-size: 14px;
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}
h1, h2, h3, .disp { font-family: "Outfit", "Plus Jakarta Sans", sans-serif; letter-spacing: -0.02em; }
.mono { font-family: "JetBrains Mono", Consolas, monospace; }
button, input { font: inherit; color: inherit; }

.shell { max-width: 1300px; margin: 0 auto; padding: 16px 22px 54px; }

/* Navigation Bar */
.nav {
  display: flex; align-items: center; justify-content: space-between;
  gap: 14px; flex-wrap: wrap;
  padding: 10px 18px; margin-bottom: 18px;
  background: rgba(255,255,255,.96);
  border: 1px solid var(--border);
  border-radius: 16px;
  box-shadow: 0 2px 14px rgba(15,23,42,.05);
  backdrop-filter: blur(12px);
}
.brand { display: flex; align-items: center; gap: 12px; }
.brand-logo { height: 38px; width: auto; display: block; object-fit: contain; }
.brand-sub { color: var(--muted); font-size: 11.5px; font-weight: 600; padding-left: 12px; border-left: 1px solid var(--border); }

.tabs {
  display: inline-flex; padding: 4px; gap: 4px;
  background: var(--surface-2); border: 1px solid var(--border); border-radius: 12px;
}
.tab {
  border: 0; background: transparent; color: var(--muted);
  padding: 7px 16px; border-radius: 9px; font-weight: 600; font-size: 13px;
  cursor: pointer; transition: background-color .15s, color .15s;
}
.tab:hover { color: var(--text); }
.tab.on { background: var(--surface); color: var(--primary); font-weight: 700; box-shadow: 0 1px 4px rgba(15,23,42,.10); }

.nav-right { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.acct-pill {
  display: inline-flex; align-items: center; gap: 8px;
  padding: 7px 13px; border-radius: 999px;
  border: 1px solid var(--border); background: var(--surface);
  font-size: 12.5px; font-weight: 600; cursor: pointer;
  transition: border-color .15s, background-color .15s;
}
.acct-pill:hover { border-color: var(--border-hi); background: var(--surface-2); }
.acct-pill .dot { width: 8px; height: 8px; border-radius: 50%; background: var(--muted); }
.acct-pill.ok .dot { background: #10B981; box-shadow: 0 0 8px rgba(16,185,129,.45); }
.acct-pill.ok { border-color: rgba(5,150,105,.36); color: var(--emerald); background: var(--emerald-soft); }
.acct-pill.warn .dot { background: var(--primary); }
.acct-pill.warn { border-color: var(--gold-line); color: var(--primary); background: var(--gold-soft); }

.btn {
  display: inline-flex; align-items: center; justify-content: center; gap: 7px;
  border: 1px solid var(--border-hi); background: var(--surface);
  color: var(--text); padding: 8px 13px; border-radius: 10px;
  font-weight: 600; font-size: 13px; cursor: pointer; text-decoration: none;
  transition: background-color .14s, border-color .14s, transform .1s;
}
.btn:hover:not(:disabled) { border-color: rgba(35,31,32,.36); background: var(--surface-2); }
.btn:active:not(:disabled) { transform: translateY(1px); }
.btn:disabled { opacity: .45; cursor: not-allowed; }
.btn-gold {
  background: var(--gold-grad);
  border-color: #612678; color: #FFFFFF; font-weight: 700;
  box-shadow: 0 6px 20px rgba(127,62,152,.24);
}
.btn-gold:hover:not(:disabled) {
  background: linear-gradient(135deg, #A45BC2 0%, #8C47A8 55%, #71308A 100%);
  border-color: #4E1B63;
}
.btn-danger { background: #FEF2F2; border-color: rgba(220,38,38,.40); color: var(--coral); }
.btn-sm { padding: 6px 11px; font-size: 12px; border-radius: 8px; }
.btn-lg { width: 100%; padding: 13px 16px; border-radius: 12px; font-size: 14.5px; }

.hidden { display: none !important; }
.flex-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }

/* Alert Banner */
.action-banner {
  display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
  padding: 13px 18px; margin-bottom: 18px; border-radius: 14px;
  background: #FEF2F2; border: 1px solid rgba(220,38,38,.36); color: #991B1B;
}

/* SECTION 1: CRISP WHITE HERO BILLBOARD & FILM SHELF */
.showcase {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 22px; overflow: hidden; margin-bottom: 20px;
  box-shadow: 0 8px 30px rgba(15,23,42,.06);
}
.billboard-media {
  position: relative; height: 290px; background: #14101C; overflow: hidden;
}
@media (max-width: 780px) {
  .billboard-media { height: 200px; }
}
.billboard-bg {
  position: absolute; inset: 0; background-size: cover; background-position: center center;
  opacity: 1; transition: background-image .25s ease-in-out;
}
.bb-arrows {
  position: absolute; top: 14px; right: 16px; z-index: 3;
  display: flex; gap: 8px; align-items: center;
}
.bb-arrow {
  width: 36px; height: 36px; border-radius: 999px;
  background: rgba(255,255,255,.92); border: 1px solid var(--border-hi);
  color: var(--text); font-size: 16px; cursor: pointer;
  display: grid; place-items: center; box-shadow: 0 4px 12px rgba(15,23,42,.18);
  transition: background-color .14s, border-color .14s;
}
.bb-arrow:hover { background: var(--surface); border-color: var(--primary); color: var(--primary); }

.billboard-details {
  background: var(--surface); padding: 20px 26px 22px;
  display: grid; grid-template-columns: auto 1fr; gap: 20px; align-items: center;
  border-top: 1px solid var(--border);
}
@media (max-width: 780px) {
  .billboard-details { grid-template-columns: 1fr; padding: 18px 18px 20px; }
}
.poster-card {
  width: 96px; aspect-ratio: 2 / 3; border-radius: 12px; overflow: hidden;
  border: 1px solid var(--border); background: var(--surface-2);
  box-shadow: 0 8px 22px rgba(15,23,42,.12); flex-shrink: 0;
}
@media (max-width: 780px) { .poster-card { width: 82px; } }
.poster-card img { width: 100%; height: 100%; object-fit: cover; display: block; }

.bb-info { max-width: 900px; }
.bb-badges { display: flex; gap: 7px; flex-wrap: wrap; margin-bottom: 8px; align-items: center; }
.pill-badge {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 4px 10px; border-radius: 999px; font-size: 11.5px; font-weight: 700;
  background: var(--surface-2); border: 1px solid var(--border); color: var(--muted);
}
.pill-badge.gold { background: var(--gold-soft); border-color: var(--gold-line); color: var(--primary); }
.pill-badge.emerald { background: var(--emerald-soft); border-color: rgba(5,150,105,.36); color: var(--emerald); }
.pill-badge.cyan { background: #E0F2FE; border-color: rgba(2,132,199,.32); color: var(--cyan); }
.bb-title { margin: 0 0 6px; font-size: clamp(22px, 2.8vw, 32px); font-weight: 800; line-height: 1.1; color: var(--text); }
.bb-synopsis {
  margin: 0 0 12px; color: var(--muted); font-size: 13.5px; max-width: 74ch;
  display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden;
}
.bb-actions { display: flex; gap: 10px; flex-wrap: wrap; align-items: center; }

/* Film Poster Banner Carousel Shelf */
.film-shelf {
  border-top: 1px solid var(--border);
  background: #FAFBFD;
  padding: 14px 20px 16px;
}
.shelf-bar {
  display: flex; justify-content: space-between; align-items: center; gap: 12px;
  flex-wrap: wrap; margin-bottom: 12px;
}
.filter-pills { display: inline-flex; gap: 6px; flex-wrap: wrap; }
.f-pill {
  border: 1px solid var(--border); background: var(--surface); color: var(--muted);
  padding: 5px 12px; border-radius: 999px; font-size: 12px; font-weight: 700; cursor: pointer;
  transition: background-color .12s, color .12s, border-color .12s;
}
.f-pill:hover { border-color: var(--border-hi); color: var(--text); }
.f-pill.on { background: var(--gold-grad); border-color: #612678; color: #FFFFFF; }

.poster-strip {
  display: flex; gap: 12px; overflow-x: auto; padding: 2px 2px 10px;
  scroll-snap-type: x proximity;
  scrollbar-width: thin; scrollbar-color: rgba(35,31,32,.20) transparent;
}
.poster-strip::-webkit-scrollbar { height: 6px; }
.poster-strip::-webkit-scrollbar-thumb { background: rgba(35,31,32,.20); border-radius: 999px; }
.poster-strip::-webkit-scrollbar-track { background: transparent; }
.film-tile {
  position: relative; flex: 0 0 198px; scroll-snap-align: start;
  border-radius: 14px; overflow: hidden; text-align: left; padding: 0;
  background: var(--surface); border: 1.5px solid var(--border);
  cursor: pointer; transition: transform .14s, border-color .14s, box-shadow .14s;
}
.film-tile:hover { transform: translateY(-2px); border-color: var(--border-hi); box-shadow: 0 6px 18px rgba(15,23,42,.08); }
.film-tile.on {
  border-color: var(--primary);
  box-shadow: 0 0 0 1px rgba(127,62,152,.35), 0 8px 22px rgba(127,62,152,.18);
}
.film-thumb { position: relative; width: 100%; height: 108px; overflow: hidden; background: var(--surface-2); }
.film-thumb img { width: 100%; height: 100%; object-fit: cover; display: block; }
.film-status-tag {
  position: absolute; top: 8px; left: 8px; z-index: 2;
  padding: 2px 8px; border-radius: 999px; font-size: 10.5px; font-weight: 800;
  background: rgba(255,255,255,.95); border: 1px solid rgba(35,31,32,.14); color: var(--primary);
  box-shadow: 0 2px 6px rgba(15,23,42,.12);
}
.film-status-tag.live { border-color: rgba(5,150,105,.4); color: var(--emerald); background: var(--emerald-soft); }
.film-fmts-tag {
  position: absolute; top: 8px; right: 8px; z-index: 2;
  padding: 2px 7px; border-radius: 999px; font-size: 10px; font-weight: 700;
  background: rgba(255,255,255,.94); border: 1px solid rgba(35,31,32,.14); color: var(--text);
}
.film-meta { padding: 8px 11px 10px; }
.film-name {
  font-weight: 700; font-size: 12.8px; color: var(--text);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.film-sub { font-size: 11px; color: var(--muted); margin-top: 2px; }

/* SECTION 2: DEFAULT INTERACTIVE AUDITORIUM & SHOWTIME STUDIO */
.auditorium-card {
  background: radial-gradient(840px 260px at 50% 0%, rgba(127,62,152,.06), transparent 72%), var(--surface);
  border: 1px solid var(--border); border-radius: 22px; padding: 22px; margin-bottom: 22px;
  box-shadow: 0 4px 20px rgba(15,23,42,.05);
  overflow: hidden;
}
.aud-top {
  display: flex; justify-content: space-between; align-items: flex-start; gap: 14px;
  flex-wrap: wrap; margin-bottom: 16px;
}
.aud-top h2 { margin: 0; font-size: 20px; font-weight: 800; color: var(--text); }
.aud-top-sub { color: var(--muted); font-size: 12.5px; margin-top: 3px; }

.picker-tier { margin-bottom: 12px; }
.picker-lbl {
  font-size: 11px; font-weight: 700; color: var(--muted); text-transform: uppercase;
  letter-spacing: .05em; margin-bottom: 6px;
}
.pill-row { display: flex; gap: 7px; flex-wrap: wrap; align-items: center; }
.pick-pill {
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text);
  padding: 7px 12px; border-radius: 11px; font-size: 12.5px; font-weight: 600;
  cursor: pointer; display: inline-flex; align-items: center; gap: 7px;
  transition: border-color .13s, background-color .13s, color .13s;
}
.pick-pill:hover { border-color: var(--border-hi); background: var(--surface-3); }
.pick-pill.on { background: var(--gold-soft); border-color: var(--primary); color: #4E1B63; }
.pick-pill .code {
  font-family: "JetBrains Mono", monospace; font-size: 11px; font-weight: 800;
  padding: 2px 6px; border-radius: 6px; background: var(--surface); color: var(--muted);
  border: 1px solid var(--border);
}
.pick-pill.on .code { background: var(--gold-grad); color: #FFFFFF; border-color: #612678; }
.pick-pill .cnt { font-size: 11px; color: var(--muted); font-weight: 600; }
.pick-pill.on .cnt { color: var(--primary); }

.show-cards { display: flex; gap: 9px; flex-wrap: wrap; }
.show-pill {
  border: 1px solid var(--border); background: var(--surface-2); color: var(--text);
  padding: 8px 13px; border-radius: 12px; cursor: pointer; text-align: left;
  min-width: 148px; transition: border-color .13s, background-color .13s;
}
.show-pill:hover { border-color: var(--border-hi); background: var(--surface-3); }
.show-pill.on { background: var(--gold-soft); border-color: var(--primary); }
.show-pill-time { font-weight: 800; font-size: 13.5px; display: flex; align-items: center; gap: 6px; color: var(--text); }
.show-pill-meta { font-size: 11px; color: var(--muted); margin-top: 2px; }
.show-pill.on .show-pill-time { color: var(--primary); }

.legend {
  display: flex; gap: 14px; flex-wrap: wrap; justify-content: center;
  padding: 9px 14px; background: var(--surface-2); border: 1px solid var(--border);
  border-radius: 12px; margin: 16px 0; font-size: 12px; color: var(--muted);
}
.leg { display: inline-flex; align-items: center; gap: 6px; }
.leg-swatch { width: 14px; height: 14px; border-radius: 5px 5px 3px 3px; border: 1.5px solid #94A3B8; background: #FFFFFF; }

.screen-stage { max-width: 560px; margin: 4px auto 20px; }
.screen-stage svg { width: 100%; height: 58px; display: block; }

.seat-stage-scroll { width: 100%; max-width: 100%; overflow-x: auto; overflow-y: hidden; padding: 4px 2px 10px; }
.seat-canvas {
  --sw: 31px; --sh: 28px; --sg: 5px; --sf: 10px; --aw: 20px;
  display: flex; flex-direction: column; gap: 6px;
  width: max-content; min-width: 100%; align-items: center; margin: 0 auto;
}
.tier-divider {
  width: 100%; max-width: 820px; margin: 10px 0 4px;
  display: flex; justify-content: space-between; align-items: center;
  padding: 5px 12px; border-radius: 9px;
  background: var(--surface-2); border: 1px solid var(--border);
  font-size: 12px; font-weight: 700; color: var(--text);
}
.s-row { display: flex; align-items: center; gap: var(--sg); flex-shrink: 0; }
.s-rlbl {
  width: 24px; flex-shrink: 0; text-align: center;
  font-family: "JetBrains Mono", monospace; font-size: 11px; font-weight: 700; color: var(--muted);
}
.s-aisle { width: var(--aw); flex-shrink: 0; }
.s-gap { width: var(--sw); height: var(--sh); display: inline-block; flex-shrink: 0; }

.seat {
  width: var(--sw); height: var(--sh); padding: 0; flex-shrink: 0;
  border-radius: 8px 8px 4px 4px;
  border: 1.5px solid #94A3B8;
  border-bottom-width: 3px;
  background: #FFFFFF;
  color: var(--text); font-family: "JetBrains Mono", monospace; font-size: var(--sf); font-weight: 700;
  cursor: pointer; display: inline-flex; align-items: center; justify-content: center;
  transition: transform .12s, background-color .12s, border-color .12s;
}
.seat:hover:not(:disabled) { transform: translateY(-2px) scale(1.08); z-index: 4; border-color: var(--primary); background: #FAF5FF; }
.seat.cat-regular { border-color: var(--cyan); }
.seat.cat-premium { border-color: #64748B; }
.seat.cat-semi-recliner { border-color: #2563EB; background: #EFF6FF; }
.seat.cat-lounger { border-color: var(--violet); background: #F5F3FF; }
.seat.cat-vip { border-color: #D97706; background: #FFFBEB; }
.seat.cat-royal { border-color: var(--rose); background: #FDF2F8; }
.seat.cat-recliner { border-color: var(--emerald); background: #ECFDF5; }
.seat.cat-couple { border-color: var(--primary); background: #F5EEF8; }

.seat.sold, .seat.locked, .seat.blocked {
  background: repeating-linear-gradient(135deg, #E5E7EB, #E5E7EB 4px, #F3F4F6 4px, #F3F4F6 8px);
  border-color: #CBD5E1;
  color: #9CA3AF; cursor: not-allowed;
}
.seat.counter-only { border-style: dashed; border-color: #94A3B8; background: var(--surface-2); color: var(--muted); cursor: not-allowed; }
.seat.bot-pick {
  background: linear-gradient(135deg, #10B981 0%, #059669 100%) !important;
  color: #FFFFFF !important; border-color: #047857 !important;
  box-shadow: 0 4px 12px rgba(5,150,105,.30);
}
.seat.pinned {
  background: var(--gold-grad) !important;
  color: #FFFFFF !important; border-color: #4E1B63 !important;
  box-shadow: 0 4px 12px rgba(127,62,152,.34);
}
.seat.backup1 {
  background: #0284C7 !important;
  color: #FFFFFF !important; border-color: #0369A1 !important;
  box-shadow: 0 4px 10px rgba(2,132,199,.28);
}
.seat.backup2 {
  background: #D97706 !important;
  color: #FFFFFF !important; border-color: #B45309 !important;
  box-shadow: 0 4px 10px rgba(217,119,6,.28);
}

.seat-dock {
  margin-top: 16px; padding: 14px 18px; border-radius: 14px;
  background: var(--surface-2); border: 1px solid var(--border);
  display: flex; justify-content: space-between; align-items: center; gap: 14px; flex-wrap: wrap;
}

/* SECTION 3: 2-COLUMN PRIORITY BOOKING RULES + TICKET PASS */
.studio { display: grid; grid-template-columns: 1.32fr .88fr; gap: 22px; align-items: start; }
@media (max-width: 980px) { .studio { grid-template-columns: 1fr; } }

.section-card {
  background: var(--surface); border: 1px solid var(--border);
  border-radius: 18px; padding: 22px; margin-bottom: 18px;
  box-shadow: 0 2px 14px rgba(15,23,42,.04);
}
.sec-head { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 14px; }
.sec-head h2 { margin: 0; font-size: 17px; font-weight: 700; color: var(--text); }
.sec-sub { color: var(--muted); font-size: 12.5px; margin-top: 2px; }
.fld-lbl { display: block; font-size: 12.5px; font-weight: 600; color: var(--muted); margin: 14px 0 8px; }

/* Theatres Priority List */
.theatre-list { display: grid; grid-template-columns: 1fr; gap: 8px; }
.theatre-card {
  display: flex; align-items: center; gap: 12px;
  padding: 10px 13px; border-radius: 12px;
  background: var(--surface-2); border: 1px solid var(--border);
  transition: background-color .14s, border-color .14s;
}
.theatre-card.on { background: #FDFBFE; border-color: var(--gold-line); }
.theatre-toggle { width: 17px; height: 17px; accent-color: var(--primary); cursor: pointer; }
.rank-tag {
  min-width: 30px; height: 24px; border-radius: 7px;
  display: grid; place-items: center; font-size: 11.5px; font-weight: 800;
  background: var(--surface); color: var(--muted); border: 1px solid var(--border);
}
.theatre-card.on .rank-tag { background: var(--gold-grad); color: #FFFFFF; border-color: #612678; }
.theatre-meta { font-size: 11.5px; color: var(--muted); }
.reorder-btns { display: flex; gap: 4px; }
.ico-btn {
  width: 28px; height: 28px; border-radius: 8px; border: 1px solid var(--border);
  background: var(--surface); color: var(--muted); cursor: pointer; display: grid; place-items: center;
}
.ico-btn:hover:not(:disabled) { border-color: var(--border-hi); color: var(--text); background: var(--surface-3); }
.ico-btn:disabled { opacity: .35; cursor: default; }

/* Segmented Controls & Chips */
.seg {
  display: inline-flex; padding: 3px; border-radius: 11px;
  background: var(--surface-2); border: 1px solid var(--border); gap: 3px; flex-wrap: wrap;
}
.seg-btn {
  border: 0; background: transparent; color: var(--muted);
  padding: 6px 12px; border-radius: 8px; font-size: 12.5px; font-weight: 600; cursor: pointer;
  transition: background-color .12s, color .12s;
}
.seg-btn.on { background: var(--surface); color: var(--primary); font-weight: 700; box-shadow: 0 1px 4px rgba(15,23,42,.10); }

.chips { display: flex; gap: 7px; flex-wrap: wrap; align-items: center; }
.chip {
  height: 35px; min-width: 42px; padding: 0 13px; border-radius: 10px;
  background: var(--surface); border: 1px solid var(--border); color: var(--text);
  font-weight: 600; font-size: 13px; cursor: pointer;
  display: inline-flex; align-items: center; justify-content: center; gap: 5px;
  transition: border-color .12s, background-color .12s, color .12s;
}
.chip:hover { border-color: var(--border-hi); background: var(--surface-2); }
.chip.on { background: var(--gold-grad); border-color: #612678; color: #FFFFFF; font-weight: 700; }

.stepper {
  display: inline-flex; align-items: center; background: var(--surface);
  border: 1px solid var(--border-hi); border-radius: 11px; padding: 3px;
}
.step-btn {
  width: 32px; height: 30px; border: 0; border-radius: 8px; background: var(--surface-2);
  color: var(--text); font-weight: 700; cursor: pointer;
}
.step-btn:hover { background: var(--surface-3); }
.stepper input {
  width: 38px; text-align: center; border: 0; background: transparent;
  padding: 0; font-weight: 700; font-family: "JetBrains Mono", monospace; outline: none;
  -moz-appearance: textfield; appearance: textfield;
}
.stepper input::-webkit-outer-spin-button,
.stepper input::-webkit-inner-spin-button { -webkit-appearance: none; margin: 0; }

.auditorium-mini {
  display: flex; align-items: center; gap: 6px; flex-wrap: wrap;
  padding: 12px 14px; border-radius: 13px;
  background: linear-gradient(180deg, #F5EEF8, #FAFBFD);
  border: 1px solid var(--border);
}
.mini-screen {
  font-size: 10px; font-weight: 800; letter-spacing: .12em; color: var(--primary);
  text-transform: uppercase; padding-right: 10px; border-right: 1px solid var(--border-hi); margin-right: 2px;
}
.mini-row {
  width: 30px; height: 30px; border-radius: 8px 8px 4px 4px;
  border: 1px solid var(--border-hi); background: var(--surface); color: var(--text);
  font-family: "JetBrains Mono", monospace; font-size: 12px; font-weight: 700; cursor: pointer;
  transition: background-color .12s, color .12s, border-color .12s;
}
.mini-row:hover { border-color: var(--primary); }
.mini-row.on { background: var(--gold-grad); color: #FFFFFF; border-color: #612678; }

.check-pill {
  display: inline-flex; align-items: center; gap: 8px; padding: 7px 12px;
  border-radius: 10px; background: var(--surface-2); border: 1px solid var(--border);
  font-size: 12.5px; cursor: pointer; user-select: none; color: var(--text);
}
.check-pill input { accent-color: var(--primary); width: 15px; height: 15px; margin: 0; }
.split-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
@media (max-width: 600px) { .split-2 { grid-template-columns: 1fr; } }

input[type=number], input[type=text], input[type=time], input[type=date] {
  background: var(--surface); border: 1px solid var(--border-hi);
  border-radius: 10px; padding: 8px 11px; color: var(--text); outline: none;
}
input:focus { border-color: var(--primary); }

/* Right Column: Priority Pass Ticket Card */
.pass-sticky { position: sticky; top: 18px; }
.pass-card {
  background: linear-gradient(180deg, #F8F3FB 0%, #FFFFFF 28%);
  border: 1px solid var(--border-hi);
  border-radius: 20px; overflow: hidden;
  box-shadow: 0 18px 46px rgba(15,23,42,.08);
}
.pass-head {
  padding: 18px 22px 16px;
  display: flex; justify-content: space-between; align-items: center; gap: 10px;
}
.state-chip {
  display: inline-flex; align-items: center; gap: 7px; padding: 5px 12px;
  border-radius: 999px; font-size: 12px; font-weight: 700;
  background: var(--surface); border: 1px solid var(--border); color: var(--muted);
}
.state-chip .pulse { width: 8px; height: 8px; border-radius: 50%; background: currentColor; }
.state-chip.watching { background: #E0F2FE; border-color: rgba(2,132,199,.35); color: var(--cyan); }
.state-chip.watching .pulse { animation: pulseDot 1.5s infinite; }
.state-chip.match { background: var(--emerald-soft); border-color: rgba(5,150,105,.4); color: var(--emerald); }
.state-chip.action { background: #FEF2F2; border-color: rgba(220,38,38,.4); color: var(--coral); }
@keyframes pulseDot { 0%, 100% { opacity: 1; } 50% { opacity: .3; } }

.pass-title { padding: 0 22px 16px; }
.pass-title h3 { margin: 0 0 3px; font-size: 20px; color: var(--text); }
.pass-title .sub { color: var(--muted); font-size: 12.5px; }

.ticket-tear { position: relative; border-top: 1.5px dashed rgba(35,31,32,.16); margin: 0 12px; }
.ticket-tear::before, .ticket-tear::after {
  content: ""; position: absolute; top: -9px; width: 16px; height: 16px;
  border-radius: 50%; background: var(--bg); border: 1px solid var(--border);
}
.ticket-tear::before { left: -21px; }
.ticket-tear::after { right: -21px; }

.pass-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; padding: 18px 22px; }
.pk { font-size: 11px; color: var(--muted); text-transform: uppercase; letter-spacing: .05em; }
.pv { font-weight: 700; font-size: 13px; margin-top: 3px; color: var(--text); }
.pass-body { padding: 0 22px 22px; }

.mode-switch { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-bottom: 12px; }
.mode-opt {
  text-align: left; padding: 10px 12px; border-radius: 12px;
  background: var(--surface-2); border: 1px solid var(--border); cursor: pointer;
}
.mode-opt b { display: block; font-size: 13px; margin-bottom: 2px; color: var(--text); }
.mode-opt span { font-size: 11px; color: var(--muted); display: block; }
.mode-opt.on { background: var(--gold-soft); border-color: var(--primary); }

.winner-box {
  margin-top: 14px; padding: 14px; border-radius: 13px;
  background: var(--emerald-soft); border: 1px solid rgba(5,150,105,.38);
}

details.drawer {
  margin-top: 14px; border-radius: 14px;
  background: var(--surface); border: 1px solid var(--border); overflow: hidden;
  box-shadow: 0 2px 10px rgba(15,23,42,.04);
}
details.drawer summary {
  padding: 11px 16px; cursor: pointer; font-weight: 600; font-size: 12.5px;
  color: var(--muted); display: flex; justify-content: space-between; align-items: center; list-style: none;
}
details.drawer summary::-webkit-details-marker { display: none; }
details.drawer[open] summary { color: var(--text); border-bottom: 1px solid var(--border); }
.drawer-body { padding: 12px 16px 14px; }
.eval-list { display: flex; flex-direction: column; gap: 7px; max-height: 220px; overflow-y: auto; }
.eval-item {
  display: flex; justify-content: space-between; align-items: center; gap: 10px;
  padding: 8px 10px; border-radius: 10px; background: var(--surface-2); border: 1px solid var(--border); font-size: 12px;
}
.eval-item.ok { border-color: rgba(5,150,105,.38); background: var(--emerald-soft); }
.log-box {
  margin-top: 10px; max-height: 150px; overflow-y: auto; padding: 10px;
  border-radius: 10px; background: var(--surface-2); border: 1px solid var(--border);
  font-family: "JetBrains Mono", monospace; font-size: 11px; color: var(--muted); white-space: pre-wrap;
}

/* TAB 2: THEATRES & RATES DIRECTORY */
.guide-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(380px, 1fr)); gap: 16px; }
@media (max-width: 500px) { .guide-grid { grid-template-columns: 1fr; } }
.hall-line {
  display: flex; justify-content: space-between; align-items: center; gap: 10px;
  padding: 9px 0; border-bottom: 1px solid var(--border); font-size: 12.5px;
}
.hall-line:last-child { border-bottom: 0; }
</style>
</head>
<body>
<div class="shell">
  <!-- TOP NAVIGATION -->
  <header class="nav">
    <div class="brand">
      <img class="brand-logo" src="https://starcineplex.com/brands/star-cineplex/logo.svg?v=34fdc4e972" alt="Star Cineplex" />
      <div class="brand-sub">Personal Booking Studio</div>
    </div>

    <nav class="tabs" role="tablist">
      <button class="tab on" data-tab="studio">Booking &amp; Seat Map</button>
      <button class="tab" data-tab="guide">Theatres &amp; Rates</button>
    </nav>

    <div class="nav-right">
      <button class="acct-pill" id="authBadge" title="Connect your Star Cineplex account for instant reservation">
        <span class="dot"></span>
        <span id="authText">Checking Account...</span>
      </button>
      <button class="btn btn-sm" id="refreshBtn">Sync Live</button>
      <button class="btn btn-sm" id="reloadBtn">Reload</button>
    </div>
  </header>

  <!-- ACTION REQUIRED ALERT -->
  <div id="alertBanner" class="action-banner hidden">
    <div>
      <b style="color:var(--coral)">Action Needed in App:</b>
      <span id="alertText"></span>
    </div>
    <button class="btn btn-sm btn-danger" onclick="this.parentElement.classList.add('hidden')">Dismiss</button>
  </div>

  <!-- ========================================================= -->
  <!-- VIEW 1: BOOKING & DEFAULT SEAT MAP STUDIO                 -->
  <!-- ========================================================= -->
  <section id="tab-studio">
    <!-- TOP CINEMATIC BILLBOARD + BANNER MOVIE SHELF (NO DROPDOWN!) -->
    <div class="showcase">
      <div class="billboard-media">
        <div class="billboard-bg" id="heroBg"></div>
        <div class="bb-arrows">
          <button class="bb-arrow" id="heroPrevBtn" title="Previous movie">‹</button>
          <button class="bb-arrow" id="heroNextBtn" title="Next movie">›</button>
        </div>
      </div>

      <div class="billboard-details">
        <div class="poster-card"><img id="heroPoster" alt="Movie poster" /></div>
        <div class="bb-info">
          <div class="bb-badges" id="heroBadges"></div>
          <h1 class="bb-title" id="heroTitle">Loading Star Cineplex Slate...</h1>
          <p class="bb-synopsis" id="heroSynopsis"></p>
          <div class="bb-actions">
            <a class="btn btn-sm hidden" id="heroTrailerBtn" href="#" target="_blank" rel="noopener">Watch Trailer ↗</a>
            <button class="btn btn-sm" id="heroScrollSeatsBtn">Jump to Seats ↓</button>
            <button class="btn btn-sm" id="updateMoviesBtn">Refresh Live Slate</button>
            <span style="font-size:12px; color:var(--muted)" id="heroHorizonNote"></span>
          </div>
        </div>
      </div>

      <div class="film-shelf">
        <div class="shelf-bar">
          <div class="filter-pills" id="filmFilterBar">
            <button class="f-pill on" data-filter="all">All Films</button>
            <button class="f-pill" data-filter="now">Now Showing</button>
            <button class="f-pill" data-filter="soon">Coming Soon</button>
          </div>
          <div style="font-size:12px; color:var(--muted)">Select a movie banner to inspect live showtimes &amp; seats</div>
        </div>
        <div class="poster-strip" id="filmPosterStrip"></div>
      </div>
    </div>

    <!-- DEFAULT INTEGRATED AUDITORIUM & SHOWTIME PICKER (NO DROPDOWNS!) -->
    <div class="auditorium-card" id="auditoriumSection">
      <div class="aud-top">
        <div>
          <h2 id="mapShowTitle">Loading Star Cineplex Auditorium...</h2>
          <div class="aud-top-sub" id="mapShowMeta">Fetching real halls and seat availability...</div>
        </div>
        <div class="flex-row">
          <div id="mapBotVerdict"></div>
          <button class="btn btn-sm" id="refreshSeatMapBtn">Refresh Seats</button>
        </div>
      </div>

      <div class="picker-tier">
        <div class="picker-lbl" id="theatrePickerLbl">Theatre</div>
        <div class="pill-row" id="audTheatrePills"></div>
      </div>

      <div class="picker-tier" id="audDateTier">
        <div class="picker-lbl">Date</div>
        <div class="pill-row" id="audDatePills"></div>
      </div>

      <div class="picker-tier">
        <div class="picker-lbl" id="audShowOrHallLbl">Showtime &amp; Hall</div>
        <div class="show-cards" id="audShowOrHallPills"></div>
      </div>

      <div class="legend" id="seatLegend"></div>

      <div class="screen-stage">
        <svg viewBox="0 0 600 58">
          <defs>
            <linearGradient id="beamGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stop-color="rgba(127,62,152,0.16)"/>
              <stop offset="100%" stop-color="rgba(127,62,152,0)"/>
            </linearGradient>
          </defs>
          <path d="M 38 15 Q 300 2 562 15" fill="none" stroke="#7F3E98" stroke-width="3.5" stroke-linecap="round"/>
          <path d="M 52 17 Q 300 5 548 17 L 505 55 L 95 55 Z" fill="url(#beamGrad)"/>
          <text x="300" y="38" text-anchor="middle" fill="#231F20" font-size="13" font-weight="700" letter-spacing="4">SCREEN · স্ক্রিন</text>
        </svg>
      </div>

      <div class="seat-stage-scroll">
        <div id="seatGridWrap">
          <div style="color:var(--muted); padding:28px; text-align:center">Loading live seats from Star Cineplex...</div>
        </div>
      </div>

      <div class="seat-dock" id="seatFooterBar" style="display:none">
        <div>
          <b id="manualSelSummary">Recommended seats highlighted in emerald</b>
          <div style="font-size:12px; color:var(--muted); margin-top:2px" id="seatHoverInfo">Hover or click any open seat to check its price tier or select it manually.</div>
        </div>
        <div class="flex-row">
          <div class="seg" id="pinSlotSeg">
            <button type="button" class="seg-btn on" data-slot="0">Primary</button>
            <button type="button" class="seg-btn" data-slot="1">Backup 1</button>
            <button type="button" class="seg-btn" data-slot="2">Backup 2</button>
          </div>
          <button class="btn hidden" id="clearMapPinsBtn">Clear Set</button>
          <button class="btn" id="pinSelectedBtn">Pin to Primary</button>
          <button class="btn hidden" id="chromePracticeBtn">Preview Seats Live</button>
          <button class="btn btn-gold hidden" id="chromeAutoBookBtn">Book Selected Now</button>
          <a class="btn hidden" id="officialLinkBtn" href="#" target="_blank" rel="noopener">Official Page ↗</a>
        </div>
      </div>
    </div>

    <!-- PRIORITY WATCH CONFIGURATION + TICKET PASS -->
    <div class="studio">
      <div>
        <!-- CARD 1: THEATRES PRIORITY -->
        <div class="section-card">
          <div class="sec-head">
            <div>
              <h2>1. Priority Theatre Order</h2>
              <div class="sec-sub">When tickets open, theatres are checked in order #1 → #2 → #3 until your group fits.</div>
            </div>
            <label class="check-pill">
              <input type="checkbox" id="outsideDhaka" /> Include outside Dhaka
            </label>
          </div>
          <div class="theatre-list" id="branchList"></div>
        </div>

        <!-- CARD 2: TICKETS, REAL PRICES & SEAT CLASSES -->
        <div class="section-card">
          <div class="sec-head">
            <div>
              <h2>2. Tickets, Price Tier &amp; Seat Placement</h2>
              <div class="sec-sub">All prices and categories below come straight from Star Cineplex's live schedule &amp; halls.</div>
            </div>
          </div>

          <div class="split-2">
            <div>
              <span class="fld-lbl" style="margin-top:0">Number of Tickets (Max 10/order on Star Cineplex)</span>
              <div class="flex-row">
                <div class="stepper">
                  <button class="step-btn" id="seatMinus">−</button>
                  <input type="number" id="seatInput" min="1" max="10" value="6" />
                  <button class="step-btn" id="seatPlus">+</button>
                </div>
                <div class="chips" id="seatQuickChips"></div>
              </div>
              <label class="check-pill" style="margin-top:10px">
                <input type="checkbox" id="requireAdjacent" checked /> Sit side-by-side (never across aisles)
              </label>
            </div>

            <div>
              <span class="fld-lbl" style="margin-top:0">Ticket Price Preference (BDT)</span>
              <div class="seg" id="priceModeSeg">
                <button class="seg-btn" data-pm="any">Any Price</button>
                <button class="seg-btn on" data-pm="cap">Up to Max ৳</button>
                <button class="seg-btn" data-pm="exact">Exact Rate ৳</button>
              </div>
              <div id="priceCapWrap" class="chips" style="margin-top:10px"></div>
              <div id="priceExactWrap" class="chips hidden" style="margin-top:10px"></div>
            </div>
          </div>

          <span class="fld-lbl">Allowed Seat Categories (Live Star Cineplex Tiers)</span>
          <div class="chips" id="categoryChips"></div>

          <div class="flex-row" style="margin-top:12px">
            <label class="check-pill"><input type="checkbox" id="noVip" /> Skip VIP &amp; Royal halls</label>
            <label class="check-pill"><input type="checkbox" id="noAtmos" /> Skip Dolby Atmos halls</label>
            <label class="check-pill"><input type="checkbox" id="noSemi" /> Skip Semi-Recliner</label>
            <label class="check-pill"><input type="checkbox" id="comfortOnly" checked /> Center comfort zone (avoid front A/B &amp; outer corners)</label>
          </div>

          <div class="sec-head" style="margin-top:16px; margin-bottom:6px">
            <span class="fld-lbl" style="margin:0">Preferred Rows for Auto-Pick (Row A = closest to screen)</span>
            <div class="flex-row">
              <button class="btn btn-sm" id="comfortRowsBtn">Sweet Spot (E to J)</button>
              <button class="btn btn-sm" id="clearRowsBtn">Any Row</button>
            </div>
          </div>
          <div class="auditorium-mini" id="rowBar"></div>
          <div class="flex-row" style="justify-content:space-between; margin-top:10px; gap:8px">
            <div class="flex-row">
              <label class="check-pill"><input type="checkbox" id="rowFallback" checked /> Fallback to next center row if full</label>
              <label class="check-pill"><input type="checkbox" id="anywhereFallback" checked /> Grab N together anywhere in hall if needed</label>
            </div>
            <div class="flex-row" id="pinnedBar"></div>
          </div>
        </div>

        <!-- CARD 3: SHOWTIMES, REAL FORMATS & CHECKOUT -->
        <div class="section-card" style="margin-bottom:0">
          <div class="sec-head">
            <div>
              <h2>3. Showtimes, Format &amp; Checkout</h2>
              <div class="sec-sub" id="showWindowSub">Star Cineplex publishes online shows within its active schedule window.</div>
            </div>
          </div>

          <span class="fld-lbl" style="margin-top:0">Target Dates (empty = any open date)</span>
          <div class="chips" id="dateChips"></div>
          <div class="flex-row" style="margin-top:8px">
            <input type="date" id="customDateInput" />
            <button class="btn btn-sm" id="addDateBtn">+ Add Target Date</button>
          </div>

          <div class="split-2" style="margin-top:14px">
            <div>
              <span class="fld-lbl" style="margin-top:0">Showtime Hours</span>
              <div class="seg" id="windowSeg">
                <button class="seg-btn" data-w="09:00-23:59">All Day</button>
                <button class="seg-btn on" data-w="14:00-23:00">2 PM to 11 PM</button>
                <button class="seg-btn" data-w="17:30-23:30">Evening</button>
                <button class="seg-btn" data-w="CUSTOM">Custom</button>
              </div>
              <div class="flex-row" style="margin-top:8px">
                <input type="time" id="timeStart" value="14:00" />
                <span style="color:var(--muted)">to</span>
                <input type="time" id="timeEnd" value="23:00" />
              </div>
            </div>

            <div>
              <span class="fld-lbl" style="margin-top:0">Projection Format <span id="movieFmtHint" style="color:var(--gold)"></span></span>
              <div class="seg" id="formatSeg">
                <button class="seg-btn on" data-f="3D_FIRST">3D First</button>
                <button class="seg-btn" data-f="ANY">Any</button>
                <button class="seg-btn" data-f="2D">2D Only</button>
                <button class="seg-btn" data-f="3D">3D Only</button>
              </div>

              <span class="fld-lbl" style="margin-top:12px">Star Cineplex Payment Option <span id="guestCheckoutNote" style="color:var(--muted); font-weight:500"></span></span>
              <div class="seg" id="checkoutSeg"></div>
            </div>
          </div>
        </div>
      </div>

      <!-- RIGHT COLUMN: PRIORITY PASS TICKET CARD -->
      <aside class="pass-sticky">
        <div class="pass-card">
          <div class="pass-head">
            <span class="state-chip" id="readyPill"><span class="pulse"></span><span id="readyText">Standby</span></span>
            <span class="mono" style="font-size:11.5px; color:var(--muted)" id="lastCheckLine">Not checked yet</span>
          </div>

          <div class="pass-title">
            <h3 id="sumMovieTitle">Avengers: Doomsday</h3>
            <div class="sub" id="sumMovieMeta">Coming Soon · 2D / 3D</div>
          </div>

          <div class="ticket-tear"></div>

          <div class="pass-grid">
            <div><div class="pk">Theatres</div><div class="pv" id="sumBranches">#1 CPU → #2 BSC</div></div>
            <div><div class="pk">Tickets &amp; Tier</div><div class="pv" id="sumSeatsCap">6 together · Max ৳650</div></div>
            <div><div class="pk">Show Window</div><div class="pv" id="sumWhen">Any date · 2 PM to 11 PM</div></div>
            <div><div class="pk">Format &amp; Pay</div><div class="pv" id="sumPay">3D first · bKash (Auto Page)</div></div>
          </div>

          <div class="pass-body">
            <div class="mode-switch">
              <div class="mode-opt" id="modePractice">
                <b>Check Only</b>
                <span>Preview matched seats first</span>
              </div>
              <div class="mode-opt on" id="modeAuto">
                <b>Auto-Reserve</b>
                <span>Hold seats &amp; open bKash</span>
              </div>
            </div>

            <label class="check-pill" style="width:100%; justify-content:flex-start; margin-bottom:12px">
              <input type="checkbox" id="autoStart" /> Resume watching automatically when this tab opens
            </label>

            <button class="btn btn-gold btn-lg" id="armBtn">Activate Priority Watch</button>
            <button class="btn btn-lg" style="margin-top:8px" id="liveCheckBtn">Check Live Availability Now</button>

            <div style="text-align:center; margin-top:10px; font-size:12px; color:var(--muted)" id="watcherStatusLine">
              Ready to scan Star Cineplex inventory
            </div>

            <div id="winnerBanner" class="winner-box hidden">
              <div style="font-weight:700; color:var(--emerald); margin-bottom:8px" id="winnerText"></div>
              <div class="flex-row">
                <button class="btn btn-gold btn-sm" id="launchWinnerAutoBtn">Reserve Now</button>
                <button class="btn btn-sm" id="launchWinnerPracticeBtn">Preview Seats</button>
                <button class="btn btn-sm" id="inspectWinnerBtn">Show in Map ↑</button>
              </div>
            </div>
          </div>
        </div>

        <details class="drawer" id="resultsDrawer">
          <summary>
            <span>Scanner Settings &amp; Live Log</span>
            <span class="pill-badge" id="evalCountTag">0 shows</span>
          </summary>
          <div class="drawer-body">
            <div class="flex-row" style="justify-content:space-between; margin-bottom:12px">
              <div>
                <div style="font-size:11.5px; color:var(--muted); margin-bottom:5px">Check Frequency</div>
                <div class="seg" id="pollSeg">
                  <button class="seg-btn" data-s="5">5s</button>
                  <button class="seg-btn on" data-s="10">10s</button>
                  <button class="seg-btn" data-s="15">15s</button>
                  <button class="seg-btn" data-s="30">30s</button>
                </div>
              </div>
              <div class="flex-row">
                <label class="check-pill"><input type="checkbox" id="soundAlert" checked /> Alert chime</label>
                <button class="btn btn-sm" id="testSoundBtn">Test</button>
              </div>
            </div>
            <div class="eval-list" id="evalList">
              <div style="color:var(--muted); font-size:12px">Click "Check Live Availability Now" to scan all live Star Cineplex shows.</div>
            </div>
            <div class="log-box" id="logBox"></div>
          </div>
        </details>
      </aside>
    </div>
  </section>

  <!-- ========================================================= -->
  <!-- VIEW 2: REAL STAR CINEPLEX THEATRES & RATES DIRECTORY     -->
  <!-- ========================================================= -->
  <section id="tab-guide" class="hidden">
    <div class="section-card" style="margin-bottom:18px">
      <h2 style="margin:0 0 4px">Star Cineplex Theatres, Halls &amp; Live Rates</h2>
      <div class="sec-sub" id="guideSubText">Directory synced live from Star Cineplex across all 9 branches and 27 halls. Click any hall to inspect its real seat map.</div>
    </div>
    <div class="guide-grid" id="guideGrid"></div>
  </section>
</div>

<script>
const $ = s => document.querySelector(s);
const $$ = s => [...document.querySelectorAll(s)];

let catalog = { movies: [], venues: [], shows: [], availablePrices: [], categories: [], paymentMethods: [], guestCheckoutEnabled: false, visibilityHorizonDays: 2 };
let cfg = {};
let activeSeatMap = null;
let activeBotPick = null;
let manualClickedSeats = new Set();
let activePinSlot = 0;
let audBranchId = null;
let audDate = null;
let audShowId = null;
let audHallId = null;
let lastAlertSeq = 0;
let lastSeenCheck = null;
let autoStartDone = false;
let priceMode = "cap";
let filmFilter = "all";

const CAT_LABELS = {
  "regular": "Regular", "premium": "Premium", "semi-recliner": "Semi-Recliner",
  "lounger": "Lounger", "vip": "VIP", "royal": "Royal", "recliner": "Recliner", "couple": "Couple"
};
const ALL_ROWS = ["A","B","C","D","E","F","G","H","J","K","L","M","N","P","Q","R","S"];
const COMFORT_ROWS = ["E","F","G","H","J"];

// Tab navigation
$$(".tab").forEach(btn => {
  btn.onclick = () => {
    $$(".tab").forEach(b => b.classList.remove("on"));
    btn.classList.add("on");
    const t = btn.dataset.tab;
    $("#tab-studio").classList.toggle("hidden", t !== "studio");
    $("#tab-guide").classList.toggle("hidden", t !== "guide");
  };
});

function playChime() {
  try {
    const ctx = new (window.AudioContext || window.webkitAudioContext)();
    [[523.25, 0], [659.25, .12], [783.99, .24], [1046.5, .36]].forEach(([freq, d]) => {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.type = "triangle"; o.frequency.value = freq;
      g.gain.setValueAtTime(0.001, ctx.currentTime + d);
      g.gain.exponentialRampToValueAtTime(0.22, ctx.currentTime + d + 0.02);
      g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + d + 0.35);
      o.connect(g); g.connect(ctx.destination);
      o.start(ctx.currentTime + d); o.stop(ctx.currentTime + d + 0.38);
    });
  } catch (e) {}
}

function fmt12h(hhmm) {
  if (!hhmm) return "";
  const [h, m] = hhmm.split(":").map(Number);
  return `${h % 12 || 12}:${String(m).padStart(2, "0")} ${h >= 12 ? "PM" : "AM"}`;
}

function esc(str) {
  return String(str || "").replace(/[&<>"']/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"})[c]);
}

function inferPriceMode() {
  if (cfg.exactPrices && cfg.exactPrices.length) priceMode = "exact";
  else if (cfg.maxPrice) priceMode = "cap";
  else priceMode = "any";
}

function currentMovie() {
  return catalog.movies.find(m => m.slug === cfg.movieSlug) || catalog.movies[0] || null;
}

// ==========================================
// HERO BILLBOARD + FILM BANNER SHELF
// ==========================================
function renderHero() {
  const m = currentMovie();
  if (!m) return;
  const imgUrl = m.posterUrl || m.bannerUrl || "";
  const bgUrl = m.backdropUrl || m.bannerUrl || m.posterUrl || "";
  $("#heroPoster").src = imgUrl;
  $("#heroBg").style.backgroundImage = bgUrl ? `url('${bgUrl}')` : "none";
  $("#heroTitle").textContent = m.title || m.slug;
  $("#heroSynopsis").textContent = m.synopsis || "";

  const bd = [];
  if (m.showCount > 0) {
    bd.push(`<span class="pill-badge emerald">Now Showing · ${m.showCount} live shows</span>`);
  } else {
    bd.push(`<span class="pill-badge gold">Coming Soon</span>`);
  }
  const rel = m.localReleaseDate || m.releaseDate;
  if (rel) bd.push(`<span class="pill-badge">${m.localReleaseDate ? "BD Release" : "Release"} ${rel}</span>`);
  if (m.duration) bd.push(`<span class="pill-badge">${m.duration} min</span>`);
  if (m.certificate) bd.push(`<span class="pill-badge">Rated ${esc(m.certificate)}</span>`);
  if (m.languageName) bd.push(`<span class="pill-badge">${esc(m.languageName)}</span>`);
  (m.formats || []).forEach(f => bd.push(`<span class="pill-badge cyan">${esc(f)}</span>`));
  (m.genres || []).slice(0, 3).forEach(g => bd.push(`<span class="pill-badge">${esc(g)}</span>`));
  if (m.rating > 0 && m.ratingCount > 0) bd.push(`<span class="pill-badge gold">★ ${m.rating} (${m.ratingCount})</span>`);
  $("#heroBadges").innerHTML = bd.join("");

  const tr = $("#heroTrailerBtn");
  if (m.trailerUrl) { tr.href = m.trailerUrl; tr.classList.remove("hidden"); }
  else tr.classList.add("hidden");

  $("#heroHorizonNote").textContent = `Live schedule window: ${catalog.visibilityHorizonDays || 2} days`;
  $("#movieFmtHint").textContent = (m.formats && m.formats.length) ? `(${m.formats.join(" / ")} available)` : "";

  renderFilmShelf();
}

function getFilteredMovies() {
  if (filmFilter === "now") return catalog.movies.filter(m => m.showCount > 0 || m.isNowShowing);
  if (filmFilter === "soon") return catalog.movies.filter(m => m.showCount === 0 && !m.isNowShowing);
  return catalog.movies;
}

function renderFilmShelf() {
  const allCnt = catalog.movies.length;
  const nowCnt = catalog.movies.filter(m => m.showCount > 0 || m.isNowShowing).length;
  const soonCnt = catalog.movies.filter(m => m.showCount === 0 && !m.isNowShowing).length;
  $$("#filmFilterBar .f-pill").forEach(btn => {
    const k = btn.dataset.filter;
    btn.classList.toggle("on", k === filmFilter);
    btn.textContent = k === "all" ? `All Films (${allCnt})` : k === "now" ? `Now Showing (${nowCnt})` : `Coming Soon (${soonCnt})`;
  });

  const list = getFilteredMovies();
  $("#filmPosterStrip").innerHTML = list.map(m => {
    const active = m.slug === cfg.movieSlug;
    const thumb = m.bannerUrl || m.posterUrl || "";
    const statusText = m.showCount > 0 ? `Live · ${m.showCount}` : (m.localReleaseDate || m.releaseDate || "Soon");
    const fmtText = (m.formats || []).join("/");
    const genreText = (m.genres || []).slice(0,2).join(" · ") || "Star Cineplex";
    return `<button type="button" class="film-tile ${active ? "on" : ""}" data-slug="${m.slug}">
      <div class="film-thumb">
        <img src="${thumb}" alt="${esc(m.title)}" loading="lazy" />
      </div>
      <div class="film-meta">
        <div class="film-name">${esc(m.title)}</div>
        <div class="film-sub">
          <span style="font-weight:700; color:${m.showCount > 0 ? "var(--emerald)" : "var(--primary)"}">${esc(statusText)}</span>
          ${fmtText ? ` · ${esc(fmtText)}` : ""} · ${esc(genreText)}
        </div>
      </div>
    </button>`;
  }).join("");

  $$("#filmPosterStrip .film-tile").forEach(tile => {
    tile.onclick = () => selectMovie(tile.dataset.slug);
  });
}

async function selectMovie(slug) {
  if (!slug || slug === cfg.movieSlug) return;
  cfg.movieSlug = slug;
  lastSeenCheck = null;
  audBranchId = null;
  audDate = null;
  audShowId = null;
  audHallId = null;
  manualClickedSeats.clear();

  $("#winnerBanner").classList.add("hidden");
  $("#readyPill").className = cfg.armed ? "state-chip watching" : "state-chip";
  $("#readyText").textContent = cfg.armed ? "Watching Live" : "Standby";
  $("#watcherStatusLine").textContent = cfg.armed ? "Watching selected film..." : "Standby";
  $("#evalCountTag").textContent = "0 shows";
  $("#evalList").innerHTML = `<div style="color:var(--muted); font-size:12px">Click "Check Live Availability Now" to scan this film's shows.</div>`;

  renderHero();
  renderPriceControls();
  renderDateChips();
  updateSummary();
  await saveConfig();
  loadDefaultAuditorium();
}

$("#heroPrevBtn").onclick = () => {
  const list = getFilteredMovies();
  if (!list.length) return;
  const idx = list.findIndex(m => m.slug === cfg.movieSlug);
  const next = list[(idx <= 0 ? list.length : idx) - 1];
  selectMovie(next.slug);
};
$("#heroNextBtn").onclick = () => {
  const list = getFilteredMovies();
  if (!list.length) return;
  const idx = list.findIndex(m => m.slug === cfg.movieSlug);
  const next = list[(idx + 1) % list.length];
  selectMovie(next.slug);
};
$$("#filmFilterBar .f-pill").forEach(btn => {
  btn.onclick = () => { filmFilter = btn.dataset.filter; renderFilmShelf(); };
});
$("#heroScrollSeatsBtn").onclick = () => $("#auditoriumSection").scrollIntoView({ behavior: "smooth", block: "start" });

// ==========================================
// DEFAULT INTEGRATED AUDITORIUM & SEAT MAP
// ==========================================
function loadDefaultAuditorium() {
  const m = currentMovie();
  if (!m) return;
  const movieShows = catalog.shows.filter(s => s.movieId === m.id);

  if (movieShows.length > 0) {
    renderLiveAuditoriumPickers(m, movieShows);
  } else {
    renderPreSaleAuditoriumPickers(m);
  }
}

function renderLiveAuditoriumPickers(m, movieShows) {
  $("#theatrePickerLbl").textContent = `Theatres Playing ${m.title} (${movieShows.length} shows)`;
  $("#audDateTier").classList.remove("hidden");
  $("#audShowOrHallLbl").textContent = "Showtime & Hall (Click to inspect live seats)";

  const countsByVenue = new Map();
  movieShows.forEach(s => countsByVenue.set(s.venueId, (countsByVenue.get(s.venueId) || 0) + 1));

  // Order venues with user priority branches first
  const prefOrder = cfg.branches || [];
  const showingVenues = catalog.venues
    .filter(v => countsByVenue.has(v.id))
    .sort((a, b) => {
      const ia = prefOrder.indexOf(a.shortCode), ib = prefOrder.indexOf(b.shortCode);
      return (ia === -1 ? 99 : ia) - (ib === -1 ? 99 : ib);
    });

  if (!audBranchId || !countsByVenue.has(audBranchId)) {
    audBranchId = showingVenues[0]?.id;
  }

  $("#audTheatrePills").innerHTML = showingVenues.map(v => `
    <button type="button" class="pick-pill ${v.id === audBranchId ? "on" : ""}" data-vid="${v.id}">
      <span class="code">${esc(v.shortCode)}</span>
      <span>${esc(v.name.split(",")[0])}</span>
      <span class="cnt">${countsByVenue.get(v.id)}</span>
    </button>`).join("");

  $$("#audTheatrePills .pick-pill").forEach(btn => {
    btn.onclick = () => { audBranchId = btn.dataset.vid; audDate = null; audShowId = null; loadDefaultAuditorium(); };
  });

  // Dates for selected branch
  const branchShows = movieShows.filter(s => s.venueId === audBranchId);
  const dates = [...new Set(branchShows.map(s => s.date))].sort();
  if (!audDate || !dates.includes(audDate)) audDate = dates[0];

  $("#audDatePills").innerHTML = dates.map(d => {
    const dt = new Date(d + "T00:00:00");
    const lbl = isNaN(dt) ? d : dt.toLocaleDateString("en-US", { weekday: "short", month: "short", day: "numeric" });
    return `<button type="button" class="pick-pill ${d === audDate ? "on" : ""}" data-date="${d}">${lbl}</button>`;
  }).join("");
  $$("#audDatePills .pick-pill").forEach(btn => {
    btn.onclick = () => { audDate = btn.dataset.date; audShowId = null; loadDefaultAuditorium(); };
  });

  // Shows for selected branch + date
  const dayShows = branchShows.filter(s => s.date === audDate).sort((a, b) => a.time.localeCompare(b.time));
  if (!audShowId || !dayShows.some(s => s.id === audShowId)) audShowId = dayShows[0]?.id;

  $("#audShowOrHallPills").innerHTML = dayShows.map(s => {
    const prices = [...new Set((s.pricing || []).map(p => "৳" + p.priceBdt))].join("/");
    return `<button type="button" class="show-pill ${s.id === audShowId ? "on" : ""}" data-sid="${s.id}">
      <div class="show-pill-time">${fmt12h(s.time)} <span class="pill-badge cyan" style="padding:1px 6px; font-size:10px">${esc(s.format)}</span></div>
      <div class="show-pill-meta">${esc(s.hallName)} · ${prices} · ${s.availableSeats} free</div>
    </button>`;
  }).join("");
  $$("#audShowOrHallPills .show-pill").forEach(btn => {
    btn.onclick = () => { audShowId = btn.dataset.sid; loadDefaultAuditorium(); };
  });

  if (audShowId) fetchLiveShowSeatMap(audShowId);
}

function renderPreSaleAuditoriumPickers(m) {
  $("#theatrePickerLbl").textContent = (m && m.showCount > 0)
    ? `Physical Hall Layout Preview (${m.title} also has live showtimes)`
    : `${m.title} is coming soon. Inspect any Star Cineplex hall layout below`;
  $("#audDateTier").classList.add("hidden");
  $("#audShowOrHallLbl").textContent = "Auditorium / Hall (Real Star Cineplex physical layouts from API)";

  const prefOrder = cfg.branches || [];
  const allVenues = getOrderedVenues().filter(v => cfg.outsideDhaka || v.isDhaka || prefOrder.includes(v.shortCode) || v.id === audBranchId);
  if (!audBranchId || !allVenues.some(v => v.id === audBranchId)) {
    audBranchId = allVenues[0]?.id;
  }

  $("#audTheatrePills").innerHTML = allVenues.map(v => {
    const idx = prefOrder.indexOf(v.shortCode);
    const badge = idx >= 0 ? `#${idx + 1}` : v.shortCode;
    return `<button type="button" class="pick-pill ${v.id === audBranchId ? "on" : ""}" data-vid="${v.id}">
      <span class="code">${esc(badge)}</span>
      <span>${esc(v.name.split(",")[0])}</span>
    </button>`;
  }).join("");
  $$("#audTheatrePills .pick-pill").forEach(btn => {
    btn.onclick = () => { audBranchId = btn.dataset.vid; audHallId = null; loadDefaultAuditorium(); };
  });

  const v = catalog.venues.find(x => x.id === audBranchId) || allVenues[0];
  const halls = (v && v.halls) || [];
  if (!audHallId || !halls.some(h => h.id === audHallId)) audHallId = halls[0]?.id;

  $("#audShowOrHallPills").innerHTML = halls.map(h => `
    <button type="button" class="show-pill ${h.id === audHallId ? "on" : ""}" data-hid="${h.id}">
      <div class="show-pill-time">${esc(h.name)} <span class="pill-badge" style="padding:1px 6px; font-size:10px">${esc(h.tier)}</span></div>
      <div class="show-pill-meta">${h.capacity || "?"} seats · Physical layout</div>
    </button>`).join("");
  $$("#audShowOrHallPills .show-pill").forEach(btn => {
    btn.onclick = () => { audHallId = btn.dataset.hid; loadDefaultAuditorium(); };
  });

  if (audHallId) fetchPhysicalHallSeatMap(audHallId, m.slug);
}

async function fetchLiveShowSeatMap(showId) {
  audShowId = showId;
  $("#seatGridWrap").innerHTML = `<div style="padding:32px; color:var(--muted); text-align:center">Loading live Star Cineplex seats...</div>`;
  const resp = await fetch(`/api/show-seats?showId=${encodeURIComponent(showId)}`);
  const data = await resp.json();
  if (data.error) { $("#seatGridWrap").innerHTML = `<div style="padding:28px; color:var(--coral)">${esc(data.error)}</div>`; return; }
  activeSeatMap = data.seatMap;
  activeBotPick = data.botPick;
  renderSeatMap(activeSeatMap, activeBotPick);
}

async function fetchPhysicalHallSeatMap(hallId, movieSlug) {
  audHallId = hallId;
  $("#seatGridWrap").innerHTML = `<div style="padding:32px; color:var(--muted); text-align:center">Loading physical Star Cineplex hall layout...</div>`;
  const resp = await fetch(`/api/hall-seats?hallId=${encodeURIComponent(hallId)}&movieSlug=${encodeURIComponent(movieSlug || cfg.movieSlug || "")}`);
  const data = await resp.json();
  if (data.error) { $("#seatGridWrap").innerHTML = `<div style="padding:28px; color:var(--coral)">${esc(data.error)}</div>`; return; }
  activeSeatMap = data.seatMap;
  activeBotPick = data.botPick;
  renderSeatMap(activeSeatMap, activeBotPick);
}

$("#refreshSeatMapBtn").onclick = () => loadDefaultAuditorium();

function renderSeatMap(smap, botPick) {
  const sh = smap.show;
  const hp = smap.holdPolicy || {};
  const isPre = !!smap.isPreSaleLayout;

  const mCur = currentMovie();
  const isUpcomingFilm = !(mCur && mCur.showCount > 0);
  $("#mapShowTitle").textContent = isPre
    ? `${smap.venue.name}, ${smap.hall.name} (${smap.hall.tier} · Hall Layout)`
    : `${smap.movie.title} (${sh.format}) at ${smap.venue.name}`;

  $("#mapShowMeta").textContent = isPre
    ? (isUpcomingFilm
        ? `${smap.movie.title} opens closer to ${sh.date || "release"} · Real hall layout & rates · Click seats to pin for auto-watch`
        : `Physical layout for ${smap.hall.name} (${smap.hall.capacity || sh.totalSeats} seats) · Click seats to pin for auto-watch`)
    : `${smap.hall.name} [${smap.hall.tier}] · ${sh.date} ${fmt12h(sh.time)} · ${sh.availableSeats}/${sh.totalSeats} seats free · Hold ${sh.holdDurationMinutes || 2}m`;

  $("#mapBotVerdict").innerHTML = botPick && botPick.matched
    ? `<span class="pill-badge emerald">${isPre ? "Preview Pick" : "Best Pick"}: ${botPick.seatIds.join(", ")} · ৳${botPick.totalBdt}</span>`
    : `<span class="pill-badge gold">${esc(botPick?.reason || "Inspect seats")}</span>`;

  const priceBadges = (sh.pricing || []).map(p =>
    `<span class="leg"><span class="leg-swatch" style="border-color:var(--primary)"></span>${esc(p.categoryLabel)} ৳${p.priceBdt}</span>`
  ).join("");
  $("#seatLegend").innerHTML =
    `<span class="leg"><span class="leg-swatch"></span>Available</span>` +
    `<span class="leg"><span class="leg-swatch" style="background:#059669; border-color:#047857"></span>${isPre ? "Rule Preview" : "Recommended"}</span>` +
    `<span class="leg"><span class="leg-swatch" style="background:linear-gradient(135deg,#934BB0,#7F3E98); border-color:#4E1B63"></span>Primary</span>` +
    `<span class="leg"><span class="leg-swatch" style="background:#0284C7; border-color:#0369A1"></span>Backup 1</span>` +
    `<span class="leg"><span class="leg-swatch" style="background:#D97706; border-color:#B45309"></span>Backup 2</span>` +
    (isPre ? "" : `<span class="leg"><span class="leg-swatch" style="background:repeating-linear-gradient(135deg,#E5E7EB,#E5E7EB 3px,#F3F4F6 3px,#F3F4F6 6px); border-color:#CBD5E1"></span>Sold</span>`) +
    priceBadges;

  const botSet = new Set((botPick && botPick.seatIds) || []);
  const pinsSet = new Set(cfg.pinnedSeatIds || []);
  const bSets = cfg.backupSeatSets || [[], []];
  const b1Set = new Set(bSets[0] || []);
  const b2Set = new Set(bSets[1] || []);
  const activeCls = activePinSlot === 0 ? "pinned" : (activePinSlot === 1 ? "backup1" : "backup2");
  const cols = smap.displayColumns || [];
  const aisleAfter = new Set(smap.aisleAfterColumns || []);
  const sw = cols.length >= 26 ? 24 : cols.length >= 21 ? 27 : 31;
  const shPx = Math.round(sw * 0.9);
  const sg = cols.length >= 24 ? 4 : 5;
  const sf = cols.length >= 24 ? 9 : 10;
  const aw = cols.length >= 24 ? 14 : 20;

  let html = `<div class="seat-canvas" style="--sw:${sw}px; --sh:${shPx}px; --sg:${sg}px; --sf:${sf}px; --aw:${aw}px">`;
  let lastSec = null;
  for (const row of smap.rows) {
    if (row.sectionName && row.sectionName !== lastSec) {
      lastSec = row.sectionName;
      const pMatch = (row.seats[0]?.priceBdt) ? `৳${row.seats[0].priceBdt}` : "";
      html += `<div class="tier-divider"><span>${esc(row.sectionName)}</span><span style="color:var(--gold)">${pMatch}</span></div>`;
    }
    const byCol = new Map();
    row.seats.forEach(s => byCol.set(s.column, s));

    html += `<div class="s-row"><span class="s-rlbl">${esc(row.rowLabel)}</span>`;
    for (let i = 0; i < cols.length; i++) {
      const c = cols[i];
      const st = byCol.get(c);
      if (st) {
        const cls = ["seat", `cat-${st.category}`];
        if (!st.selectable) cls.push(st.onlineLocked ? "counter-only" : st.status);
        else if (manualClickedSeats.has(st.seatId)) cls.push(activeCls);
        else if (pinsSet.has(st.seatId)) cls.push("pinned");
        else if (b1Set.has(st.seatId)) cls.push("backup1");
        else if (b2Set.has(st.seatId)) cls.push("backup2");
        else if (botSet.has(st.seatId)) cls.push("bot-pick");
        const tip = `${st.label} · ${st.categoryLabel} · ৳${st.priceBdt}` +
          (isPre ? " · pre-sale layout" : ` · ${st.onlineLocked ? "Counter Only" : st.status}`) +
          (st.couplePartner ? ` · Couple w/ ${st.couplePartner}` : "") + (st.wheelchair ? " · Wheelchair" : "");
        const wStyle = st.width > 1 ? ` style="width:${st.width * sw + (st.width - 1) * sg}px"` : "";
        html += `<button type="button" class="${cls.join(" ")}"${wStyle} data-sid="${esc(st.seatId)}" data-tip="${esc(tip)}" ${!st.selectable ? "disabled" : ""}>${esc(st.label)}${st.wheelchair ? "♿" : ""}</button>`;
        if (st.width > 1) i += (st.width - 1);
      } else {
        html += `<span class="s-gap"></span>`;
      }
      if (aisleAfter.has(c)) html += `<span class="s-aisle"></span>`;
    }
    html += `<span class="s-rlbl">${esc(row.rowLabel)}</span></div>`;
  }
  html += `</div>`;
  $("#seatGridWrap").innerHTML = html;
  $("#seatFooterBar").style.display = "flex";

  // Toggle live show buttons cleanly (only shown when showId exists!)
  $("#chromePracticeBtn").classList.toggle("hidden", isPre);
  $("#chromeAutoBookBtn").classList.toggle("hidden", isPre);
  $("#officialLinkBtn").classList.toggle("hidden", isPre);
  if (!isPre && sh.id) $("#officialLinkBtn").href = `https://starcineplex.com/shows/${sh.id}/seats`;

  $$("#seatGridWrap .seat").forEach(btn => {
    btn.onmouseenter = () => { $("#seatHoverInfo").textContent = btn.dataset.tip; };
    btn.onclick = () => {
      const sid = btn.dataset.sid;
      if (manualClickedSeats.has(sid)) manualClickedSeats.delete(sid);
      else manualClickedSeats.add(sid);
      renderSeatMap(activeSeatMap, activeBotPick);
    };
  });
  updateManualSeatSummary();
}

function getSlotSeats(slot) {
  if (slot === 0) return cfg.pinnedSeatIds || [];
  const bs = cfg.backupSeatSets || [[], []];
  return bs[slot - 1] || [];
}

function setSlotSeats(slot, arr) {
  if (slot === 0) cfg.pinnedSeatIds = arr;
  else {
    if (!Array.isArray(cfg.backupSeatSets)) cfg.backupSeatSets = [[], []];
    while (cfg.backupSeatSets.length < 2) cfg.backupSeatSets.push([]);
    cfg.backupSeatSets[slot - 1] = arr;
  }
}

function updateManualSeatSummary() {
  if (!activeSeatMap) return;
  const all = new Map();
  activeSeatMap.rows.forEach(r => r.seats.forEach(s => all.set(s.seatId, s)));
  const clicked = [...manualClickedSeats];
  const slotNames = ["Primary", "Backup 1", "Backup 2"];
  const curName = slotNames[activePinSlot] || "Primary";
  const curSaved = getSlotSeats(activePinSlot);
  const anySaved = (cfg.pinnedSeatIds || []).length + ((cfg.backupSeatSets?.[0]) || []).length + ((cfg.backupSeatSets?.[1]) || []).length;

  $$("#pinSlotSeg .seg-btn").forEach(b => b.classList.toggle("on", Number(b.dataset.slot) === activePinSlot));
  $("#pinSelectedBtn").textContent = `Pin to ${curName}`;
  $("#clearMapPinsBtn").classList.toggle("hidden", clicked.length === 0 && curSaved.length === 0 && anySaved === 0);

  if (clicked.length > 0) {
    const total = clicked.reduce((acc, id) => acc + (all.get(id)?.priceBdt || 0), 0);
    $("#manualSelSummary").textContent = `${curName} draft (${clicked.length}): ${clicked.join(", ")} · Total ৳${total}`;
  } else if (curSaved.length > 0) {
    $("#manualSelSummary").textContent = `${curName} saved (${curSaved.length}): ${curSaved.join(", ")}`;
  } else if (activeBotPick && activeBotPick.matched) {
    const lbl = activeSeatMap.isPreSaleLayout ? "Rule Preview" : "Recommended";
    $("#manualSelSummary").textContent = `${lbl} (${activeBotPick.seatIds.length}): ${activeBotPick.seatIds.join(", ")} · Total ৳${activeBotPick.totalBdt}`;
  } else {
    $("#manualSelSummary").textContent = `Click seats above to assign ${curName} seats.`;
  }
}

$$("#pinSlotSeg .seg-btn").forEach(btn => {
  btn.onclick = () => {
    activePinSlot = Number(btn.dataset.slot);
    manualClickedSeats = new Set(getSlotSeats(activePinSlot));
    if (activeSeatMap) renderSeatMap(activeSeatMap, activeBotPick);
  };
});

$("#clearMapPinsBtn").onclick = async () => {
  manualClickedSeats.clear();
  if (getSlotSeats(activePinSlot).length > 0) {
    setSlotSeats(activePinSlot, []);
    syncFormFromCfg();
    await saveConfig();
  }
  if (activeSeatMap) renderSeatMap(activeSeatMap, activeBotPick);
};

$("#pinSelectedBtn").onclick = async () => {
  const chosen = [...manualClickedSeats];
  if (!chosen.length) { alert("Click one or more open seats on the auditorium map first."); return; }
  setSlotSeats(activePinSlot, chosen);
  syncFormFromCfg();
  await saveConfig();
  if (activeSeatMap) renderSeatMap(activeSeatMap, activeBotPick);
};

function getTargetSeatsForChrome() {
  if (manualClickedSeats.size > 0) return [...manualClickedSeats];
  if (activeBotPick && activeBotPick.matched) return activeBotPick.seatIds;
  return [];
}

$("#chromePracticeBtn").onclick = () => {
  if (!activeSeatMap || activeSeatMap.isPreSaleLayout) return;
  const sids = getTargetSeatsForChrome();
  if (!sids.length) { alert("Select seats on the map first."); return; }
  fetch("/api/book-now", {
    method:"POST", headers:{"Content-Type":"application/json"},
    body: JSON.stringify({showId: activeSeatMap.show.id, seatIds: sids, mode:"practice"})
  });
};

$("#chromeAutoBookBtn").onclick = () => {
  if (!activeSeatMap || activeSeatMap.isPreSaleLayout) return;
  const sids = getTargetSeatsForChrome();
  if (!sids.length) { alert("Select seats on the map first."); return; }
  fetch("/api/book-now", {
    method:"POST", headers:{"Content-Type":"application/json"},
    body: JSON.stringify({showId: activeSeatMap.show.id, seatIds: sids, mode:"auto"})
  });
};

// ==========================================
// RULES & CONFIGURATION RENDERING
// ==========================================
function getOrderedVenues() {
  const map = new Map(catalog.venues.map(v => [v.shortCode, v]));
  const ordered = [];
  (cfg.branches || []).forEach(c => { if (map.has(c)) ordered.push(map.get(c)); });
  catalog.venues.forEach(v => { if (!(cfg.branches || []).includes(v.shortCode)) ordered.push(v); });
  return ordered;
}

function renderBranches() {
  const selected = cfg.branches || [];
  const list = getOrderedVenues().filter(v => cfg.outsideDhaka || v.isDhaka || selected.includes(v.shortCode));
  $("#branchList").innerHTML = list.map(v => {
    const idx = selected.indexOf(v.shortCode);
    const on = idx >= 0;
    const tiers = [...new Set((v.halls || []).map(h => h.tier))].join(" · ");
    const hours = v.houseHours?.weekdayOpen ? ` · ${v.houseHours.weekdayOpen} to ${v.houseHours.weekdayClose}` : "";
    const hCnt = (v.halls || []).length;
    return `<div class="theatre-card ${on ? "on" : ""}">
      <input type="checkbox" class="theatre-toggle" data-code="${v.shortCode}" ${on ? "checked" : ""} />
      <span class="rank-tag">${on ? "#" + (idx + 1) : "Off"}</span>
      <div style="flex:1; min-width:0">
        <div style="font-weight:700; font-size:13.5px">${esc(v.name)} <span class="pill-badge mono" style="padding:1px 6px; font-size:10.5px; margin-left:4px">${v.shortCode}</span></div>
        <div class="theatre-meta">${hCnt} screen${hCnt === 1 ? "" : "s"} · ${tiers} · ${v.cityName}${hours}</div>
      </div>
      <div class="reorder-btns">
        <button class="ico-btn" data-up="${v.shortCode}" ${!on || idx === 0 ? "disabled" : ""} title="Move higher">↑</button>
        <button class="ico-btn" data-dn="${v.shortCode}" ${!on || idx === selected.length - 1 ? "disabled" : ""} title="Move lower">↓</button>
      </div>
    </div>`;
  }).join("");

  $$("#branchList .theatre-toggle").forEach(cb => {
    cb.onchange = () => {
      const code = cb.dataset.code;
      const s = new Set(cfg.branches || []);
      if (cb.checked) s.add(code); else s.delete(code);
      cfg.branches = [...s];
      renderBranches(); updateSummary(); saveConfig().then(() => loadDefaultAuditorium());
    };
  });
  $$("#branchList [data-up]").forEach(btn => {
    btn.onclick = () => moveBranch(btn.dataset.up, -1);
  });
  $$("#branchList [data-dn]").forEach(btn => {
    btn.onclick = () => moveBranch(btn.dataset.dn, 1);
  });
}

function moveBranch(code, dir) {
  const arr = [...(cfg.branches || [])];
  const i = arr.indexOf(code);
  const j = i + dir;
  if (i < 0 || j < 0 || j >= arr.length) return;
  [arr[i], arr[j]] = [arr[j], arr[i]];
  cfg.branches = arr;
  renderBranches(); updateSummary(); saveConfig().then(() => loadDefaultAuditorium());
}

function renderSeatCountChips() {
  const cur = Number(cfg.seats || 6);
  $("#seatInput").value = cur;
  $("#seatQuickChips").innerHTML = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(n =>
    `<button type="button" class="chip ${cur === n ? "on" : ""}" data-n="${n}">${n}</button>`
  ).join("");
  $$("#seatQuickChips .chip").forEach(btn => {
    btn.onclick = () => {
      cfg.seats = Number(btn.dataset.n);
      renderSeatCountChips(); updateSummary(); saveConfig().then(() => loadDefaultAuditorium());
    };
  });
}

function renderPriceMode() {
  $$("#priceModeSeg .seg-btn").forEach(b => b.classList.toggle("on", b.dataset.pm === priceMode));
  $("#priceCapWrap").classList.toggle("hidden", priceMode !== "cap");
  $("#priceExactWrap").classList.toggle("hidden", priceMode !== "exact");
}

function getMovieOrCatalogPrices() {
  const m = currentMovie();
  const movieShows = m ? catalog.shows.filter(s => s.movieId === m.id) : [];
  if (movieShows.length > 0) {
    const s = new Set();
    movieShows.forEach(sh => (sh.pricing || []).forEach(p => s.add(p.priceBdt)));
    return [...s].sort((a, b) => a - b);
  }
  return catalog.availablePrices || [];
}

function renderPriceControls() {
  const realPrices = getMovieOrCatalogPrices();
  const curMax = cfg.maxPrice ? Number(cfg.maxPrice) : null;
  $("#priceCapWrap").innerHTML = realPrices.map(p =>
    `<button type="button" class="chip ${priceMode === "cap" && curMax === p ? "on" : ""}" data-cap="${p}">Max ৳${p}</button>`
  ).join("");
  $$("#priceCapWrap .chip").forEach(btn => {
    btn.onclick = () => {
      priceMode = "cap"; cfg.exactPrices = []; cfg.minPrice = null; cfg.maxPrice = Number(btn.dataset.cap);
      renderPriceMode(); renderPriceControls(); updateSummary(); saveConfig();
    };
  });

  const exactSet = new Set(cfg.exactPrices || []);
  $("#priceExactWrap").innerHTML = realPrices.map(p =>
    `<button type="button" class="chip ${exactSet.has(p) ? "on" : ""}" data-p="${p}">৳${p}</button>`
  ).join("");
  $$("#priceExactWrap .chip").forEach(btn => {
    btn.onclick = () => {
      const val = Number(btn.dataset.p);
      const s = new Set(cfg.exactPrices || []);
      if (s.has(val)) s.delete(val); else s.add(val);
      cfg.exactPrices = [...s].sort((a, b) => a - b);
      priceMode = cfg.exactPrices.length ? "exact" : "any";
      if (priceMode === "exact") { cfg.minPrice = null; cfg.maxPrice = null; }
      renderPriceMode(); renderPriceControls(); updateSummary(); saveConfig();
    };
  });
}

function renderCategoryChips() {
  const allowed = new Set(cfg.allowedCategories || []);
  const cats = catalog.categories || [];
  $("#categoryChips").innerHTML = cats.map(c =>
    `<button type="button" class="chip ${allowed.has(c) ? "on" : ""}" data-c="${c}">${CAT_LABELS[c] || c}</button>`
  ).join("");
  $$("#categoryChips .chip").forEach(btn => {
    btn.onclick = () => {
      const s = new Set(cfg.allowedCategories || []);
      if (s.has(btn.dataset.c)) s.delete(btn.dataset.c); else s.add(btn.dataset.c);
      cfg.allowedCategories = [...s];
      renderCategoryChips(); updateSummary(); saveConfig();
    };
  });
}

function renderRowBar() {
  const pref = new Set(cfg.prefRows || []);
  const pins = cfg.pinnedSeatIds || [];
  const b1 = (cfg.backupSeatSets && cfg.backupSeatSets[0]) || [];
  const b2 = (cfg.backupSeatSets && cfg.backupSeatSets[1]) || [];
  $("#rowBar").innerHTML = `<span class="mini-screen">Screen</span>` +
    ALL_ROWS.map(r => `<button type="button" class="mini-row ${pref.has(r) ? "on" : ""}" data-r="${r}">${r}</button>`).join("");
  $$("#rowBar .mini-row").forEach(btn => {
    btn.onclick = () => {
      const s = new Set(cfg.prefRows || []);
      if (s.has(btn.dataset.r)) s.delete(btn.dataset.r); else s.add(btn.dataset.r);
      cfg.prefRows = [...s];
      renderRowBar(); updateSummary(); saveConfig();
    };
  });
  const tags = [];
  if (pins.length) tags.push(`<span class="pill-badge gold">Primary: ${pins.join(", ")}</span>`);
  if (b1.length) tags.push(`<span class="pill-badge cyan">Backup 1: ${b1.join(", ")}</span>`);
  if (b2.length) tags.push(`<span class="pill-badge" style="color:#B45309; background:#FFFBEB; border-color:rgba(217,119,6,.36)">Backup 2: ${b2.join(", ")}</span>`);
  if (tags.length) tags.push(`<button class="btn btn-sm" id="clearPinsInlineBtn">Clear All Pins</button>`);
  $("#pinnedBar").innerHTML = tags.length
    ? tags.join(" ")
    : `<span style="font-size:12px; color:var(--muted)">Use Primary / Backup 1 / Backup 2 in the map above to pin seat sets</span>`;
  const clr = $("#clearPinsInlineBtn");
  if (clr) clr.onclick = () => { cfg.pinnedSeatIds = []; cfg.backupSeatSets = [[], []]; manualClickedSeats.clear(); renderRowBar(); updateSummary(); saveConfig(); if (activeSeatMap) renderSeatMap(activeSeatMap, activeBotPick); };
}

function renderDateChips() {
  const curDates = new Set(cfg.dates || []);
  const m = currentMovie();
  const rel = m ? (m.localReleaseDate || m.releaseDate) : null;
  const horizonDates = [...new Set(catalog.shows.map(s => s.date))].sort();
  if (rel && !horizonDates.includes(rel) && m.showCount === 0) horizonDates.push(rel);

  $("#dateChips").innerHTML =
    `<button type="button" class="chip ${curDates.size === 0 ? "on" : ""}" data-d="ANY">Any Open Date</button>` +
    horizonDates.map(d => {
      const dt = new Date(d + "T00:00:00");
      const lbl = isNaN(dt) ? d : dt.toLocaleDateString("en-US", { month: "short", day: "numeric" });
      const tag = d === rel && m?.showCount === 0 ? " · Drop" : "";
      return `<button type="button" class="chip ${curDates.has(d) ? "on" : ""}" data-d="${d}">${lbl}${tag}</button>`;
    }).join("");

  $$("#dateChips .chip").forEach(btn => {
    btn.onclick = () => {
      if (btn.dataset.d === "ANY") cfg.dates = [];
      else {
        const s = new Set(cfg.dates || []);
        if (s.has(btn.dataset.d)) s.delete(btn.dataset.d); else s.add(btn.dataset.d);
        cfg.dates = [...s].sort();
      }
      renderDateChips(); updateSummary(); saveConfig();
    };
  });
}

function renderWindowPills() {
  const cur = `${cfg.timeStart || "14:00"}-${cfg.timeEnd || "23:00"}`;
  const presets = ["09:00-23:59", "14:00-23:00", "17:30-23:30"];
  const hit = presets.includes(cur) ? cur : "CUSTOM";
  $$("#windowSeg .seg-btn").forEach(b => b.classList.toggle("on", b.dataset.w === hit));
  $("#timeStart").value = cfg.timeStart || "14:00";
  $("#timeEnd").value = cfg.timeEnd || "23:00";
}

function renderFormatAndCheckout() {
  const fmt = (cfg.formatPref || "3D_FIRST").toUpperCase();
  $$("#formatSeg .seg-btn").forEach(b => b.classList.toggle("on", b.dataset.f === fmt));

  const opts = [
    { key: "BKASH", label: "bKash (Auto Page)" },
    { key: "BANGLA_QR", label: "Bangla QR" },
    { key: "SSLCOMMERZ", label: "Cards & All" },
  ];

  const curPay = (cfg.checkoutPref || "BKASH").toUpperCase();
  $("#checkoutSeg").innerHTML = opts.map(o =>
    `<button type="button" class="seg-btn ${curPay === o.key ? "on" : ""}" data-p="${o.key}">${esc(o.label)}</button>`
  ).join("");
  $$("#checkoutSeg .seg-btn").forEach(b => {
    b.onclick = () => { cfg.checkoutPref = b.dataset.p; renderFormatAndCheckout(); updateSummary(); saveConfig(); };
  });

  $("#guestCheckoutNote").textContent = catalog.guestCheckoutEnabled ? "" : "· Sign in once inside App to hold & pay";
  const ps = String(cfg.pollSec || 10);
  $$("#pollSeg .seg-btn").forEach(b => b.classList.toggle("on", b.dataset.s === ps));
}

function syncFormFromCfg() {
  inferPriceMode();
  renderHero();
  renderBranches();
  renderSeatCountChips();
  renderPriceMode();
  renderPriceControls();
  renderCategoryChips();
  renderRowBar();
  renderDateChips();
  renderWindowPills();
  renderFormatAndCheckout();

  $("#outsideDhaka").checked = !!cfg.outsideDhaka;
  $("#requireAdjacent").checked = cfg.requireAdjacent !== false;
  $("#noVip").checked = !!cfg.noVip;
  $("#noSemi").checked = !!cfg.noSemi;
  $("#noAtmos").checked = !!cfg.noAtmos;
  $("#comfortOnly").checked = cfg.comfortOnly !== false;
  $("#rowFallback").checked = cfg.rowFallback !== false;
  $("#anywhereFallback").checked = cfg.anywhereTogetherFallback !== false;
  $("#soundAlert").checked = cfg.soundAlert !== false;
  $("#autoStart").checked = !!cfg.autoStart;
  $("#modePractice").classList.toggle("on", cfg.mode === "practice");
  $("#modeAuto").classList.toggle("on", cfg.mode !== "practice");
  updateSummary();
}

function updateSummary() {
  const m = currentMovie();
  $("#sumMovieTitle").textContent = m ? m.title : (cfg.movieSlug || "Selected Movie");
  if (m) {
    const st = m.showCount > 0 ? `${m.showCount} live shows` : "Coming Soon";
    $("#sumMovieMeta").textContent = `${st} · ${(m.formats || []).join("/")} · Release ${m.localReleaseDate || m.releaseDate || "TBA"}`;
  }

  const br = (cfg.branches || []).map((c, i) => `#${i + 1} ${c}`).join(" → ");
  $("#sumBranches").textContent = br || "None selected";

  const exact = cfg.exactPrices && cfg.exactPrices.length ? `Exact ৳${cfg.exactPrices.join("/৳")}`
    : cfg.maxPrice ? `Max ৳${cfg.maxPrice}` : "Any price";
  const rowsLbl = (cfg.prefRows || []).length ? `Rows ${cfg.prefRows.join(", ")}` : "Any row";
  const bCnt = ((cfg.backupSeatSets?.[0] || []).length > 0 ? 1 : 0) + ((cfg.backupSeatSets?.[1] || []).length > 0 ? 1 : 0);
  const pinHint = (cfg.pinnedSeatIds || []).length ? ` · ${(cfg.pinnedSeatIds || []).length} pinned${bCnt ? ` + ${bCnt} backup` : ""}` : (bCnt ? ` · ${bCnt} backup set${bCnt > 1 ? "s" : ""}` : "");
  $("#sumSeatsCap").textContent = `${cfg.seats || 6} ${cfg.requireAdjacent ? "together" : "seats"} · ${rowsLbl} · ${exact}${pinHint}`;

  const dStr = (cfg.dates || []).length ? cfg.dates.join(", ") : "Any date";
  $("#sumWhen").textContent = `${dStr} · ${fmt12h(cfg.timeStart || "14:00")} to ${fmt12h(cfg.timeEnd || "23:00")}`;

  const fmtLabel = {"3D_FIRST":"3D first","ANY":"Any fmt","2D":"2D only","3D":"3D only"}[cfg.formatPref] || "3D first";
  const payLabel = { BKASH: "bKash (Auto Page)", BANGLA_QR: "Bangla QR", SSLCOMMERZ: "Cards & All" }[(cfg.checkoutPref || "BKASH").toUpperCase()] || "bKash (Auto Page)";
  $("#sumPay").textContent = `${fmtLabel} · ${payLabel}`;

  const arm = $("#armBtn");
  if (cfg.armed) {
    arm.textContent = "Pause Priority Watch (Active)";
    arm.className = "btn btn-danger btn-lg";
  } else {
    arm.textContent = cfg.mode === "practice" ? "Start Watching (Preview Only)" : "Activate Priority Watch";
    arm.className = "btn btn-gold btn-lg";
  }
}

async function saveConfig() {
  const r = await fetch("/api/config", {
    method: "POST", headers: {"Content-Type":"application/json"},
    body: JSON.stringify(cfg)
  });
  return r.json();
}

// Event bindings
$("#outsideDhaka").onchange = e => { cfg.outsideDhaka = e.target.checked; renderBranches(); saveConfig(); };
$("#seatMinus").onclick = () => { cfg.seats = Math.max(1, Number(cfg.seats || 1) - 1); renderSeatCountChips(); updateSummary(); saveConfig(); };
$("#seatPlus").onclick = () => { cfg.seats = Math.min(10, Number(cfg.seats || 1) + 1); renderSeatCountChips(); updateSummary(); saveConfig(); };
$("#seatInput").oninput = e => { cfg.seats = Math.min(10, Math.max(1, Number(e.target.value || 1))); renderSeatCountChips(); updateSummary(); saveConfig(); };
$("#requireAdjacent").onchange = e => { cfg.requireAdjacent = e.target.checked; updateSummary(); saveConfig(); };

$$("#priceModeSeg .seg-btn").forEach(btn => btn.onclick = () => {
  priceMode = btn.dataset.pm;
  if (priceMode === "any") { cfg.minPrice = null; cfg.maxPrice = null; cfg.exactPrices = []; }
  else if (priceMode === "cap") { cfg.exactPrices = []; if (!cfg.maxPrice) cfg.maxPrice = 650; }
  else if (priceMode === "exact") { cfg.minPrice = null; cfg.maxPrice = null; }
  renderPriceMode(); renderPriceControls(); updateSummary(); saveConfig();
});

$("#noVip").onchange = e => { cfg.noVip = e.target.checked; updateSummary(); saveConfig(); };
$("#noSemi").onchange = e => { cfg.noSemi = e.target.checked; updateSummary(); saveConfig(); };
$("#noAtmos").onchange = e => { cfg.noAtmos = e.target.checked; updateSummary(); saveConfig(); };
$("#comfortOnly").onchange = e => { cfg.comfortOnly = e.target.checked; updateSummary(); saveConfig(); };
$("#rowFallback").onchange = e => { cfg.rowFallback = e.target.checked; updateSummary(); saveConfig(); };
$("#anywhereFallback").onchange = e => { cfg.anywhereTogetherFallback = e.target.checked; updateSummary(); saveConfig(); };
$("#comfortRowsBtn").onclick = () => { cfg.prefRows = [...COMFORT_ROWS]; renderRowBar(); updateSummary(); saveConfig(); };
$("#clearRowsBtn").onclick = () => { cfg.prefRows = []; renderRowBar(); updateSummary(); saveConfig(); };

$("#addDateBtn").onclick = () => {
  const d = $("#customDateInput").value;
  if (d) {
    const s = new Set(cfg.dates || []); s.add(d);
    cfg.dates = [...s].sort();
    renderDateChips(); updateSummary(); saveConfig();
  }
};
$$("#windowSeg .seg-btn").forEach(btn => btn.onclick = () => {
  const v = btn.dataset.w;
  if (v !== "CUSTOM") {
    const [a, b] = v.split("-");
    cfg.timeStart = a; cfg.timeEnd = b;
  }
  renderWindowPills(); updateSummary(); saveConfig();
});
$("#timeStart").onchange = e => { cfg.timeStart = e.target.value; renderWindowPills(); updateSummary(); saveConfig(); };
$("#timeEnd").onchange = e => { cfg.timeEnd = e.target.value; renderWindowPills(); updateSummary(); saveConfig(); };
$$("#formatSeg .seg-btn").forEach(btn => btn.onclick = () => {
  cfg.formatPref = btn.dataset.f; renderFormatAndCheckout(); updateSummary(); saveConfig();
});
$$("#pollSeg .seg-btn").forEach(btn => btn.onclick = () => {
  cfg.pollSec = Number(btn.dataset.s); renderFormatAndCheckout(); saveConfig();
});
$("#soundAlert").onchange = e => { cfg.soundAlert = e.target.checked; saveConfig(); };
$("#autoStart").onchange = e => { cfg.autoStart = e.target.checked; saveConfig(); };
$("#testSoundBtn").onclick = playChime;
$("#modePractice").onclick = () => { cfg.mode = "practice"; syncFormFromCfg(); saveConfig(); };
$("#modeAuto").onclick = () => { cfg.mode = "auto"; syncFormFromCfg(); saveConfig(); };
$("#updateMoviesBtn").onclick = () => loadCatalog(true);
$("#refreshBtn").onclick = () => { loadCatalog(true); fetch("/api/check-auth", {method:"POST", body:"{}"}).then(() => pollStatus()); };
$("#reloadBtn").onclick = () => location.reload();
$("#authBadge").onclick = () => fetch("/api/open-login", {method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify({url:"https://starcineplex.com/login"})});

$("#armBtn").onclick = async () => {
  cfg.armed = !cfg.armed;
  updateSummary();
  await saveConfig();
  pollStatus();
};

$("#liveCheckBtn").onclick = async () => {
  $("#liveCheckBtn").textContent = "Checking Star Cineplex...";
  try {
    const resp = await fetch("/api/live-check", {
      method:"POST", headers:{"Content-Type":"application/json"}, body:JSON.stringify(cfg)
    });
    const data = await resp.json();
    renderEvaluation(data);
    if (!data.winner && data.evaluated && data.evaluated.length > 0) $("#resultsDrawer").open = true;
    pollStatus();
  } finally {
    $("#liveCheckBtn").textContent = "Check Live Availability Now";
  }
};

function renderEvaluation(data) {
  const list = data.evaluated || [];
  $("#evalCountTag").textContent = `${list.length} show${list.length === 1 ? "" : "s"}`;
  if (data.winner) {
    const w = data.winner;
    $("#winnerBanner").classList.remove("hidden");
    $("#winnerText").textContent = `Match Ready: ${w.venueCode} ${w.hallName} · ${w.date} ${fmt12h(w.time)} (${w.format}) → ${w.pick.seatIds.join(", ")} (৳${w.pick.totalBdt})`;
    $("#inspectWinnerBtn").onclick = () => {
      $("#auditoriumSection").scrollIntoView({ behavior: "smooth" });
      fetchLiveShowSeatMap(w.showId);
    };
    $("#launchWinnerPracticeBtn").onclick = () => fetch("/api/book-now", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({showId: w.showId, seatIds: w.pick.seatIds, mode:"practice"})
    });
    $("#launchWinnerAutoBtn").onclick = () => fetch("/api/book-now", {
      method:"POST", headers:{"Content-Type":"application/json"},
      body: JSON.stringify({showId: w.showId, seatIds: w.pick.seatIds, mode:"auto"})
    });
  } else {
    $("#winnerBanner").classList.add("hidden");
  }

  if (!data.onSale) {
    $("#evalList").innerHTML = `<div style="color:var(--muted); font-size:12px">Selected film has not opened online sales yet. Priority Watch scans Star Cineplex automatically.</div>`;
    return;
  }
  $("#evalList").innerHTML = list.map(ev => {
    const matched = ev.seatPick && ev.seatPick.matched;
    const prices = (ev.pricing || []).map(p => "৳" + p.priceBdt).join("/");
    return `<div class="eval-item ${matched ? "ok" : ""}">
      <div style="min-width:0">
        <div style="font-weight:700; font-size:12px">${esc(ev.venueCode)} · ${esc(ev.hallName)} (${esc(ev.format)}) · ${ev.date} ${ev.time12}</div>
        <div style="font-size:11px; color:var(--muted)">${prices} · ${ev.availableSeats} free · ${esc(ev.reason)}</div>
      </div>
      <button class="btn btn-sm" onclick="fetchLiveShowSeatMap('${ev.showId}'); document.getElementById('auditoriumSection').scrollIntoView({behavior:'smooth'});">Seats</button>
    </div>`;
  }).join("");
}

// ==========================================
// TAB 2: THEATRES & RATES DIRECTORY
// ==========================================
function renderGuide() {
  const TIER_ORDER = ["regular", "premium", "semi-recliner", "lounger", "vip", "royal", "recliner", "couple"];
  const byHall = new Map();
  catalog.shows.forEach(s => {
    const fmt = (s.format || "").toUpperCase();
    const catMap = byHall.get(s.hallId) || new Map();
    (s.pricing || []).forEach(p => {
      const priceMap = catMap.get(p.category) || new Map();
      const fmts = priceMap.get(p.priceBdt) || new Set();
      if (fmt) fmts.add(fmt);
      priceMap.set(p.priceBdt, fmts);
      catMap.set(p.category, priceMap);
    });
    byHall.set(s.hallId, catMap);
  });

  const totalHalls = catalog.venues.reduce((a, v) => a + (v.halls || []).length, 0);
  $("#guideSubText").textContent = `Directory synced live from Star Cineplex across ${catalog.venues.length} branches and ${totalHalls} halls (${catalog.shows.length} active shows). Click Seat Map on any hall to load its physical layout.`;

  $("#guideGrid").innerHTML = catalog.venues.map(v => {
    const hrs = v.houseHours?.weekdayOpen
      ? `Weekday ${v.houseHours.weekdayOpen} to ${v.houseHours.weekdayClose} · Weekend ${v.houseHours.weekendOpen} to ${v.houseHours.weekendClose}`
      : v.cityName;
    const hallsHtml = (v.halls || []).map(h => {
      const catMap = byHall.get(h.id);
      let pr = "Pre-sale / Check schedule";
      if (catMap && catMap.size > 0) {
        const cats = [...catMap.keys()].sort((a, b) => {
          const ia = TIER_ORDER.indexOf(a), ib = TIER_ORDER.indexOf(b);
          return (ia === -1 ? 99 : ia) - (ib === -1 ? 99 : ib);
        });
        pr = cats.map(cat => {
          const pm = catMap.get(cat);
          const entries = [...pm.entries()].sort((a, b) => a[0] - b[0]);
          const lbl = CAT_LABELS[cat] || cat;
          if (entries.length === 1) return `${lbl} ৳${entries[0][0]}`;
          const fmtKeys = entries.map(([, fmts]) => [...fmts].sort().join("/"));
          if (new Set(fmtKeys).size === 1) {
            const fStr = fmtKeys[0];
            return `${lbl} ৳${entries[0][0]} to ৳${entries[entries.length - 1][0]}${fStr ? ` (${fStr})` : ""}`;
          }
          return `${lbl} ` + entries.map(([amt, fmts]) => {
            const fStr = [...fmts].sort().join("/");
            return fStr ? `৳${amt} (${fStr})` : `৳${amt}`;
          }).join(" / ");
        }).join(" · ");
      }
      return `<div class="hall-line">
        <div>
          <b>${esc(h.name)}</b> <span class="pill-badge" style="padding:2px 7px; margin-left:4px">${esc(h.tier)}</span>
          <span style="color:var(--muted)">(${h.capacity} seats)</span>
        </div>
        <div class="flex-row" style="justify-content:flex-end">
          <span style="color:var(--gold); font-weight:700; text-align:right">${esc(pr)}</span>
          <button class="btn btn-sm" onclick="inspectHallFromDirectory('${v.id}', '${h.id}')">Seat Map</button>
        </div>
      </div>`;
    }).join("");
    return `<div class="section-card" style="margin-bottom:0">
      <div class="flex-row" style="justify-content:space-between">
        <div class="disp" style="font-weight:700; font-size:16px">${esc(v.name)}</div>
        <span class="pill-badge gold mono">${esc(v.shortCode)}</span>
      </div>
      <div style="color:var(--muted); font-size:12px; margin:4px 0 4px">${esc(v.address || v.cityName)}</div>
      <div style="color:var(--cyan); font-size:11.5px; margin:0 0 12px">${esc(hrs)}</div>
      ${hallsHtml}
    </div>`;
  }).join("");
}

window.inspectHallFromDirectory = function(venueId, hallId) {
  audBranchId = venueId;
  audHallId = hallId;
  $$(".tab")[0].click();
  const m = currentMovie();
  const liveMatch = m ? catalog.shows.find(s => s.movieId === m.id && s.hallId === hallId) : null;
  if (liveMatch) {
    audDate = liveMatch.date;
    audShowId = liveMatch.id;
    loadDefaultAuditorium();
  } else {
    renderPreSaleAuditoriumPickers(m || { title: "Star Cineplex", slug: cfg.movieSlug });
  }
  $("#auditoriumSection").scrollIntoView({ behavior: "smooth" });
};

// ==========================================
// LIVE SYNC & STATUS POLLING
// ==========================================
async function loadCatalog(force = false, refreshAud = true) {
  const prevHadShows = !!(currentMovie() && currentMovie().showCount > 0);
  const resp = await fetch(`/api/catalog${force ? "?force=1" : ""}`);
  catalog = await resp.json();
  syncFormFromCfg();
  renderGuide();
  const nowHasShows = !!(currentMovie() && currentMovie().showCount > 0);
  if (refreshAud || !activeSeatMap || (!prevHadShows && nowHasShows)) {
    loadDefaultAuditorium();
  }
}

async function refreshActiveSeatMapSilent() {
  if (!activeSeatMap || activeSeatMap.isPreSaleLayout || $("#tab-studio").classList.contains("hidden") || document.hidden) return;
  try {
    const resp = await fetch(`/api/show-seats?showId=${encodeURIComponent(activeSeatMap.show.id)}`);
    const data = await resp.json();
    if (!data.error && data.seatMap) {
      activeSeatMap = data.seatMap;
      activeBotPick = data.botPick;
      renderSeatMap(activeSeatMap, activeBotPick);
    }
  } catch (e) {}
}

async function pollStatus() {
  try {
    const st = await (await fetch("/api/status")).json();
    const staleMatch = !!(st.matchedShow && st.matchedShow.movieSlug && st.matchedShow.movieSlug !== cfg.movieSlug);
    const ms = staleMatch ? null : st.matchedShow;
    const isFound = !staleMatch && !!st.found;

    const pill = $("#readyPill");
    const rtxt = $("#readyText");
    pill.className = "state-chip";
    if (st.phase === "ACTION_NEEDED" || st.phase === "PAYMENT_READY" || st.phase === "WAITING_ROOM") {
      pill.classList.add("action");
      rtxt.textContent = st.phase.replace("_", " ");
    } else if (isFound) {
      pill.classList.add("match");
      rtxt.textContent = "Seats Ready";
    } else if (cfg.armed) {
      pill.classList.add("watching");
      rtxt.textContent = "Watching Live";
    } else {
      rtxt.textContent = "Standby";
    }

    $("#watcherStatusLine").textContent = staleMatch ? (cfg.armed ? "Watching selected film..." : "Standby") : (st.status || "");
    $("#lastCheckLine").textContent = st.last_check ? `Checked ${st.last_check}` : "Not checked yet";
    if (st.log && st.log.length) {
      const box = $("#logBox");
      box.textContent = st.log.join("\n");
      box.scrollTop = box.scrollHeight;
    }

    if (staleMatch) {
      $("#winnerBanner").classList.add("hidden");
    } else if (st.last_check && st.last_check !== lastSeenCheck) {
      lastSeenCheck = st.last_check;
      renderEvaluation({
        onSale: !!st.onSale,
        evaluated: st.lastEvaluation || [],
        winner: ms ? {
          showId: ms.showId, venueCode: ms.venueCode, venueName: ms.venueName,
          hallName: ms.hallName, date: ms.date, time: ms.time, format: ms.format,
          pick: { seatIds: ms.seatIds, totalBdt: ms.totalBdt, reason: ms.reason }
        } : null
      });
    }

    const ab = $("#authBadge");
    const at = $("#authText");
    if (st.auth?.signedIn === true) {
      ab.className = "acct-pill ok";
      at.textContent = "Account Signed In";
    } else if (st.auth?.signedIn === false) {
      ab.className = "acct-pill warn";
      at.textContent = "Sign In Account";
    } else {
      ab.className = "acct-pill";
      at.textContent = st.auth?.detail || "Check Account";
    }

    if (st.alertSeq > lastAlertSeq) {
      const isInit = lastAlertSeq === 0;
      lastAlertSeq = st.alertSeq;
      if (!isInit && st.alertMessage) {
        $("#alertText").textContent = st.alertMessage;
        $("#alertBanner").classList.remove("hidden");
        if (cfg.soundAlert !== false) playChime();
      }
    }
  } catch (e) {}
}

async function init() {
  cfg = await (await fetch("/api/config")).json();
  await loadCatalog(false);
  if (cfg.autoStart && !cfg.armed && !autoStartDone) {
    autoStartDone = true;
    cfg.armed = true;
    await saveConfig();
    updateSummary();
  }
  pollStatus();
  setInterval(pollStatus, 3500);
  setInterval(() => { if (!document.hidden) loadCatalog(true, false); }, 45000);
  setInterval(refreshActiveSeatMapSilent, 20000);
}
init();
</script>
</body>
</html>
"""
