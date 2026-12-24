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
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
VIEWER = HERE.parent
ROOT = VIEWER.parent
sys.path.insert(0, str(HERE))
import data as D  # noqa: E402
import variants as V  # noqa: E402

BASE_DATA = {k: getattr(D, k) for k in ('REFERENCE', 'KLIPPER_CFG', 'BOM', 'GUIDE', 'PLATES', 'BUNDLES')}
CUR = {'size': '300', 'notice': ''}   # size being rendered (set by build())

E = html.escape
NAV = [("guide/", "Build guide"), ("bom/", "Parts"), ("viewer/", "3D model")]
MANUAL = (VIEWER / "manual" / "build_manual.py").exists()   # animated manual, built separately

def _svg(body, box=16, w=1.5):
    return (f'<svg viewBox="0 0 {box} {box}" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round">{body}</svg>')


ICON = {
    "sun": _svg('<circle cx="12" cy="12" r="4"/><path d="M12 2v2M12 20v2M4.9 4.9l1.4 1.4M17.7 17.7l1.4 1.4M2 12h2M20 12h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/>', 24, 1.6),
    "moon": _svg('<path d="M20 14.5A8 8 0 019.5 4 8 8 0 1020 14.5z"/>', 24, 1.6),
    "system": _svg('<circle cx="12" cy="12" r="8"/><path d="M12 4a8 8 0 010 16z" fill="currentColor"/>', 24, 1.6),
    "arrow": _svg('<path d="M3 8h10M9 4l4 4-4 4"/>'),
    "back": _svg('<path d="M13 8H3M7 4L3 8l4 4"/>'),
    "download": _svg('<path d="M8 2v8M4.5 6.5L8 10l3.5-3.5M2.5 13.5h11"/>'),
    "search": _svg('<circle cx="7" cy="7" r="4.5"/><path d="M10.5 10.5L14 14"/>'),
    "copy": _svg('<rect x="5" y="5" width="8.5" height="8.5" rx="1.5"/><path d="M10.5 3.5V3A1.5 1.5 0 009 1.5H3A1.5 1.5 0 001.5 3v6A1.5 1.5 0 003 10.5h.5"/>'),
    "check": _svg('<path d="M3.5 8.5l3 3 6-7"/>', 16, 1.9),
    "play": _svg('<path d="M5 3.2v9.6L12.6 8z" fill="currentColor"/>', 16, 1.2),
    "list": _svg('<path d="M2.5 4h11M2.5 8h11M2.5 12h11"/>'),
}

THEME_BOOT = ("<script>(function(){try{var t=localStorage.getItem('dx-theme');if(t==='light'||t==='dark')"
              "document.documentElement.dataset.theme=t}catch(e){}document.documentElement.classList.add('js')})()</script>")


def head(title, desc, pre):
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
<link rel="preload" href="{pre}assets/fonts/Newsreader-Variable.woff2" as="font" type="font/woff2" crossorigin>
<meta name="theme-color" content="#F7F2E8" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#060E18" media="(prefers-color-scheme: dark)">
{THEME_BOOT}
<link rel="stylesheet" href="{pre}assets/site.css">
<script type="module" src="{pre}assets/site.js"></script>
</head>"""


def own(pre):
    """Prefix to this size's page tree: the site root for 300 mm, <root>/200/ for 200 mm."""
    return pre + ("" if CUR["size"] == "300" else CUR["size"] + "/")


def size_href(pre, key, active):
    return f'{pre}{"" if key == "300" else key + "/"}{active}' or "./"


def size_switch(pre, active):
    opts = "".join(f'<a href="{size_href(pre, k, active)}" data-size-link{" aria-current=true" if k == CUR["size"] else ""} '
                   f'aria-label="{lab} bed">{k}</a>' for k, lab in V.SIZES)
    return f'<div class="size-switch" role="group" aria-label="Bed size in mm">{opts}<span aria-hidden="true">mm</span></div>'


def header(pre, active):
    links = "".join(f'<a href="{own(pre)}{href}"{" aria-current=page" if href == active else ""}>{E(label)}</a>' for href, label in NAV)
    links += f'<a href="{own(pre)}#files">Files</a>'
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="topbar"><div class="wrap topbar-in">
  <a class="brand" href="{own(pre) or './'}">Dardexy<i>.</i></a>
  <nav class="nav" aria-label="Main">{links}</nav>
  <div class="actions">
    {size_switch(pre, active)}
    <button class="icon-btn" type="button" data-kbar-open aria-label="Search parts and steps" title="Search (Ctrl K)">{ICON['search']}</button>
    <button class="icon-btn" type="button" data-theme-toggle aria-label="Theme: system"><span data-icon="system">{ICON['system']}</span><span data-icon="light">{ICON['sun']}</span><span data-icon="dark">{ICON['moon']}</span></button>
  </div>
