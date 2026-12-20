"""Build the Dardexy static site (home, guide, BOM, 3D model at /viewer/) into SITE_DIR.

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
import variants as V  # noqa: E402

BASE_DATA = {k: getattr(D, k) for k in ('REFERENCE', 'KLIPPER_CFG', 'BOM', 'GUIDE', 'PLATES', 'BUNDLES')}
CUR = {'size': '300', 'notice': ''}   # size being rendered (set by build())

E = html.escape
NAV = [("", "Home"), ("guide/", "Guide"), ("bom/", "BOM"), ("viewer/", "3D model")]
# The 3D assembly manual (viewer/manual) is built separately; link it only when its sources exist.
MANUAL = (VIEWER / "manual" / "build_manual.py").exists()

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
        'fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" opacity=".55"/><circle class="logo-dot" cx="16" cy="22" r="2.2" fill="currentColor"/></svg>')

THEME_BOOT = ("<script>(function(){try{var t=localStorage.getItem('dx-theme');if(t==='light'||t==='dark')"
              "document.documentElement.dataset.theme=t}catch(e){}})()</script>")


def head(title, desc, pre):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light dark">
<meta name="description" content="{E(desc)}">
<title>{E(title)}</title>
<link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{pre}assets/fonts/Geist-Variable.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{pre}assets/fonts/Newsreader-Variable.woff2" as="font" type="font/woff2" crossorigin>
<meta name="theme-color" content="#F7F2E8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0B1724" media="(prefers-color-scheme: dark)">
{THEME_BOOT}
<link rel="stylesheet" href="{pre}assets/site.css">
<script type="module" src="{pre}assets/site.js"></script>
</head>"""


def own(pre):
    """Prefix to this size's page tree: the site root for 300 mm, <root>/200/ for 200 mm."""
    return pre + ("" if CUR["size"] == "300" else CUR["size"] + "/")


def size_switch(pre, active):
    opts = "".join(
        f'<a href="{pre}{"" if k == "300" else k + "/"}{active}" role="radio" aria-checked="{str(k == CUR["size"]).lower()}"'
        f'{" aria-current=true" if k == CUR["size"] else ""} title="{lab} bed variant">{k}</a>'
        for k, lab in V.SIZES)
    return f'<div class="size-switch" role="radiogroup" aria-label="Bed size (mm)"><span class="size-label">Bed</span>{opts}<span class="size-unit">mm</span></div>'


def header(pre, active):
    links = "".join(
        f'<a href="{own(pre)}{href}" class="nav-link"{" aria-current=page" if href == active else ""}>{E(label)}</a>'
        for href, label in NAV)
    if MANUAL:
        cur = ' aria-current=page' if active == "manual/" else ""
        links += f'<a href="{pre}manual/" class="nav-link"{cur}>Manual</a>'
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="topbar">
  <div class="topbar-inner">
    <a class="brand" href="{own(pre)}">{LOGO}<span class="brand-name">Dardexy<span class="brand-dot">.</span></span><span class="brand-rev">{E(D.REV)}</span></a>
    <nav class="nav" aria-label="Main">{links}</nav>
    <div class="topbar-actions">
      {size_switch(pre, active)}
      <button class="kbar-btn" type="button" data-kbar-open aria-label="Search parts and steps">{ICON['search']}<span>Search…</span><kbd>⌘K</kbd></button>
      <button class="icon-btn" type="button" data-theme-toggle aria-label="Theme: system"><span data-icon="system">{ICON['system']}</span><span data-icon="light">{ICON['sun']}</span><span data-icon="dark">{ICON['moon']}</span></button>
      <a class="icon-btn" href="{D.REPO}" aria-label="GitHub repository">{ICON['github']}</a>
      <button class="icon-btn menu-btn" type="button" data-menu aria-label="Menu" aria-expanded="false"><span></span><span></span></button>
    </div>
  </div>
