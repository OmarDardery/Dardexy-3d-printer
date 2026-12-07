"""Build the Dardexy static site (home, BOM, guide, specs, files) into SITE_DIR.

Usage: python3 web/build_site.py site
The CAD viewer itself is built by build.py into SITE_DIR/viewer.
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
VIEWER = HERE.parent
ROOT = VIEWER.parent
sys.path.insert(0, str(HERE))
import data as D  # noqa: E402

E = html.escape
NAV = [("", "Overview"), ("bom/", "BOM"), ("guide/", "Guide"), ("specs/", "Specs"), ("files/", "Files"),
       ("viewer/", "3D Viewer")]

ICON = {
    "github": '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="currentColor" d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>',
    "sun": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.6"/><path stroke="currentColor" stroke-width="1.6" stroke-linecap="round" d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>',
    "moon": '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" d="M20 14.5A8 8 0 019.5 4 8 8 0 1020 14.5z"/></svg>',
    "system": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="4" width="18" height="12" rx="2" fill="none" stroke="currentColor" stroke-width="1.6"/><path stroke="currentColor" stroke-width="1.6" stroke-linecap="round" d="M8 20h8M12 16v4"/></svg>',
    "arrow": '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" d="M3 8h10M9 4l4 4-4 4"/></svg>',
    "download": '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" d="M8 2v8M4.5 6.5L8 10l3.5-3.5M2.5 13.5h11"/></svg>',
    "ext": '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" d="M6 3H3v10h10v-3M9 3h4v4M13 3L7 9"/></svg>',
    "search": '<svg viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path stroke="currentColor" stroke-width="1.5" stroke-linecap="round" d="M10.5 10.5L14 14"/></svg>',
    "copy": '<svg viewBox="0 0 16 16" aria-hidden="true"><rect x="5" y="5" width="8.5" height="8.5" rx="1.5" fill="none" stroke="currentColor" stroke-width="1.4"/><path fill="none" stroke="currentColor" stroke-width="1.4" d="M10.5 3.5V3A1.5 1.5 0 009 1.5H3A1.5 1.5 0 001.5 3v6A1.5 1.5 0 003 10.5h.5"/></svg>',
    "check": '<svg viewBox="0 0 16 16" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" d="M3.5 8.5l3 3 6-7"/></svg>',
}
LOGO = ('<svg class="logo-mark" viewBox="0 0 32 32" aria-hidden="true"><path d="M16 3l11.3 6.5v13L16 29 4.7 22.5v-13z" '
        'fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M16 3v13m0 0l11.3-6.5M16 16L4.7 9.5" '
        'fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" opacity=".55"/><circle cx="16" cy="22" r="2.2" fill="currentColor"/></svg>')

THEME_BOOT = ("<script>(function(){try{var t=localStorage.getItem('dx-theme');if(t==='light'||t==='dark')"
              "document.documentElement.dataset.theme=t}catch(e){}})()</script>")


def head(title, desc, pre, extra=""):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="description" content="{E(desc)}">
<meta property="og:title" content="{E(title)}">
<meta property="og:description" content="{E(desc)}">
<title>{E(title)}</title>
<link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{pre}assets/fonts/Geist-Variable.woff2" as="font" type="font/woff2" crossorigin>
{THEME_BOOT}
<link rel="stylesheet" href="{pre}assets/site.css">
{extra}<script type="module" src="{pre}assets/site.js"></script>
</head>"""


def header(pre, active):
    links = "".join(
        f'<a href="{pre}{href}" class="nav-link"{" aria-current=page" if href == active else ""}>{E(label)}</a>'
        for href, label in NAV)
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="{pre}">{LOGO}<span>Dardexy</span><span class="brand-rev">{E(D.REV)}</span></a>
    <nav class="nav" aria-label="Main">{links}</nav>
    <div class="topbar-actions">
      <button class="kbar-btn" type="button" data-kbar-open aria-label="Search parts and steps">{ICON['search']}<span>Search…</span><kbd>⌘K</kbd></button>
      <button class="icon-btn" type="button" data-theme-toggle aria-label="Theme: system"><span data-icon="system">{ICON['system']}</span><span data-icon="light">{ICON['sun']}</span><span data-icon="dark">{ICON['moon']}</span></button>
      <a class="icon-btn" href="{D.REPO}" aria-label="GitHub repository">{ICON['github']}</a>
      <button class="icon-btn menu-btn" type="button" data-menu aria-label="Menu" aria-expanded="false"><span></span><span></span></button>
    </div>
  </div>