</div></header>"""


def footer(pre):
    o = own(pre)
    man = f'<a href="{pre}manual/">Animated manual (draft)</a>' if MANUAL else ""
    return f"""<footer class="footer"><div class="wrap footer-in">
  <div><b class="brand">Dardexy<i>.</i></b><p>{E(D.REV)}. An open-source CoreXY printer by Omar El-Dardery.</p></div>
  <nav aria-label="Footer"><a href="{o}guide/">Build guide</a><a href="{o}bom/">Parts</a><a href="{o}viewer/">3D model</a>{man}<a href="{D.REPO}">GitHub</a><a href="{D.BLOB}CHANGELOG.md">Changelog</a><a href="{D.REPO}/issues">Report a mistake</a></nav>
  <p class="credit">Gantry: ZeroG Mercury One.1 by ZeroG Design. Toolhead belt grabbers and duct derive from E34M1 © 2023 Jonathan Harper, CC BY-NC-SA 4.0; the parts here carry the same licence.</p>
</div></footer>
<div class="kbar" data-kbar hidden>
  <div class="kbar-backdrop" data-kbar-close></div>
  <div class="kbar-panel" role="dialog" aria-modal="true" aria-label="Search">
    <div class="kbar-input">{ICON['search']}<input type="search" placeholder="Search parts and steps" aria-label="Search parts and steps" role="combobox" aria-expanded="true" aria-controls="kbar-list" data-kbar-input autocomplete="off"><button type="button" class="btn btn-sm" data-kbar-close>Close</button></div>
    <ul class="kbar-list" id="kbar-list" role="listbox" aria-label="Results" data-kbar-list></ul>
  </div>
</div>"""


def notice_bar():
    return (f'<aside class="size-notice" aria-label="About this size"><div class="wrap"><b>200 mm size.</b> {E(CUR["notice"].split(": ", 1)[1])}</div></aside>' if CUR["notice"] else "")


def page(title, desc, pre, active, body, cls="", notice=True):
    return (head(title, desc, pre) + f'\n<body class="{cls}" data-root="{pre}" data-size="{CUR["size"]}">\n' + header(pre, active) +
            (notice_bar() if notice else "") + f'\n<main id="main">{body}</main>\n' + footer(pre) + "\n</body>\n</html>\n")


def pic(pre, name, alt, cls="", lazy=True, size=None):
    w, h = size or IMG_SIZE[name]
    return (f'<img src="{pre}assets/img/{name}.webp" width="{w}" height="{h}" alt="{E(alt)}"{f""" class="{cls}" """ if cls else ""}'
            f'{" loading=lazy decoding=async" if lazy else " fetchpriority=high"}>')


IMG_SIZE = {"hero": (1500, 1600), "toolhead": (1250, 1000), "belts": (1250, 1000), **{n: (1000, 1000) for _, n in D.STAGE_PICS}}


def hours(t):
    h, m = re.search(r"(\d+)h", t), re.search(r"(\d+)m", t)
    return (int(h.group(1)) if h else 0) + (int(m.group(1)) if m else 0) / 60


def plate_runs(p):
    return 2 if "×2" in p[1] else 1      # plates named "×2" print twice


def totals():
    items = [i for c in D.BOM for i in c["items"]]
    n = {s: sum(1 for i in items if i["source"] == s) for s in ("buy", "reuse", "print", "make")}
    pcs = sum(int(i["qty"]) for i in items if i["source"] == "print" and i["qty"].isdigit()) + 3  # + 3 idler spacer sets
    h = sum(plate_runs(p) * hours(p[3]) for p in D.PLATES)
    grams = sum(plate_runs(p) * p[4] for p in D.PLATES)
    build = sum(int(re.match(r"\d+", p["time"]).group()) for p in D.GUIDE if p["time"].endswith(" h") and not p.get("optional"))
    return dict(n=n, pcs=pcs, hours=h, grams=grams, build=build)


T = totals()


def upto(depth):
    """Relative path from a page `depth` folders below its size root to the site root."""
    return "../" * (depth + (0 if CUR["size"] == "300" else 1))


def ttl(t):
    return t if CUR["size"] == "300" else f"{t} (200 mm)"


SOURCE_LABEL = {"buy": "Buy", "reuse": "Reuse", "print": "Print", "make": "Cut"}


# --------------------------------------------------------------------------- parts page (/bom/)
def bom_row(pre, c, i, it):
    rid = f'{c["id"]}-{i}'                       # also the saved-progress key: keep it stable
    src = it["source"]
    lines = "".join(f'<span class="{k}">{E(v)}</span>' for k, v in (("spec", it["spec"]), ("used", it["used"]), ("note", it["note"])) if v)
    if it["tag"] == "enc":
        lines = '<span class="opt">Enclosure only</span>' + lines
    if src == "print":
        stem = it["file"].rsplit("/", 1)[1].rsplit(".", 1)[0]
        lead = pic(pre, f"parts/{stem}", "", "thumb", size=(176, 176))
        get = ""
    else:
        lead = ""
        get = E(it["store"]) or ("Your own stock" if src == "reuse" else "Any shop")
        get = f'<span class="tag t-{src}">{SOURCE_LABEL[src]}</span><span>{get}{f" <code>{E(it["sku"])}</code>" if it["sku"] else ""}</span>'
    if it["file"]:
        ext = it["file"].rsplit(".", 1)[1].upper()
        get += f'<a class="file" href="{D.RAW}{it["file"]}" download aria-label="Download {E(it["name"])}, {ext}">{ICON["download"]}{ext}</a>'
    buy = it["buy"] if it["buy"] and it["buy"] != it["qty"] else ""
    qty = it["qty"] if not it["qty"].isdigit() else f'{it["qty"]}×'
    return (f'<li class="row{" has-pic" if lead else ""}" data-row="{rid}" data-src="{src}" data-store="{E(it["store"])}" data-tag="{it["tag"]}" '
            f'data-qty="{E(it["qty"])}" data-buy="{E(buy)}" data-spec="{E(" · ".join(x for x in (it["spec"], it["used"]) if x))}" data-note="{E(it["note"])}" '
            f'data-sku="{E(it["sku"] or (D.RAW + it["file"] if it["file"] else ""))}" data-section="{E(c["title"])}">'
            f'<label class="tick"><input type="checkbox" data-have="{rid}" aria-label="I have: {E(it["name"])}"><span>{ICON["check"]}</span></label>{lead}'
            f'<span class="qty">{E(qty)}</span><div class="what"><b>{E(it["name"])}</b>{lines}</div>'
            f'<div class="get">{get}{f"""<span class="order">Order {E(buy)}</span>""" if buy else ""}</div></li>')


def bom():
    pre = upto(1)
    secs, nav = [], []
    for c in D.BOM:
        rows = [(it, bom_row(pre, c, i, it)) for i, it in enumerate(c["items"])]
        if c["id"] == "printed":
            loose = "".join(r for it, r in rows if it["source"] != "print")
            body = f'<ul class="rows">{loose}</ul>'
            for p in D.PLATES:
                n, name, _, t, g, desc = p
                mine = "".join(r for it, r in rows if it["source"] == "print" and int(it["batch"]) == n)
                twice = " · print this plate twice" if plate_runs(p) == 2 else ""
                body += (f'<div class="plate" id="plate-{n}" data-plate><div class="plate-head"><h3>Plate {n}: {E(name.replace(" ×2", ""))}</h3>'
                         f'<p>{E(t)} · {g} g{twice}</p><p class="plate-note">{E(desc)}</p></div><ul class="rows">{mine}</ul></div>')
            intro = (f'<p class="sec-intro">{len(D.PLATES)} plates, about {T["hours"]:.0f} hours and {T["grams"] / 1000:.2f} kg of PETG-HS. Print them in order: each plate holds the parts for the next stage of the build. '
                     f'<a href="{D.RAW}{D.BUNDLES[0][1]}" download>Download all STL files</a> ({E(D.BUNDLES[0][2])}).</p>')
        else:
            body, intro = f'<ul class="rows">{"".join(r for _, r in rows)}</ul>', ""
        secs.append(f'<section class="sec" id="{c["id"]}" data-sec><div class="sec-head"><h2>{E(c["title"])}</h2><span data-sec-count>{len(rows)} lines</span></div>{intro}{body}</section>')
        nav.append(f'<a href="#{c["id"]}">{E(c["title"])}</a>')
    stores = sorted({it["store"] for c in D.BOM for it in c["items"] if it["store"]})
    store_opts = "".join(f'<option value="{E(s)}">{E(s)}</option>' for s in stores)
    types = "".join(f'<button type="button" aria-pressed="{str(not k).lower()}" data-src-f="{k}">{lab}</button>'
                    for k, lab in (("", "All"), ("buy", "Buy"), ("reuse", "Reuse"), ("make", "Cut"), ("print", "Print")))
    tools = "".join(f"<li>{E(t)}</li>" for t in D.TOOLS)
    body = f"""