</header>"""


def footer(pre):
    o = own(pre)
    man = f'<a href="{pre}manual/">Manual</a> · ' if MANUAL else ""
    return f"""<footer class="footer">
  <div class="footer-legal"><p><b>Dardexy</b> {E(D.REV)} · open-source CoreXY printer · <a href="{o}guide/">Guide</a> · <a href="{o}bom/">BOM</a> · <a href="{o}viewer/">3D model</a> · {man}<a href="{D.REPO}">Source</a> · <a href="{D.BLOB}CHANGELOG.md">Changelog</a></p>
  <p class="muted">Toolhead belt grabbers and duct derive from E34M1 © 2023 Jonathan Harper, CC BY-NC-SA 4.0 (own parts under the same licence). ZeroG Mercury One.1 by ZeroG Design.</p></div>
</footer>
<div class="kbar" data-kbar hidden>
  <div class="kbar-backdrop" data-kbar-close></div>
  <div class="kbar-panel" role="dialog" aria-modal="true" aria-label="Search">
    <div class="kbar-input">{ICON['search']}<input type="search" placeholder="Search parts and steps…" aria-label="Search" data-kbar-input autocomplete="off"><kbd>Esc</kbd></div>
    <ul class="kbar-list" role="listbox" data-kbar-list></ul>
    <div class="kbar-foot"><span><kbd>↑</kbd><kbd>↓</kbd> navigate</span><span><kbd>↵</kbd> open</span></div>
  </div>