</header>"""


def footer(pre):
    return f"""<footer class="footer">
  <div class="footer-inner">
    <div class="footer-brand">{LOGO}<div><b>Dardexy</b><p>A HyperCube 300 V2 rebuilt as a ZeroG Mercury One.1 CoreXY. Sourced in Cairo.</p></div></div>
    <div class="footer-cols">
      <div><h4>Build</h4><a href="{pre}bom/">Bill of materials</a><a href="{pre}guide/">Assembly guide</a><a href="{pre}files/">Files</a></div>
      <div><h4>Reference</h4><a href="{pre}specs/">Specifications</a><a href="{pre}specs/#klipper">Klipper config</a><a href="{pre}viewer/">3D viewer</a></div>
      <div><h4>Source</h4><a href="{D.REPO}">GitHub</a><a href="{D.BLOB}CHANGELOG.md">Changelog</a><a href="https://github.com/jon-harper/E34M1">E34M1</a></div>
    </div>
  </div>
  <div class="footer-legal">E34M1 © 2023 Jonathan Harper, CC BY-NC-SA 4.0 — remix and own mounts shared under the same licence. ZeroG Mercury One.1 by ZeroG Design.</div>
</footer>
<div class="kbar" data-kbar hidden>
  <div class="kbar-backdrop" data-kbar-close></div>
  <div class="kbar-panel" role="dialog" aria-modal="true" aria-label="Search">
    <div class="kbar-input">{ICON['search']}<input type="search" placeholder="Search parts, steps, specs…" aria-label="Search" data-kbar-input autocomplete="off"><kbd>Esc</kbd></div>
    <ul class="kbar-list" role="listbox" data-kbar-list></ul>
    <div class="kbar-foot"><span><kbd>↑</kbd><kbd>↓</kbd> navigate</span><span><kbd>↵</kbd> open</span></div>
  </div>
</div>"""


def page(title, desc, pre, active, body, cls=""):
    return (head(title, desc, pre) + f'\n<body class="{cls}" data-root="{pre}">\n' + header(pre, active) +
            f'\n<main id="main">{body}</main>\n' + footer(pre) + "\n</body>\n</html>\n")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


def money(v):
    return "—" if v is None else f"{v:,}"


# --------------------------------------------------------------------------- totals
def totals():
    buy = [i for c in D.BOM for i in c["items"] if i["source"] == "buy"]
    spend = sum(i["total"] or 0 for i in buy)
    flux = sum(i["total"] or 0 for i in buy if i["store"] == "Flux Electronix")
    n = {s: sum(1 for c in D.BOM for i in c["items"] if i["source"] == s) for s in ("buy", "reuse", "print", "make")}
    hours = 0
    for _, _, _, t, g, _ in D.PLATES:
        h = re.search(r"(\d+)h", t)
        m = re.search(r"(\d+)m", t)
        hours += (int(h.group(1)) if h else 0) + (int(m.group(1)) if m else 0) / 60
    hours += 4 + 5 / 60  # batch 8 twice
    grams = sum(p[4] for p in D.PLATES) + 99
    return dict(spend=spend, flux=flux, n=n, hours=hours, grams=grams)


T = totals()


# --------------------------------------------------------------------------- home
def home():
    pre = "./"
    hero_stats = [("300×294×312", "mm", "Printable volume"), ("176", "g", "Moving toolhead mass"),
                  (f"{T['hours']:.0f}", "h", "Printed parts, one X1C"), (f"≈ {T['spend']:,}", "EGP", "New parts to buy")]
    stats = "".join(f'<div class="stat"><div class="stat-num">{E(v)}<span>{E(u)}</span></div><div class="stat-label">{E(l)}</div></div>'
                    for v, u, l in hero_stats)
    phases = "".join(
        f'<a class="phase-card" href="guide/#{p["id"]}"><span class="phase-n">{i:02d}</span><b>{E(p["title"])}</b>'
        f'<span class="phase-sum">{E(p["summary"])}</span><span class="phase-meta">{len(p["steps"])} steps · {E(p["time"])}'
        f'{" · optional" if p.get("optional") else ""}</span></a>'
        for i, p in enumerate(D.GUIDE, 1))
    body = f"""