<div class="wrap page-head">
  <h1>Parts</h1>
  <p class="lede">Everything in the {CUR["size"]} mm build: {T['n']['buy']} things to buy, {T['n']['reuse']} to reuse, {T['n']['make']} to cut and {T['pcs']} printed pieces. Tick what you have and it stays ticked in this browser.</p>
  <div class="progress"><div class="bar"><i data-have-bar></i></div><span data-have-count>0 of 0 collected</span></div>
</div>
<div class="wrap split">
  <aside class="side"><nav class="side-nav" aria-label="Parts sections">{''.join(nav)}</nav>
    <div class="side-box"><h2>Tools</h2><ul>{tools}</ul></div></aside>
  <div class="col">
    <div class="toolbar" role="search">
      <label class="search">{ICON['search']}<input type="search" placeholder="Search parts, sizes, SKUs" data-bom-q aria-label="Search parts"></label>
      <div class="seg" role="group" aria-label="Show">{types}</div>
      <details class="more" data-more><summary>Filters</summary><div class="more-in">
        <label class="field">Store<select data-store-f><option value="">All stores</option>{store_opts}</select></label>
        <label class="switch"><input type="checkbox" data-by-store><span></span>Group by store</label>
        <label class="switch"><input type="checkbox" data-hide-have><span></span>Hide what I have</label>
        <label class="switch"><input type="checkbox" data-hide-enc><span></span>Hide enclosure</label>
        <button class="btn btn-sm" type="button" data-csv>{ICON['download']}Save list as CSV</button>
      </div></details>
      <p class="shown" data-bom-summary role="status"></p>
    </div>
    <div data-secs>{''.join(secs)}</div>
    <div data-stores hidden></div>
    <p class="empty" data-bom-empty hidden>Nothing matches. Clear the search or the filters.</p>
  </div>