</div>"""


def notice_bar():
    return f'<div class="size-notice" role="status"><b>200 mm bed option.</b> {E(CUR["notice"].split(": ", 1)[1])}</div>' if CUR["notice"] else ""


def page(title, desc, pre, active, body, cls=""):
    return (head(title, desc, pre) + f'\n<body class="{cls}" data-root="{pre}" data-size="{CUR["size"]}">\n' + header(pre, active) +
            notice_bar() + f'\n<main id="main">{body}</main>\n' + footer(pre) + "\n</body>\n</html>\n")


def money(v):
    return "—" if v is None else f"{v:,}"


def hours(t):
    h, m = re.search(r"(\d+)h", t), re.search(r"(\d+)m", t)
    return (int(h.group(1)) if h else 0) + (int(m.group(1)) if m else 0) / 60


def totals():
    items = [i for c in D.BOM for i in c["items"]]
    buy = [i for i in items if i["source"] == "buy"]
    spend = sum(i["total"] or 0 for i in buy)
    n = {s: sum(1 for i in items if i["source"] == s) for s in ("buy", "reuse", "print", "make")}
    pcs = sum(int(i["qty"]) for i in items if i["source"] == "print" and i["qty"].isdigit()) + 3  # + 3 idler spacer sets
    k = [2 if "×2" in p[1] else 1 for p in D.PLATES]     # plates named "×2" print twice (Z bed holder, 300 mm Z holders)
    h = sum(n_ * hours(p[3]) for n_, p in zip(k, D.PLATES))
    grams = sum(n_ * p[4] for n_, p in zip(k, D.PLATES))
    return dict(spend=spend, n=n, pcs=pcs, hours=h, grams=grams)


T = totals()


def upto(depth):
    """Relative path from a page `depth` folders below its size root to the site root."""
    return "../" * (depth + (0 if CUR["size"] == "300" else 1))


def ttl(t):
    return t if CUR["size"] == "300" else f"{t} ({CUR['size']} mm bed)"
SOURCE_LABEL = {"buy": "Buy", "reuse": "Reuse", "print": "Print", "make": "Cut"}


# --------------------------------------------------------------------------- BOM
def bom_row(c, i, it):
    rid = f'{c["id"]}-{i}'
    spec = f'<div class="row-spec">{E(it["spec"])}</div>' if it["spec"] else ""
    used = f'<div class="row-spec">{E(it["used"])}</div>' if it["used"] else ""
    note = f'<div class="row-note">{E(it["note"])}</div>' if it["note"] else ""
    enc = '<span class="badge b-opt">Enclosure</span>' if it["tag"] == "enc" else ""
    buy = f'<small class="buy">buy {E(it["buy"])}</small>' if it["buy"] and it["buy"] != it["qty"] else ""
    if it["source"] == "print":
        store = f'Batch {it["batch"]}'
    elif it["store"]:
        store = E(it["store"])
    else:
        store = '<span class="muted">Your stock</span>' if it["source"] == "reuse" else "—"
    sku = f'<span class="sku">{E(it["sku"])}</span>' if it["sku"] else ""
    if it["file"]:
        ext = it["file"].rsplit(".", 1)[1].upper()
        sku = f'<a class="sku file" href="{D.RAW}{it["file"]}" download>{ICON["download"]}{ext}</a>'
    return (f'<tr data-row="{rid}" data-src="{it["source"]}" data-store="{E(it["store"])}" data-tag="{it["tag"]}">'
            f'<td class="c-check"><label class="cb"><input type="checkbox" data-have="{rid}" aria-label="Have {E(it["name"])}"><span>{ICON["check"]}</span></label></td>'
            f'<td class="c-qty mono">{E(it["qty"])}{buy}</td>'
            f'<td class="c-item"><span class="badge b-{it["source"]}">{SOURCE_LABEL[it["source"]]}</span><b>{E(it["name"])}</b>{enc}{spec}{used}{note}</td>'
            f'<td class="c-store">{store}{sku}</td></tr>')


def batch_parts():
    """Plate number -> '2× Name, ...' for every printed BOM line on that plate."""
    out = {}
    for c in D.BOM:
        for it in c["items"]:
            if it["source"] == "print":
                for b in str(it["batch"]).split(","):
                    out.setdefault(int(b), []).append(f'{it["qty"]}× {it["name"]}')
    return out


def plates_table():
    parts = batch_parts()
    rows = "".join(
        f'<tr><td class="mono">{n}</td><td>{E(name)}{" ×2" if n in (8, 15) and "×" not in name else ""}<div class="row-spec">{E(desc)}</div><details class="batch-parts"><summary>{len(parts.get(n, []))} parts on this plate</summary><ul>{"".join(f"<li>{E(x)}</li>" for x in parts.get(n, []))}</ul></details></td>'
        f'<td class="mono">{E(t)}</td><td class="mono">{g} g</td>'
        '</tr>'
        for n, name, f, t, g, desc in D.PLATES)
    bundles = "".join(f'<a class="btn btn-sm" href="{D.RAW}{p}" download>{ICON["download"]}{E(name)} <span class="muted">{E(size)}</span></a>'
                      for name, p, size, _ in D.BUNDLES)
    return f"""<details class="plates-box"><summary>Print plates · Bambu X1C, PETG-HS, supports only where noted · {len(D.PLATES)} plates · {T['hours']:.0f} h · {T['grams'] / 1000:.2f} kg</summary>
  <div class="bundle-row">{bundles}</div>
  <div class="table-wrap"><table class="plain-table"><thead><tr><th>#</th><th>Plate</th><th>Time</th><th>Filament</th></tr></thead><tbody>{rows}</tbody></table></div>
</details>"""


def bom():
    pre = upto(1)
    secs, nav = [], []
    for c in D.BOM:
        rows = "".join(bom_row(c, i, it) for i, it in enumerate(c["items"]))
        sub = sum(it["total"] or 0 for it in c["items"])
        extra = plates_table() if c["id"] == "printed" else ""
        secs.append(f"""<section class="bom-sec" id="{c['id']}" data-sec>
  <div class="bom-sec-head"><h2>{E(c['title'])}</h2><span class="mono muted">{len(c['items'])} lines</span></div>
  {extra}<div class="table-wrap"><table class="bom-table">
    <thead><tr><th class="c-check"><span class="sr">Have</span></th><th class="c-qty">Qty</th><th>Item</th><th>Source / store</th></tr></thead>
    <tbody>{rows}</tbody></table></div>