<section class="hero">
  <div class="hero-grid" aria-hidden="true"></div>
  <div class="hero-glow" aria-hidden="true"></div>
  <div class="wrap hero-inner">
    <a class="pill" href="{D.BLOB}CHANGELOG.md"><span class="pill-dot"></span>{E(D.REV)} · Real frame corners, belts 1.95 m {ICON['arrow']}</a>
    <h1 class="hero-title">Build <span class="grad">Dardexy</span>.<br>A CoreXY from a kit you already own.</h1>
    <p class="hero-sub">A HyperCube 300 V2 rebuilt as a <b>ZeroG Mercury One.1</b> CoreXY with linear rails, sensorless homing and a remixed <b>E34M1</b> toolhead. Every part is listed, priced in EGP and verified in simulation.</p>
    <div class="cta-row">
      <a class="btn btn-primary" href="guide/">Start building {ICON['arrow']}</a>
      <a class="btn" href="bom/">Bill of materials</a>
      <button class="btn btn-ghost copy-cmd" type="button" data-copy="git clone {D.REPO}.git">{ICON['copy']}<code>git clone dardexy</code></button>
    </div>
  </div>
  <div class="wrap">
    <a class="window" href="viewer/" aria-label="Open the 3D viewer">
      <div class="window-bar"><span></span><span></span><span></span><div class="window-url">dardexy / viewer</div><span class="window-cta">Open 3D viewer {ICON['arrow']}</span></div>
      <div class="window-body">
        <picture>
          <source srcset="assets/img/printer-dark.png" media="(prefers-color-scheme: dark)" data-theme-src="dark">
          <img src="assets/img/printer-light.png" alt="Rendered Dardexy printer: 2020 frame, Mercury gantry, Z axis and bed" width="1400" height="900" data-theme-img>
        </picture>
        <div class="float-chip c1"><span class="dot b"></span>Belt A · 1822.6 mm</div>
        <div class="float-chip c2"><span class="dot o"></span>Nozzle reach 330.5 × 294.1</div>
        <div class="float-chip c3"><span class="dot g"></span>0 / 406 collisions</div>
      </div>
    </a>
  </div>
</section>

<section class="wrap stats">{stats}</section>