</div>"""
    return page(ttl("Parts for the Dardexy printer"), "Every part of the Dardexy printer: what to buy, reuse, cut and print, with pictures of the printed parts.", pre, "bom/", body, "bom")


# --------------------------------------------------------------------------- guide
def klipper_block():
    cfg = E(D.KLIPPER_CFG)
    cfg = re.sub(r"(#[^\n]*)", r'<span class="k-com">\1</span>', cfg)
    cfg = re.sub(r"^(\[[^\]]+\])", r'<span class="k-sec">\1</span>', cfg, flags=re.M)
    return f"""<div class="code" id="klipper-config"><div class="code-bar"><b>Reference printer.cfg</b><button class="btn btn-sm" type="button" data-copy-target="cfg">{ICON['copy']}Copy</button><a class="btn btn-sm" href="dardexy_reference.cfg" download>{ICON['download']}Download</a><a href="{D.BLOB}klipper/clean_nozzle.cfg">Nozzle wipe macro</a></div>
  <pre id="cfg" tabindex="0" aria-label="Reference printer.cfg"><code>{cfg}</code></pre></div>"""


def sentences(body):
    """Split a step's text into one line per sentence, so each action stands alone beside the printer.
    Text inside brackets, tags and lists is never split."""
    cut = re.search(r"<(ul|ol)>", body)
    text, rest = (body[:cut.start()], body[cut.start():]) if cut else (body, "")
    out, depth, start, i = [], 0, 0, 0
    while i < len(text):
        ch = text[i]
        if ch == "<":
            i = text.index(">", i)
        elif ch in "([":
            depth += 1
        elif ch in ")]":
            depth -= 1
        elif ch in ".;" and depth == 0:
            m = re.match(r"((?:</\w+>)*)\s+(?=(?:<\w[^>]*>)*[A-Z0-9])", text[i + 1:]) if ch == "." else None
            if m and text[start:i].count("<b>") == text[start:i + 1 + m.end(1)].count("</b>") and not text[start:i].endswith("approx"):
                out.append(text[start:i + 1 + m.end(1)].strip())
                start = i = i + 1 + m.end()
                continue
        i += 1
    if text[start:].strip():
        out.append(text[start:].strip())
    html_ = f"<p>{out[0]}</p>" if len(out) == 1 else ('<ul class="acts">' + "".join(f"<li>{x}</li>" for x in out) + "</ul>" if out else "")
    return html_ + rest


def part_link(x):
    """Turn 'Batch 5' style part names into links to that plate."""
    m = re.match(r"Batch(?:es)? (\d+)", x)
    return f'<a href="../bom/#plate-{m.group(1)}">{E(x)}</a>' if m else E(x)


def guide():
    pre = upto(1)
    total = sum(len(p["steps"]) for p in D.GUIDE)
    main_ph = [p for p in D.GUIDE if not p.get("optional")]
    side, secs, toc = [], [], []
    for n, p in enumerate(D.GUIDE, 1):
        pid, count = p["id"], len(p["steps"])
        opt = '<span class="opt">Optional</span>' if p.get("optional") else ""
        time = "" if p["time"] == "—" else f'About {p["time"].replace(" h", " hours").replace("1 hours", "1 hour")}'
        steps = []
        for k, s in enumerate(p["steps"], 1):
            sid = f"{pid}-{k}"
            need = f'<p class="need"><b>Parts</b> {", ".join(part_link(x) for x in s["parts"])}</p>' if s.get("parts") else ""
            warn = f'<p class="note warn"><b>Careful</b> {s["warn"]}</p>' if s.get("warn") else ""
            tip = f'<p class="note"><b>Good to know</b> {s["tip"]}</p>' if s.get("tip") else ""
            scene = D.STEP_SCENE.get(sid) if MANUAL and CUR["size"] == "300" else None
            watch = f'<a class="watch" href="{pre}manual/#{scene}">{ICON["play"]}Watch this step</a>' if scene else ""
            steps.append(f"""<li class="step" id="{sid}" data-step="{sid}">
  <div class="step-head"><h3><button type="button" data-fold aria-expanded="true" aria-controls="{sid}-b"><span class="n">{k}</span><span>{E(s['title'].replace(' — ', ': '))}</span></button></h3>
  <label class="tick big"><input type="checkbox" data-done="{sid}" aria-label="Done: {E(s['title'])}"><span>{ICON['check']}</span></label></div>
  <div class="step-body" id="{sid}-b">{warn}<div class="prose">{sentences(s['body'])}</div>{tip}{need}{watch}</div></li>""")
        shot = ""
        if pid in D.PHASE_PIC:
            name, alt, cap = D.PHASE_PIC[pid]
            size_note = "" if CUR["size"] == "300" else " (300 mm size shown)"
            shot = f'<figure class="shot">{pic(pre, name, alt)}<figcaption>{E(cap)}{size_note}</figcaption></figure>'
        elif pid == "prepare":
            thumbs = [it["file"].rsplit("/", 1)[1][:-4] for c in D.BOM for it in c["items"] if it["source"] == "print" and it["tag"] != "enc"]
            shot = ('<figure class="shot thumbs"><div>' + "".join(pic(pre, f"parts/{t}", "", size=(176, 176)) for t in thumbs) +
                    f'</div><figcaption>The {len(thumbs)} different parts to print, enclosure left out</figcaption></figure>')
        prev, nxt = (D.GUIDE[n - 2] if n > 1 else None), (D.GUIDE[n] if n < len(D.GUIDE) else None)
        bar = (f'<nav class="phase-nav" aria-label="Previous and next phase">'
               + (f'<a href="#{prev["id"]}" aria-label="Previous phase: {E(prev["title"])}">{ICON["back"]}<span>{E(prev["title"])}</span></a>' if prev else "<span></span>")
               + f'<a class="mid" href="#phases">{ICON["list"]}<span><b>{E(p["title"])}</b> <span data-phase-count="{pid}">0 of {count}</span></span></a>'
               + (f'<a class="next" href="#{nxt["id"]}" aria-label="Next phase: {E(nxt["title"])}"><span>{E(nxt["title"])}</span>{ICON["arrow"]}</a>' if nxt else "<span></span>")
               + "</nav>")
        secs.append(f"""<section class="phase" id="{pid}" data-phase="{pid}">
  <div class="phase-head"><div><p class="phase-meta">Phase {n} of {len(D.GUIDE)}{f" · {time}" if time else ""} {opt}</p><h2 tabindex="-1">{E(p['title'])}</h2><p class="lede">{E(p['summary'])}</p></div>{shot}</div>
  <ol class="steps">{''.join(steps)}</ol>{klipper_block() if pid == "klipper" else ""}{bar}</section>""")
        side.append(f'<a href="#{pid}" data-side="{pid}"><span class="ring" data-ring="{pid}"></span>{E(p["title"])}</a>')
        toc.append(f'<li><a href="#{pid}"><span class="n">{n}</span><span class="t"><b>{E(p["title"])}</b> {opt}<span>{E(p["summary"])}</span></span>'
                   f'<span class="m"><span>{time or "Any time"}</span><span data-toc-count="{pid}">{count} steps</span></span></a></li>')
    ref = "".join(f'<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in D.REFERENCE)
    man = f'<p>Prefer to watch? The <a href="{pre}manual/">animated manual</a> shows the frame and Z axis step by step. Its toolhead and electronics are drafts, and the gantry is missing.</p>' if MANUAL and CUR["size"] == "300" else ""
    body = f"""