</section>""")
        nav.append(f'<a href="#{c["id"]}">{E(c["title"])}<span class="count">{len(c["items"])}</span></a>')
    stores = sorted({it["store"] for c in D.BOM for it in c["items"] if it["store"]})
    store_opts = "".join(f'<option value="{E(s)}">{E(s)}</option>' for s in stores)
    tools = "".join(f"<li>{E(t)}</li>" for t in D.TOOLS)
    body = f"""
<div class="page-head wrap">
  <h1>Bill of materials</h1>
  <p class="lede">Every part of the {CUR["size"]} mm build. Tick what you already own, filter by store, then export the rest as CSV.</p>
  <div class="kpis">
    <div class="kpi"><span>Buy lines</span><b class="mono">{T['n']['buy']}</b></div>
    <div class="kpi"><span>Reuse / cut</span><b class="mono">{T['n']['reuse'] + T['n']['make']}</b></div>
    <div class="kpi"><span>Printed parts</span><b class="mono">{T['pcs']} <small>pcs · {T['hours']:.0f} h</small></b></div>
    <div class="kpi kpi-progress"><span>Collected</span><b class="mono" data-have-count>0 / 0</b><div class="bar"><i data-have-bar></i></div></div>
  </div>
</div>
<div class="wrap bom-layout">
  <aside class="side"><nav class="side-nav" aria-label="BOM sections">{''.join(nav)}</nav></aside>
  <div class="bom-main">
    <details class="ref bom-tools"><summary>Tools you need ({len(D.TOOLS)})</summary><ul>{tools}</ul></details>
    <div class="toolbar" role="search">
      <label class="search">{ICON['search']}<input type="search" placeholder="Filter items, SKUs…" data-bom-q aria-label="Filter BOM"></label>
      <div class="seg" role="group" aria-label="Type">
        <button type="button" aria-pressed="true" data-src-f="">All</button><button type="button" aria-pressed="false" data-src-f="buy">Buy</button><button type="button" aria-pressed="false" data-src-f="reuse">Reuse</button><button type="button" aria-pressed="false" data-src-f="make">Cut</button><button type="button" aria-pressed="false" data-src-f="print">Print</button>
      </div>
      <select data-store-f aria-label="Store"><option value="">All stores</option>{store_opts}</select>
      <label class="toggle"><input type="checkbox" data-hide-enc><span></span>Hide enclosure</label>
      <label class="toggle"><input type="checkbox" data-hide-have><span></span>Hide collected</label>
      <button class="btn btn-sm" type="button" data-csv>{ICON['download']}CSV</button>
    </div>
    <div class="bom-visible mono muted" data-bom-summary></div>
    {''.join(secs)}
    <div class="empty" data-bom-empty hidden>No items match.</div>
  </div>