<section class="wrap section">
  <div class="section-head"><span class="eyebrow">Why it works</span><h2>Designed in code. Checked before you cut.</h2>
  <p>The whole machine lives in Python CAD with a simulator that sweeps the gantry, routes both belts in 3D and checks every screw.</p></div>
  <div class="bento">
    <div class="tile tile-wide"><div class="tile-text"><span class="tile-k">Gantry</span><h3>ZeroG Mercury One.1</h3><p>3× MGN12H rails on the reused HyperCube frame, stock ZeroG towers and X-joints in Flux-insert versions. Y owns the top corners, the way Mercury expects.</p></div>
      <div class="tile-code"><div><span>X rail</span><b>400 mm</b></div><div><span>Y rails</span><b>2 × 350 mm</b></div><div><span>Frame</span><b>480 × 440 × 440</b></div><div><span>Aluminium to buy</span><b>0</b></div></div></div>
    <div class="tile tile-tall"><span class="tile-k">Toolhead</span><h3>E34M1, remixed for Egypt</h3><p>Insert holes re-bored for Flux's 4.25 OD inserts; every screw a length Flux stocks. Own mounts for the CR-10 / Volcano hotend, an M12 probe and a Bowden cap.</p><picture><source srcset="assets/img/toolhead-dark.png" media="(prefers-color-scheme: dark)" data-theme-src="dark"><img src="assets/img/toolhead-light.png" alt="E34M1 toolhead render" loading="lazy" class="tile-img"></picture></div>
    <div class="tile"><span class="tile-k">Homing</span><h3>Sensorless, auto-squaring</h3><p>TMC2209 StallGuard drives X and Y onto printed stops. The X-joints hit the Y bumpers before the carriages do, so homing squares the gantry.</p></div>
    <div class="tile"><span class="tile-k">Z axis</span><h3>Motors below the frame</h3><p>Rod — screw — rod on each side, the NEMA17s hang under the bottom rails on 65 mm feet. 312 mm of travel from 400 mm uprights.</p></div>
    <div class="tile tile-verify"><span class="tile-k">Verification</span><h3>Simulated, not guessed</h3>
      <ul class="checks"><li>{ICON['check']}0 / 406 collision pairs</li><li>{ICON['check']}27 / 27 screw lengths</li><li>{ICON['check']}0 / 18 blocked fasteners</li><li>{ICON['check']}0 / 25 gantry poses</li><li>{ICON['check']}Belt drift ±0.004 mm</li></ul></div>
  </div>
</section>

<section class="wrap section">
  <div class="section-head"><span class="eyebrow">The build</span><h2>Ten phases from kit to first print.</h2>
  <p>Each phase lists what to print, what to grab from the BOM and which screws go where. Progress is saved in your browser.</p></div>
  <div class="phases">{phases}</div>
</section>