<div class="wrap split guide-split">
  <aside class="side"><nav class="side-nav" aria-label="Phases"><a href="#phases" data-side="phases">{ICON['list']}All phases</a>{''.join(side)}</nav></aside>
  <div class="col">
    <section class="contents" id="phases" data-contents>
      <h1 tabindex="-1">Build guide</h1>
      <p class="lede">{len(main_ph)} phases and about {T['build']} hours of work once the parts are printed, then {len(D.GUIDE) - len(main_ph)} optional ones. Tick each step as you finish it; your place is saved in this browser.</p>
      <div class="resume"><a class="btn btn-primary" href="#prepare" data-resume>Start with phase 1 {ICON['arrow']}</a><button class="btn" type="button" data-wake hidden aria-pressed="false">Keep screen on</button></div>
      <div class="progress"><div class="bar"><i data-guide-bar></i></div><span data-guide-count>0 of {total} steps done</span><button class="link" type="button" data-guide-reset hidden>Clear my progress</button></div>
      <ol class="toc">{''.join(toc)}</ol>
      {man}
      <details class="fold"><summary>Key numbers for this build</summary><dl class="ref">{ref}</dl></details>
    </section>
    {''.join(secs)}
  </div>
</div>
<dialog class="ask" data-ask aria-labelledby="ask-t"><h2 id="ask-t">Clear your progress?</h2><p>Every step goes back to not done in this browser.</p><form method="dialog"><button class="btn" value="no">Keep it</button><button class="btn btn-danger" value="yes">Clear it</button></form></dialog>"""
    return page(ttl("Dardexy build guide"), "Build the Dardexy printer step by step: frame, Z axis, gantry, toolhead, belts, electronics and tuning.", pre, "guide/", body, "guide")


# --------------------------------------------------------------------------- home
def drawing(v):
    """Front and top views to scale, from the same numbers as the guide. Millimetres are SVG units."""
    fx, fy, h, foot, motors = v["fx"], v["fy"], v["up"] + 20, 65, 93.5    # A/B motors: top of a 48 mm body over the frame top
    bed, vx, vy, vz = v["bed"], v["vx"], v["vy"], v["zmax"]
    bar = lambda x, y, w, hh: f'<rect class="al" x="{x:g}" y="{y:g}" width="{w:g}" height="{hh:g}"/>'

    def dim(x1, y1, x2, y2, text, side):
        """Dimension line with end ticks; `side` places the label (t, l)."""
        if side == "t":
            return (f'<path class="dim" d="M{x1:g} {y1:g}H{x2:g}M{x1:g} {y1 - 8:g}v16M{x2:g} {y2 - 8:g}v16"/>'
                    f'<text x="{(x1 + x2) / 2:g}" y="{y1 - 13:g}" text-anchor="middle">{text}</text>')
        cy = (y1 + y2) / 2
        return (f'<path class="dim" d="M{x1:g} {y1:g}V{y2:g}M{x1 - 8:g} {y1:g}h16M{x1 - 8:g} {y2:g}h16"/>'
                f'<text transform="translate({x1 - 13:g} {cy:g}) rotate(-90)" text-anchor="middle">{text}</text>')

    # front view, origin at the frame's outer top left; z grows downward
    zt = 10.65                                                             # nozzle plane below the frame top
    front = (bar(0, 0, fx, 20) + bar(0, h - 20, fx, 20) + bar(0, 20, 20, h - 20) + bar(fx - 20, 20, 20, h - 20)
             + "".join(f'<rect class="pr" x="{x:g}" y="{h}" width="36" height="{foot}"/>' for x in (0, fx - 36))
             + "".join(f'<rect class="mo" x="{x:g}" y="{-motors:g}" width="42" height="48"/><rect class="pr" x="{x - 5:g}" y="-45.5" width="52" height="45.5"/>' for x in (9, fx - 51))
             + "".join(f'<path class="rod" d="M{x:g} 20V{h - 20}"/>' for x in (50, fx - 50))
             + f'<rect class="bed" x="{(fx - bed) / 2:g}" y="{zt + vz:g}" width="{bed}" height="5"/>'
             + f'<rect class="vol" x="{(fx - vx) / 2:g}" y="{zt + 12:g}" width="{vx}" height="{vz - 12:g}"/>'
             + f'<text class="vt" x="{fx / 2:g}" y="{h * .42:g}" text-anchor="middle">{vx} × {vz}</text>'
             + f'<text class="vs" x="{fx / 2:g}" y="{h * .42 + 26:g}" text-anchor="middle">print area</text>'
             + dim(0, -motors - 26, fx, -motors - 26, f"{fx} mm", "t") + dim(-30, 0, -30, h, f"{h} mm frame", "l")
             + dim(-74, -motors, -74, h + foot, f"{h + foot + motors + .01:.0f} mm with feet and motors", "l"))
    # top view, front at the bottom
    cy = fy / 2 + 17.8                                                     # bed centre: 17.8 mm forward of the frame centre
    y0, y1 = 160, v["rail_y"] - 160                                        # Y rail: front end 160 mm ahead of centre
    pv_front = cy + bed / 2 - (bed - vx) / 2
    top = (bar(0, 0, 20, fy) + bar(fx - 20, 0, 20, fy) + bar(20, 0, fx - 40, 20) + bar(20, fy - 20, fx - 40, 20)
           + f'<rect class="bed" x="{(fx - bed) / 2:g}" y="{cy - bed / 2:g}" width="{bed}" height="{bed}"/>'
           + f'<rect class="vol" x="{(fx - vx) / 2:g}" y="{pv_front - vy:g}" width="{vx}" height="{vy}"/>'
           + "".join(f'<rect class="rail" x="{x:g}" y="{fy / 2 - y1:g}" width="12" height="{v["rail_y"]}"/>' for x in (4, fx - 16))
           + f'<rect class="al" x="20" y="{fy * .27:g}" width="{fx - 40}" height="20"/><rect class="rail" x="{(fx - v["rail_x"]) / 2:g}" y="{fy * .27 + 4:g}" width="{v["rail_x"]}" height="12"/>'
           + f'<text class="vt" x="{fx / 2:g}" y="{cy + 14:g}" text-anchor="middle">{vx} × {vy}</text><text class="vs" x="{fx / 2:g}" y="{cy + 40:g}" text-anchor="middle">print area</text>'
           + f'<text class="vs" x="{fx / 2:g}" y="{fy + 30}" text-anchor="middle">front</text>'
           + dim(0, -26, fx, -26, f"{fx} mm", "t") + dim(-30, 0, -30, fy, f"{fy} mm", "l"))
    a = (f'<figure><svg class="draw" viewBox="-110 {-motors - 66:g} {fx + 124} {h + foot + motors + 76:g}" role="img" aria-label="Front view: {fx} mm wide, {h} mm frame height, {h + foot + motors + .01:.0f} mm with feet and motors, {vx} by {vz} mm print area">{front}</svg><figcaption>From the front</figcaption></figure>')
    b = (f'<figure><svg class="draw" viewBox="-66 -66 {fx + 80} {fy + 106}" role="img" aria-label="Top view: {fx} by {fy} mm frame, {vx} by {vy} mm print area on a {bed} mm bed">{top}</svg><figcaption>From above, with the {bed} mm bed</figcaption></figure>')
    return a + b


def home():
    pre = upto(0)
    o = own(pre)
    v = V.VARIANTS[CUR["size"]]
    big = CUR["size"] == "300"
    items = [i for c in D.BOM for i in c["items"]]
    stage = dict(D.STAGE_PICS)
    cur, rows = D.STAGE_PICS[0][0], []
    for n, p in enumerate(D.GUIDE, 1):
        if p.get("optional"):
            continue
        cur = p["id"] if p["id"] in stage else cur
        rows.append(f'<li data-stage="{cur}"><a href="{o}guide/#{p["id"]}"><h3>{E(p["title"])}</h3><p>{E(p["summary"])}</p>'
                    f'<span>{len(p["steps"])} steps · about {p["time"].replace(" h", " hours").replace("1 hours", "1 hour")}</span></a></li>')
    pics = "".join(pic(pre, name, "", "on" if i == 0 else "").replace("<img ", f'<img data-pic="{sid}" ') for i, (sid, name) in enumerate(D.STAGE_PICS))
    status = "".join(f'<div class="st st-{k}"><h3>{E(t)}</h3><dl>' + "".join(f"<div><dt>{E(a)}</dt><dd>{E(b)}</dd></div>" for a, b in rows_) + "</dl></div>"
                     for t, k, rows_ in D.STATUS)
    sub = dict(size=CUR["size"], cfg="printer.cfg" if big else "printer_200.cfg", enc="enclosure" if big else "enclosure_200")
    files = ""
    for name, path, what, direct in D.FILES:
        path = path.format(**sub)
        assert (ROOT / path).exists(), f"download missing: {path}"
        what = what.format(**sub)
        if not big and name.startswith("All STL"):
            what += " This is the 300 mm set: take the three Z holders from the parts page."
        url = quote(path)
        href = D.RAW + url if direct else (D.TREE if (ROOT / path).is_dir() else D.BLOB) + url
        files += (f'<li><a href="{href}"{" download" if direct else ""}><b>{E(name)}</b><span>{E(what)}</span>'
                  f'<em>{ICON["download"] + "Download" if direct else "On GitHub" + ICON["arrow"]}</em></a></li>')
    lede = ("Dardexy keeps the HyperCube 300’s aluminium, motors, bed and hotend, and gives them a ZeroG Mercury One.1 gantry, a new Z axis and a new toolhead. Every part, file and step is here."
            if big else "The 200 mm Dardexy is cut from the same HyperCube 300 kit, with a 214 mm bed and a frame 100 mm shorter each way. Every part, file and step is here.")
    other = "200" if big else "300"
    not_shown = "" if big else '<p class="cap">Picture: the 300 mm size.</p>'
    have = {
        "reuse": "Aluminium profiles, motors, mainboard, " + ("heated bed, " if big else "") + "hotend, fans and probe",
        "buy": "Linear rails, bearings, belts, screws, Z rods, lead screws and a 24 V supply" + ("" if big else ", plus the smaller bed"),
        "print": f"{T['pcs']} pieces in PETG, about {T['hours']:.0f} hours and {T['grams'] / 1000:.1f} kg",
    }
    body = f"""