</div>"""
    return page(ttl("BOM — Dardexy"), "Dardexy bill of materials: every part with quantities.", pre, "bom/", body, "bom")


# --------------------------------------------------------------------------- guide
def klipper_block():
    cfg = E(D.KLIPPER_CFG)
    cfg = re.sub(r"^(\[[^\]]+\])", r'<span class="k-sec">\1</span>', cfg, flags=re.M)
    cfg = re.sub(r"(#[^\n]*)", r'<span class="k-com">\1</span>', cfg)
    cfg = re.sub(r"^([a-z_]+):", r'<span class="k-key">\1</span>:', cfg, flags=re.M)
    return f"""<div class="code" id="klipper-config"><div class="code-bar"><span class="mono">printer.cfg (reference)</span><div><button class="btn btn-sm btn-ghost" type="button" data-copy-target="cfg">{ICON['copy']}Copy</button><a class="btn btn-sm btn-ghost" href="dardexy_reference.cfg" download>{ICON['download']}Download</a><a class="btn btn-sm btn-ghost" href="{D.BLOB}klipper/clean_nozzle.cfg">clean_nozzle.cfg</a></div></div>
  <pre id="cfg"><code>{cfg}</code></pre></div>"""


def guide():
    pre = upto(1)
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
        extra = klipper_block() if p["id"] == "klipper" else ""
        if n < len(D.GUIDE):
            q = D.GUIDE[n]
            nxt = f'<a class="next-phase" href="#{q["id"]}"><span>Next phase</span><b>{n + 1:02d} {E(q["title"])} →</b></a>'
        else:
            nxt = f'<a class="next-phase" href="{own(pre)}"><span>All done</span><b>Back to home →</b></a>'
        secs.append(f"""<section class="phase" id="{p['id']}" data-phase="{p['id']}">
  <div class="phase-head"><span class="phase-big mono">{n:02d}</span><div><h2>{E(p['title'])} {opt}</h2>
  <div class="phase-meta mono">≈ {E(p['time'])} · <span data-phase-count="{p['id']}">0/{len(p['steps'])}</span> done</div></div></div>
  <ol class="steps">{''.join(steps)}</ol>{extra}{nxt}</section>""")
        side.append(f'<a href="#{p["id"]}" data-side="{p["id"]}"><span class="ring" style="--p:0" data-ring="{p["id"]}"></span>'
                    f'<span class="mono">{n:02d}</span><span>{E(p["title"])}</span></a>')
    ref = "".join(f'<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in D.REFERENCE)
    body = f"""
<div class="page-head wrap">
  <h1>Build guide</h1>
  <p class="lede">{len(D.GUIDE)} phases, {total} steps. Tick steps as you go: progress is saved in this browser.</p>
  <div class="guide-progress"><div class="bar big"><i data-guide-bar></i></div><span class="mono" data-guide-count>0 / {total}</span><button class="btn btn-sm btn-ghost" type="button" data-guide-reset>Reset</button></div>
  <details class="ref"><summary>Key numbers for this build</summary><dl class="ref-grid">{ref}</dl></details>
</div>
<div class="wrap guide-layout">
  <aside class="side"><nav class="side-nav guide-nav" aria-label="Phases">{''.join(side)}</nav></aside>
  <div class="guide-main">{''.join(secs)}</div>
</div>
<a class="guide-chip" href="#" data-guide-chip><span data-guide-chip-count>0 / {total}</span><span>Continue →</span></a>"""
    return page(ttl("Guide — Dardexy"), "Dardexy step-by-step assembly guide.", pre, "guide/", body, "guide")


# --------------------------------------------------------------------------- home (landing page)
def home():
    pre = upto(0)
    o = own(pre)
    v = V.VARIANTS[CUR["size"]]
    other = "200" if CUR["size"] == "300" else "300"
    other_href = f'{pre}{"" if other == "300" else "200/"}'
    cfg = "klipper/printer.cfg" if CUR["size"] == "300" else "klipper/printer_200.cfg"
    phases = "".join(
        f'<li><a href="{o}guide/#{p["id"]}"><span class="num">{n:02d}</span><span><b>{E(p["title"])}</b>{" <span class=\"badge b-opt\">Optional</span>" if p.get("optional") else ""}'
        f'<span class="muted">{E(p["summary"])}</span></span><span class="t">≈ {E(p["time"])}</span></a></li>'
        for n, p in enumerate(D.GUIDE, 1))
    tools = "".join(f"<li>{E(t)}</li>" for t in D.TOOLS)
    path = [
        ("Buy", f"Open the BOM, tick what you already own, filter by store and export the list as CSV.", f"{o}bom/", "Open the BOM"),
        ("Print", f"{len(D.PLATES)} plates in PETG-HS (Bambu X1C profile), about {T['hours']:.0f} h and {T['grams'] / 1000:.1f} kg. Start with plate 1, the alignment tools.", f"{o}bom/#printed", "See the plates"),
        ("Build", f"{len(D.GUIDE)} phases from frame to enclosure, with checkable steps. Progress is saved in your browser.", f"{o}guide/", "Start the guide"),
        ("Tune", f"Copy the Klipper config, run PROBE_CALIBRATE and the acceptance tests before real prints.", f"{o}guide/#klipper", "Klipper &amp; tuning"),
    ]
    cards = "".join(f'<a class="path-card" href="{h}"><span class="path-n">{i}</span><h3>{t}</h3><p>{d}</p><span class="go">{g} {ICON["arrow"]}</span></a>'
                    for i, (t, d, h, g) in enumerate(path, 1))
    body = f"""