<section class="wrap section split">
  <div class="section-head left"><span class="eyebrow">Cost</span><h2>≈ {T['spend']:,} EGP of new parts.</h2>
  <p>Frame, motors, hotend and electronics come from the HyperCube and your stock. One Flux Electronix order covers {T['flux'] * 100 // T['spend']} % of the spend.</p>
  <a class="btn" href="bom/">Open the BOM {ICON['arrow']}</a></div>
  <div class="cost">
    <div class="cost-row"><span>Flux Electronix</span><b>{T['flux']:,}</b><i style="--w:{T['flux'] / T['spend']:.3f}"></i></div>
    <div class="cost-row"><span>3duino · Uge-One</span><b>{T['spend'] - T['flux']:,}</b><i style="--w:{(T['spend'] - T['flux']) / T['spend']:.3f}"></i></div>
    <div class="cost-row muted"><span>Reused items</span><b>{T['n']['reuse']}</b></div>
    <div class="cost-row muted"><span>Printed plates</span><b>{len(D.PLATES)} · {T['hours']:.0f} h · {T['grams'] / 1000:.2f} kg</b></div>
  </div>
</section>

<section class="wrap section cta-end">
  <h2>Ready when you are.</h2>
  <p>Start with batch 1 on the printer and the frame on the bench.</p>
  <div class="cta-row center"><a class="btn btn-primary" href="guide/">Start building {ICON['arrow']}</a><a class="btn" href="files/">Download files</a></div>
</section>"""
    return page("Dardexy — build guide & BOM", "Build Dardexy: a HyperCube 300 V2 rebuilt as a ZeroG Mercury One.1 CoreXY. Full BOM, guide, specs and files.",
                pre, "", body, "home")


# --------------------------------------------------------------------------- BOM
SOURCE_LABEL = {"buy": "Buy", "reuse": "Reuse", "print": "Print", "make": "Cut"}


def bom():
    pre = "../"
    secs, nav = [], []
    for c in D.BOM:
        rows = []
        for i, it in enumerate(c["items"]):
            rid = f'{c["id"]}-{i}'
            sku = f'<span class="sku">{E(it["sku"])}</span>' if it["sku"] else ""
            note = f'<div class="row-note">{E(it["note"])}</div>' if it["note"] else ""
            store = E(it["store"]) if it["store"] else ('<span class="muted">Your stock</span>' if it["source"] == "reuse" else "—")
            rows.append(
                f'<tr data-row="{rid}" data-src="{it["source"]}" data-store="{E(it["store"])}">'
                f'<td class="c-check"><label class="cb"><input type="checkbox" data-have="{rid}" aria-label="Have {E(it["name"])}"><span>{ICON["check"]}</span></label></td>'
                f'<td class="c-qty mono">{E(it["qty"])}</td>'
                f'<td class="c-item"><b>{E(it["name"])}</b><div class="row-spec">{E(it["spec"])}</div>{note}</td>'
                f'<td class="c-src"><span class="badge b-{it["source"]}">{SOURCE_LABEL[it["source"]]}</span></td>'
                f'<td class="c-store">{store}{sku}</td>'
                f'<td class="c-num mono">{money(it["unit"])}</td>'
                f'<td class="c-num mono" data-total="{it["total"] or 0}">{money(it["total"])}</td></tr>')
        sub = sum(it["total"] or 0 for it in c["items"])
        secs.append(f"""<section class="bom-sec" id="{c['id']}" data-sec>
  <div class="bom-sec-head"><h2>{E(c['title'])}</h2><span class="mono muted">{len(c['items'])} items{f' · {sub:,} EGP' if sub else ''}</span></div>
  <p class="muted">{E(c['blurb'])}</p>
  <div class="table-wrap"><table class="bom-table">
    <thead><tr><th class="c-check"><span class="sr">Have</span></th><th class="c-qty">Qty</th><th>Item</th><th>Type</th><th>Source</th><th class="c-num">Unit</th><th class="c-num">Total</th></tr></thead>
    <tbody>{''.join(rows)}</tbody></table></div>
</section>""")
        nav.append(f'<a href="#{c["id"]}">{E(c["title"])}<span class="count">{len(c["items"])}</span></a>')
    stores = sorted({it["store"] for c in D.BOM for it in c["items"] if it["store"]})
    store_opts = "".join(f'<option value="{E(s)}">{E(s)}</option>' for s in stores)
    tools = "".join(f"<li>{E(t)}</li>" for t in D.TOOLS)
    body = f"""
<div class="page-head wrap"><div class="hero-grid small" aria-hidden="true"></div>
  <span class="eyebrow">Bill of materials</span><h1>Everything Dardexy is made of.</h1>
  <p>Priced in EGP from the Cairo stores' catalogues (Dec 2026). Tick what you have; it's saved in this browser.</p>
  <div class="kpis">
    <div class="kpi"><span>New parts</span><b class="mono">≈ {T['spend']:,} <small>EGP</small></b></div>
    <div class="kpi"><span>To buy</span><b class="mono">{T['n']['buy']}</b></div>
    <div class="kpi"><span>Reused</span><b class="mono">{T['n']['reuse'] + T['n']['make']}</b></div>
    <div class="kpi"><span>Printed plates</span><b class="mono">{len(D.PLATES)} <small>· {T['hours']:.0f} h</small></b></div>
    <div class="kpi kpi-progress"><span>Collected</span><b class="mono" data-have-count>0 / 0</b><div class="bar"><i data-have-bar></i></div></div>
  </div>
</div>
<div class="wrap bom-layout">
  <aside class="side"><nav class="side-nav" aria-label="BOM sections">{''.join(nav)}</nav>
    <div class="side-card"><h4>Tools</h4><ul>{tools}</ul></div></aside>
  <div class="bom-main">
    <div class="toolbar" role="search">
      <label class="search">{ICON['search']}<input type="search" placeholder="Filter items, SKUs, specs…" data-bom-q aria-label="Filter BOM"></label>
      <div class="seg" role="group" aria-label="Type">
        <button type="button" aria-pressed="true" data-src-f="">All</button><button type="button" aria-pressed="false" data-src-f="buy">Buy</button><button type="button" aria-pressed="false" data-src-f="reuse">Reuse</button><button type="button" aria-pressed="false" data-src-f="make">Cut</button><button type="button" aria-pressed="false" data-src-f="print">Print</button>
      </div>
      <select data-store-f aria-label="Store"><option value="">All stores</option>{store_opts}</select>
      <label class="toggle"><input type="checkbox" data-hide-have><span></span>Hide collected</label>
      <button class="btn btn-sm" type="button" data-csv>{ICON['download']}CSV</button>
    </div>
    <div class="bom-visible mono muted" data-bom-summary></div>
    {''.join(secs)}
    <div class="empty" data-bom-empty hidden>No items match.</div>
  </div>
</div>"""
    return page("BOM — Dardexy", "Full bill of materials for Dardexy, priced in EGP.", pre, "bom/", body, "bom")


# --------------------------------------------------------------------------- guide
def guide():
    pre = "../"
    side, secs = [], []
    total = sum(len(p["steps"]) for p in D.GUIDE)
    for n, p in enumerate(D.GUIDE, 1):
        steps = []
        for k, s in enumerate(p["steps"], 1):
            sid = f'{p["id"]}-{k}'
            parts = "".join(f'<span class="chip">{E(x)}</span>' for x in s.get("parts", []))
            tip = f'<div class="callout tip"><b>Tip</b>{s["tip"]}</div>' if s.get("tip") else ""
            warn = f'<div class="callout warn"><b>Careful</b>{s["warn"]}</div>' if s.get("warn") else ""
            steps.append(f"""<li class="step" id="{sid}" data-step="{sid}">
  <label class="step-check"><input type="checkbox" data-done="{sid}" aria-label="Mark step done"><span>{ICON['check']}</span></label>
  <div class="step-body"><h3><span class="step-n mono">{n}.{k}</span>{E(s['title'])}</h3><div class="prose">{s['body']}</div>
  {f'<div class="chips">{parts}</div>' if parts else ''}{tip}{warn}</div></li>""")
        opt = '<span class="badge b-opt">Optional</span>' if p.get("optional") else ""
        secs.append(f"""<section class="phase" id="{p['id']}" data-phase="{p['id']}">
  <div class="phase-head"><span class="phase-big mono">{n:02d}</span><div><h2>{E(p['title'])} {opt}</h2><p>{E(p['summary'])}</p>
  <div class="phase-meta mono">{len(p['steps'])} steps · ≈ {E(p['time'])} · <span data-phase-count="{p['id']}">0/{len(p['steps'])}</span> done</div></div></div>
  <ol class="steps">{''.join(steps)}</ol></section>""")
        side.append(f'<a href="#{p["id"]}" data-side="{p["id"]}"><span class="ring" style="--p:0" data-ring="{p["id"]}"></span>'
                    f'<span class="mono">{n:02d}</span><span>{E(p["title"])}</span></a>')
    body = f"""
<div class="page-head wrap"><div class="hero-grid small" aria-hidden="true"></div>
  <span class="eyebrow">Assembly guide</span><h1>From a box of 2020 to a first layer.</h1>
  <p>{len(D.GUIDE)} phases, {total} steps. Tick steps off as you go; progress stays in this browser.</p>
  <div class="guide-progress"><div class="bar big"><i data-guide-bar></i></div><span class="mono" data-guide-count>0 / {total}</span><button class="btn btn-sm btn-ghost" type="button" data-guide-reset>Reset</button></div>
</div>
<div class="wrap guide-layout">
  <aside class="side"><nav class="side-nav guide-nav" aria-label="Phases">{''.join(side)}</nav></aside>
  <div class="guide-main">{''.join(secs)}</div>
</div>"""
    return page("Guide — Dardexy", "Step-by-step assembly guide for Dardexy.", pre, "guide/", body, "guide")


# --------------------------------------------------------------------------- specs
def specs():
    pre = "../"
    cards = []
    for g in D.SPECS:
        rows = "".join(f'<div class="spec-row"><dt>{E(k)}</dt><dd><b>{E(v)}</b>{f"<span>{E(n)}</span>" if n else ""}</dd></div>'
                       for k, v, n in g["rows"])
        cards.append(f'<section class="spec-card" id="{g["id"]}"><h2>{E(g["title"])}</h2><dl>{rows}</dl></section>')
    cfg = E(D.KLIPPER_CFG)
    cfg = re.sub(r"^(\[[^\]]+\])", r'<span class="k-sec">\1</span>', cfg, flags=re.M)
    cfg = re.sub(r"(#[^\n]*)", r'<span class="k-com">\1</span>', cfg)
    cfg = re.sub(r"^([a-z_]+):", r'<span class="k-key">\1</span>:', cfg, flags=re.M)
    body = f"""
<div class="page-head wrap"><div class="hero-grid small" aria-hidden="true"></div>
  <span class="eyebrow">Specifications</span><h1>The numbers.</h1>
  <p>Straight from the CAD and the simulation report.</p></div>
<div class="wrap spec-grid">{''.join(cards)}</div>
<section class="wrap section" id="klipper">
  <div class="section-head left"><span class="eyebrow">Firmware</span><h2>Klipper reference config</h2>
  <p>Bed option B (shifted 17.8 mm forward). Measure your real stop positions before printing near the edges.</p></div>
  <div class="code"><div class="code-bar"><span class="mono">printer.cfg</span><div><button class="btn btn-sm btn-ghost" type="button" data-copy-target="cfg">{ICON['copy']}Copy</button><a class="btn btn-sm btn-ghost" href="../files/dardexy_reference.cfg" download>{ICON['download']}Download</a></div></div>
  <pre id="cfg"><code>{cfg}</code></pre></div>
</section>"""
    return page("Specs — Dardexy", "Dardexy specifications and Klipper config.", pre, "specs/", body, "specs")


# --------------------------------------------------------------------------- files
def files():
    pre = "../"
    plates = "".join(f"""<a class="plate" href="{D.RAW}sliced/x1c_petg_hs/{f}" download>
  <div class="plate-top"><span class="plate-n mono">{n:02d}</span>{'<span class="badge b-opt">Enclosure</span>' if n >= 12 else ''}</div>
  <b>{E(name)}</b><span class="muted">{E(desc)}</span>
  <div class="plate-meta mono"><span>{E(t)}</span><span>{g} g</span><span class="dl">{ICON['download']}.3mf</span></div></a>""" for n, name, f, t, g, desc in D.PLATES)
    bundles = "".join(f"""<a class="bundle" href="{D.RAW}{p}" download><div class="bundle-ic">{ICON['download']}</div>
  <div><b>{E(name)}</b><span class="muted">{E(desc)}</span></div><span class="mono muted">{E(size)}</span></a>""" for name, p, size, desc in D.BUNDLES)
    other = "".join(f"""<a class="link-card" href="{E(href)}"><b>{E(name)}</b><span class="muted">{E(desc)}</span>{ICON['ext'] if href.startswith('http') else ICON['arrow']}</a>"""
                    for name, href, desc in D.OTHER_FILES)
    body = f"""
<div class="page-head wrap"><div class="hero-grid small" aria-hidden="true"></div>
  <span class="eyebrow">Files</span><h1>Print-ready, sliced and checked.</h1>
  <p>Bambu X1C · PETG-HS · Textured PEI. Every plate checked: gcode checksums, parts match the repo STLs, all inside the bed.</p></div>
<section class="wrap"><div class="bundles">{bundles}</div></section>
<section class="wrap section"><div class="section-head left"><span class="eyebrow">Plates</span><h2>14 plates, in build order.</h2>
  <p>Batch 8 prints twice. Batches 12–14 are only for the enclosure.</p></div><div class="plates">{plates}</div></section>
<section class="wrap section"><div class="section-head left"><span class="eyebrow">More</span><h2>Source & extras</h2></div><div class="links">{other}</div></section>"""
    return page("Files — Dardexy", "Sliced plates, STLs, DXFs and configs for Dardexy.", pre, "files/", body, "files")


# --------------------------------------------------------------------------- search index
def search_index():
    idx = [{"t": label or "Overview", "s": "Page", "h": href} for href, label in NAV]
    for c in D.BOM:
        for i, it in enumerate(c["items"]):
            idx.append({"t": it["name"], "s": f'BOM · {c["title"]}', "d": " ".join(x for x in (it["qty"], it["spec"], it["store"], it["sku"]) if x),
                        "h": f'bom/#{c["id"]}'})
    for n, p in enumerate(D.GUIDE, 1):
        idx.append({"t": p["title"], "s": f"Guide · phase {n}", "d": p["summary"], "h": f'guide/#{p["id"]}'})
        for k, s in enumerate(p["steps"], 1):
            idx.append({"t": s["title"], "s": f'Guide · {n}.{k} {p["title"]}', "d": re.sub("<[^>]+>", "", s["body"])[:120],
                        "h": f'guide/#{p["id"]}-{k}'})
    for g in D.SPECS:
        for k, v, _ in g["rows"]:
            idx.append({"t": k, "s": f'Specs · {g["title"]}', "d": v, "h": f'specs/#{g["id"]}'})
    for n, name, f, t, g, _ in D.PLATES:
        idx.append({"t": f"Plate {n} — {name}", "s": "Files", "d": f"{t} · {g} g", "h": "files/"})
    return idx


def build(dest: Path):
    dest.mkdir(parents=True, exist_ok=True)
    pages = {"index.html": home(), "bom/index.html": bom(), "guide/index.html": guide(),
             "specs/index.html": specs(), "files/index.html": files()}
    for rel, txt in pages.items():
        p = dest / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(txt, encoding="utf-8")
    assets = dest / "assets"
    (assets / "fonts").mkdir(parents=True, exist_ok=True)
    (assets / "img").mkdir(parents=True, exist_ok=True)
    g = VIEWER / "node_modules" / "geist" / "dist" / "fonts"
    shutil.copyfile(g / "geist-sans" / "Geist-Variable.woff2", assets / "fonts" / "Geist-Variable.woff2")
    shutil.copyfile(g / "geist-mono" / "GeistMono-Variable.woff2", assets / "fonts" / "GeistMono-Variable.woff2")
    shutil.copyfile(HERE / "site.css", assets / "site.css")
    shutil.copyfile(HERE / "favicon.svg", assets / "favicon.svg")
    for img in (HERE / "img").glob("*.png"):
        shutil.copyfile(img, assets / "img" / img.name)
    (assets / "search.json").write_text(json.dumps(search_index(), ensure_ascii=False), encoding="utf-8")
    (dest / "files").mkdir(exist_ok=True)
    (dest / "files" / "dardexy_reference.cfg").write_text(D.KLIPPER_CFG, encoding="utf-8")
    (dest / ".nojekyll").write_text("")
    vi = dest / "viewer" / "index.html"
    if vi.exists():
        v = vi.read_text(encoding="utf-8")
        if "assets/site.css" not in v:
            v = v.replace('<link rel="stylesheet" href="./viewer.css">',
                          f'<link rel="icon" href="../assets/favicon.svg" type="image/svg+xml">\n{THEME_BOOT}\n'
                          '<link rel="stylesheet" href="../assets/site.css">\n<link rel="stylesheet" href="./viewer.css">\n'
                          '<script type="module" src="../assets/site.js"></script>')
            v = v.replace("<body>", '<body class="viewer" data-root="../">\n' + header("../", "viewer/").replace('href="#main"', 'href="#cad-viewer"'))
            v = v.replace("</body>", footer("../") + "\n</body>")
            vi.write_text(v, encoding="utf-8")
    print(f"site: {len(pages)} pages, spend {T['spend']} EGP (Flux {T['flux']}), {T['hours']:.1f} h, {T['grams']} g")


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve())