<section class="hero"><div class="wrap hero-in">
  <div class="hero-copy">
    <h1>Rebuild a HyperCube&nbsp;300 on linear rails</h1>
    <p class="lede">{lede}</p>
    <div class="cta"><a class="btn btn-cream" href="{o}guide/">Start the build {ICON["arrow"]}</a><a class="btn btn-line" href="{o}viewer/">Turn it in 3D</a></div>
  </div>
  <div class="hero-art">{pic(pre, "hero", "The Dardexy printer drawn from its CAD: aluminium frame, blue printed parts, bed, rails and toolhead", lazy=False)}{not_shown}</div>
  <dl class="facts">
    <div><dt>Print volume</dt><dd>{v["vx"]} × {v["vy"]} × {v["zmax"]} <small>mm</small></dd></div>
    <div><dt>Assembly</dt><dd>about {T["build"]} <small>hours</small></dd></div>
    <div><dt>Printing the parts</dt><dd>about {T["hours"]:.0f} <small>hours</small></dd></div>
    <div><dt>Sizes</dt><dd><b>{CUR["size"]}</b> <small>or</small> <a href="{size_href(pre, other, "")}" aria-label="Switch to the {other} mm size">{other}</a> <small>mm</small></dd></div>
  </dl>
</div></section>

<section class="wrap block needs"><h2>What it takes</h2>
  <div class="needs-in">
    <a href="{o}bom/#electronics"><b>{T['n']['reuse']}</b><h3>things you reuse</h3><p>{have["reuse"]}</p></a>
    <a href="{o}bom/#motion"><b>{T['n']['buy']}</b><h3>things you buy</h3><p>{have["buy"]}</p></a>
    <a href="{o}bom/#printed"><b>{len(D.PLATES)}</b><h3>plates you print</h3><p>{have["print"]}</p></a>
  </div>
  <p class="aside">You also need a working printer for the PETG parts, a soldering iron for the threaded inserts, and a saw for the aluminium.</p>