<section class="wrap hero">
  <div class="hero-copy">
    <span class="eyebrow">Open-source CoreXY · {E(D.REV)} · {v["bed"]} mm bed</span>
    <h1>Build a Dardexy</h1>
    <p class="lede">A CoreXY printer on ZeroG Mercury One.1 linear rails with a Bowden extruder, sensorless homing and Klipper. STLs, a parts list with store links, a step-by-step guide and the printer config are all in one repo.</p>
    <div class="hero-cta"><a class="btn btn-primary" href="{o}guide/">Start building {ICON["arrow"]}</a><a class="btn" href="{o}viewer/">Explore the 3D model</a><a class="btn btn-ghost" href="{o}bom/">Parts list</a></div>
    <div class="hero-meta"><span>Reading the <b>{v["label"]}</b> pages.</span><a href="{other_href}" style="color:var(--accent);text-decoration:underline">Switch to {other} mm</a></div>
  </div>
  <a class="hero-art" href="{o}viewer/" aria-label="Open the interactive 3D model"><picture><source data-theme-src srcset="{pre}assets/hero-dark.webp" media="(prefers-color-scheme: dark)"><img src="{pre}assets/hero-light.webp" width="1200" height="1020" alt="Render of the Dardexy printer frame, gantry and toolhead"></picture><span>Open interactive model {ICON["arrow"]}</span></a>
</section>
<div class="wrap"><div class="kpis compact">
  <div class="kpi"><span>Bed</span><b class="mono">{v["bed"]} <small>mm</small></b></div>
  <div class="kpi"><span>Print volume</span><b class="mono">{v["vx"]}×{v["vy"]}×{v["zmax"]}</b></div>
  <div class="kpi"><span>Buy lines</span><b class="mono">{T['n']['buy']}</b></div>
  <div class="kpi"><span>Printed parts</span><b class="mono">{T['pcs']} <small>pcs · {T['hours']:.0f} h · {T['grams'] / 1000:.1f} kg</small></b></div>
</div></div>
<div class="wrap"><div class="banner" role="note"><details><summary><b>Not yet test-printed.</b> The toolhead is verified in CAD only; expect a fit iteration on the first print.</summary>
  <ul>
    <li><b>Toolhead:</b> the own 4-part hex-clamp toolhead (carrier plate, hex belt clamp, 3-sided box cover, Bambu-style U-duct) is the build toolhead in the guide, BOM and 3D model, with zero E34M1 parts printed. Details and checks are in <a href="{D.BLOB}docs/toolhead_hex.md">docs/toolhead_hex.md</a>.</li>
    <li><b>Acceptance tests:</b> the last guide phase covers the fit check and open-cover cold-end check before real prints.</li>
    <li><b>Verified in simulation:</b> 0 / 6 part pairs, 0 / 44 hardware pairs, 17 / 17 fastener corridors, airtight U-duct shells, and Z travel sweep come from the CAD sims in the repo.</li>
  </ul></details></div></div>
<section class="wrap home-sec"><h2>How the build goes</h2><p class="sub">Four stages, in this order. Each one links to the page that does the work.</p><div class="path">{cards}</div></section>
<section class="wrap home-sec two-col">
  <div class="panel"><h3>Guide phases</h3><ol class="timeline">{phases}</ol></div>
  <div style="display:grid;gap:20px">
    <div class="panel"><h3>Tools you need</h3><ul class="tools-list">{tools}</ul><p class="muted" style="font-size:14px">Plus a printer that can print PETG (the first plates build the rest) and a soldering iron for heat-set inserts.</p></div>
    <div class="panel"><h3>Which size?</h3><p style="color:var(--fg-2);font-size:15px">The <b>300 mm</b> build is the reference. The <b>200 mm</b> option uses a 214 mm bed and a frame 100 mm smaller in X and Y; only the three Z holder STLs differ (bed, bottom and top holder) and the steel carriage plate switches to Flux SKU 26813.</p>
    <p style="font-size:14px"><a style="color:var(--accent);text-decoration:underline" href="{other_href}">Switch to {other} mm</a> · <a style="color:var(--accent);text-decoration:underline" href="{D.BLOB}{cfg}">{cfg}</a></p></div>
    <div class="panel"><h3>Questions or mistakes?</h3><p style="color:var(--fg-2);font-size:15px">Open an issue on <a style="color:var(--accent);text-decoration:underline" href="{D.REPO}">GitHub</a>. Press ⌘K / Ctrl+K to search parts and steps.</p></div>
  </div>