</section>

<section class="build" aria-labelledby="build-h"><div class="wrap build-in">
  <div class="build-pic" aria-hidden="true">{pics}</div>
  <div class="build-list"><h2 id="build-h">How it goes together</h2>
    <ol>{''.join(rows)}</ol>
    <a class="btn btn-cream" href="{o}guide/">Open the build guide {ICON["arrow"]}</a></div>
</div></section>

<section class="wrap block" id="size"><h2>Will it fit on your desk?</h2>
  <p class="lede">Drawn to scale for the {CUR["size"]} mm size. Leave room behind it for the spool and the extruder.</p>
  <div class="draws">{drawing(v)}</div>
</section>

<section class="wrap block" id="status"><h2>What is proven, and what is not</h2>
  <p class="lede">This design is still being built. As of {D.STATUS_DATE}:</p>
  <div class="status">{status}</div>
</section>

<section class="wrap block" id="files"><h2>Files</h2><ul class="files">{files}</ul></section>"""
    return page(ttl("Dardexy: rebuild a HyperCube 300 on linear rails"), "Dardexy is an open-source CoreXY 3D printer built from a HyperCube 300: parts list, print plates, step-by-step guide, Klipper config and a 3D model.", pre, "", body, "home", notice=False)


# --------------------------------------------------------------------------- 3D model page
def viewer_page(dest):
    """Turn the CAD viewer (built by build.py into dest/viewer) into the site's 3D model page (/viewer/)
    and a 200 mm twin at dest/200/viewer/ that shows the same model with a note."""
    src = dest / "viewer" / "index.html"
    v = src.read_text(encoding="utf-8")
    if 'data-root=' in v:  # already composed by an earlier run
        return
    inner = v[v.index("<main"):v.index("</main>") + 7]

    def compose(pre, size, vdir):
        CUR["size"], CUR["notice"] = size, ""
        h = head("Dardexy 3D model" + ("" if size == "300" else " (200 mm)"), "Turn the Dardexy printer around in 3D, pull its toolhead apart and watch the belts move.", pre)
        h = h.replace("</head>", f'<link rel="stylesheet" href="{vdir}viewer.css">\n<script type="module" src="{vdir}viewer.js"></script>\n</head>')
        note = "" if size == "300" else ('<aside class="size-notice" aria-label="About this size"><div class="wrap"><b>This is the 300 mm model.</b> The 200 mm size has a shorter frame, a 214 mm bed plate and three different Z holders. It has no model of its own yet.</div></aside>')
        return h + f'\n<body class="viewer" data-root="{pre}" data-size="{size}">\n' + header(pre, "viewer/") + note + inner + footer(pre) + "\n</body>\n</html>\n"

    twin = compose("../../", "200", "../../viewer/")
    main = compose("../", "300", "./")
    CUR["size"] = "300"
    (dest / "200" / "viewer").mkdir(parents=True, exist_ok=True)
    (dest / "200" / "viewer" / "index.html").write_text(twin, encoding="utf-8")
    src.write_text(main, encoding="utf-8")


# --------------------------------------------------------------------------- search index
def search_index():
    idx = [{"t": "Home", "s": "Page", "h": ""}] + [{"t": label, "s": "Page", "h": href} for href, label in NAV]
    for c in D.BOM:
        for i, it in enumerate(c["items"]):
            d = " ".join(x for x in (it["qty"], it["spec"], it["used"], it["store"], it["sku"], it["file"].rsplit("/", 1)[-1]) if x)
            idx.append({"t": it["name"], "s": f'Parts, {c["title"]}', "d": d, "h": f'bom/#{c["id"]}-{i}'})
    for n, p in enumerate(D.GUIDE, 1):
        idx.append({"t": p["title"], "s": f"Guide, phase {n}", "d": p["summary"], "h": f'guide/#{p["id"]}'})
        for k, s in enumerate(p["steps"], 1):
            idx.append({"t": s["title"], "s": f'Guide, {p["title"]}, step {k}', "d": html.unescape(re.sub("<[^>]+>", " ", " ".join((s["body"], s.get("tip", ""), s.get("warn", ""))))),
                        "h": f'guide/#{p["id"]}-{k}'})
    for k, v in D.REFERENCE:
        idx.append({"t": k, "s": "Guide, key numbers", "d": v, "h": "guide/#phases"})
    for n, name, f, t, g, _ in D.PLATES:
        idx.append({"t": f"Plate {n}: {name}", "s": "Parts, plates", "d": f"{t} · {g} g", "h": f"bom/#plate-{n}"})
    return idx


def use_size(key):
    """Point the data module and totals at one bed-size variant."""
    global T
    ref, cfg, bom_, guide_, plates, bundles, notice = V.apply(key, type("Base", (), BASE_DATA))
    D.REFERENCE, D.KLIPPER_CFG, D.BOM, D.GUIDE, D.PLATES, D.BUNDLES = ref, cfg, bom_, guide_, plates, bundles
    CUR["size"], CUR["notice"] = key, notice
    T = totals()


def check_links():
    """Stop the build when a picture or manual scene the data names does not exist."""
    names = ["hero"] + [n for _, n in D.STAGE_PICS] + [p[0] for p in D.PHASE_PIC.values()] + ["parts/" + Path(f).stem for f in printed_files()]
    miss = [n for n in names if not (HERE / "img" / f"{n}.webp").exists()]
    if miss:
        raise SystemExit("missing pictures, run `npm run pictures`: " + ", ".join(miss))
    use_size("300")
    if MANUAL:
        ids = {s["id"] for f in (VIEWER / "manual" / "data").glob("*.json") for s in json.loads(f.read_text())["scenes"]}
        steps = {f'{p["id"]}-{k}' for p in D.GUIDE for k in range(1, len(p["steps"]) + 1)}
        bad = [f"{a}: {b}" for a, b in D.STEP_SCENE.items() if a not in steps or b not in ids]
        if bad:
            raise SystemExit("STEP_SCENE points nowhere: " + ", ".join(bad))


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
    shutil.copytree(HERE / "img", assets / "img", dirs_exist_ok=True)
    check_links()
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
        to = "../guide/#klipper" if old == "specs" else "../#files"
        (dest / old / "index.html").write_text(f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={to}">', encoding="utf-8")
    (dest / ".nojekyll").write_text("")
    if (dest / "viewer" / "index.html").exists():
        viewer_page(dest)


def printed_files():
    """Every STL the parts list shows, for both sizes (web/render/render.cjs draws one thumbnail each)."""
    files = []
    for key, _ in V.SIZES:
        use_size(key)
        files += [it["file"] for c in D.BOM for it in c["items"] if it["source"] == "print" and it["file"].endswith(".stl")]
    return sorted(set(files))


if __name__ == "__main__":
    if sys.argv[1] == "--printed-files":
        print(json.dumps(printed_files()))
    else:
        build(Path(sys.argv[1]).resolve())