</section>"""
    return page(ttl("Dardexy — build a CoreXY printer"), "Dardexy: build a CoreXY 3D printer. Parts list, print plates, step-by-step guide, Klipper config and an interactive 3D model.", pre, "", body, "home")


# --------------------------------------------------------------------------- 3D viewer (root page)
def viewer_page(dest):
    """Turn the CAD viewer (built by build.py into dest/viewer) into the site's 3D model page (/viewer/)
    and a 200 mm twin at dest/200/viewer/ that shows the same model with a note."""
    src = dest / "viewer" / "index.html"
    v = src.read_text(encoding="utf-8")
    if 'data-root=' in v:  # already composed by an earlier run
        return

    def compose(pre, size, vdir):
        CUR["size"], CUR["notice"] = size, ""
        h = v.replace('<link rel="stylesheet" href="./viewer.css">',
                      f'<link rel="icon" href="{pre}assets/favicon.svg" type="image/svg+xml">\n{THEME_BOOT}\n'
                      f'<link rel="stylesheet" href="{pre}assets/site.css">\n<link rel="stylesheet" href="{vdir}viewer.css">\n'
                      f'<script type="module" src="{pre}assets/site.js"></script>')
        h = h.replace('src="./viewer.js"', f'src="{vdir}viewer.js"')
        h = h.replace("<title>3D viewer — Dardexy</title>", f"<title>3D model — Dardexy{'' if size == '300' else ' (200 mm bed)'}</title>")
        banner = "" if size == "300" else ('\n<div class="size-notice" role="status"><b>200 mm bed option.</b> The 3D model below is the 300 mm build. '
                                           'The 200 mm variant is the same except for shorter X/Y, the 214 mm steel carriage plate (Flux SKU 26813), and the three 200 mm Z holders; its own model is not built yet.</div>')
        h = h.replace("<body>", f'<body class="viewer" data-root="{pre}" data-size="{size}">\n' + header(pre, "viewer/").replace('href="#main"', 'href="#cad-viewer"') + banner)
        return h.replace("</body>", footer(pre) + "\n</body>")

    twin = compose("../../", "200", "../../viewer/")
    main = compose("../", "300", "./")
    CUR["size"] = "300"
    (dest / "200" / "viewer").mkdir(parents=True, exist_ok=True)
    (dest / "200" / "viewer" / "index.html").write_text(twin, encoding="utf-8")
    src.write_text(main, encoding="utf-8")


# --------------------------------------------------------------------------- search index
def search_index():
    idx = [{"t": label, "s": "Page", "h": href} for href, label in NAV]
    for c in D.BOM:
        for it in c["items"]:
            d = " ".join(x for x in (it["qty"], it["spec"], it["used"], it["store"], it["sku"], it["file"].rsplit("/", 1)[-1]) if x)
            idx.append({"t": it["name"], "s": f'BOM · {c["title"]}', "d": d, "h": f'bom/#{c["id"]}'})
    for n, p in enumerate(D.GUIDE, 1):
        idx.append({"t": p["title"], "s": f"Guide · phase {n}", "d": p["summary"], "h": f'guide/#{p["id"]}'})
        for k, s in enumerate(p["steps"], 1):
            idx.append({"t": s["title"], "s": f'Guide · {n}.{k} {p["title"]}', "d": re.sub("<[^>]+>", "", s["body"])[:120],
                        "h": f'guide/#{p["id"]}-{k}'})
    for k, v in D.REFERENCE:
        idx.append({"t": k, "s": "Guide · key numbers", "d": v, "h": "guide/"})
    for n, name, f, t, g, _ in D.PLATES:
        idx.append({"t": f"Plate {n} — {name}", "s": "BOM · plates", "d": f"{t} · {g} g", "h": "bom/#printed"})
    return idx


def use_size(key):
    """Point the data module and totals at one bed-size variant."""
    global T
    ref, cfg, bom_, guide_, plates, bundles, notice = V.apply(key, type("Base", (), BASE_DATA))
    D.REFERENCE, D.KLIPPER_CFG, D.BOM, D.GUIDE, D.PLATES, D.BUNDLES = ref, cfg, bom_, guide_, plates, bundles
    CUR["size"], CUR["notice"] = key, notice
    T = totals()


def build(dest: Path):
    dest.mkdir(parents=True, exist_ok=True)
    assets = dest / "assets"
    (assets / "fonts").mkdir(parents=True, exist_ok=True)
    g = VIEWER / "node_modules" / "geist" / "dist" / "fonts"
    shutil.copyfile(g / "geist-sans" / "Geist-Variable.woff2", assets / "fonts" / "Geist-Variable.woff2")
    shutil.copyfile(g / "geist-mono" / "GeistMono-Variable.woff2", assets / "fonts" / "GeistMono-Variable.woff2")
    nr = VIEWER / "node_modules" / "@fontsource-variable" / "newsreader" / "files"
    shutil.copyfile(nr / "newsreader-latin-wght-normal.woff2", assets / "fonts" / "Newsreader-Variable.woff2")
    shutil.copyfile(HERE / "site.css", assets / "site.css")
    shutil.copyfile(HERE / "favicon.svg", assets / "favicon.svg")
    for hero in ("hero-light.webp", "hero-dark.webp"):
        shutil.copyfile(HERE / hero, assets / hero)
    for key, _ in V.SIZES:
        use_size(key)
        base = dest if key == "300" else dest / key
        for rel, txt in {"index.html": home(), "bom/index.html": bom(), "guide/index.html": guide(),
                    "start/index.html": '<!doctype html><meta charset="utf-8"><title>Dardexy</title><meta http-equiv="refresh" content="0; url=../"><link rel="canonical" href="../">'}.items():
            p = base / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(txt, encoding="utf-8")
        (assets / ("search.json" if key == "300" else f"search-{key}.json")).write_text(
            json.dumps(search_index(), ensure_ascii=False), encoding="utf-8")
        (base / "guide" / "dardexy_reference.cfg").write_text(D.KLIPPER_CFG, encoding="utf-8")
        print(f"site {key} mm: {T['pcs']} printed pcs, {T['hours']:.1f} h, {T['grams']} g")
        if key == "300":
            (dest / "files").mkdir(exist_ok=True)
            (dest / "files" / "dardexy_reference.cfg").write_text(D.KLIPPER_CFG, encoding="utf-8")
    use_size("300")
    for old in ("specs", "files"):  # retired pages
        (dest / old).mkdir(exist_ok=True)
        to = "../guide/#klipper" if old == "specs" else "../bom/#printed"
        (dest / old / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={to}">', encoding="utf-8")
    (dest / ".nojekyll").write_text("")
    if (dest / "viewer" / "index.html").exists():
        viewer_page(dest)


if __name__ == "__main__":
    build(Path(sys.argv[1]).resolve())
