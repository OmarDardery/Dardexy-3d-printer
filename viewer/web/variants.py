"""Bed-size variants of the Dardexy build (300 mm default, 200 mm option).

data.py describes the 300 mm build. A variant is a set of numbers; apply() rewrites every string of the 300 data
with the variant's numbers (text substitution, each rule must match or the build fails) and overrides a few BOM
items. The 200 mm numbers match sim/variants.json (option B, 214 mm bed, 209 mm holes): the Z bed holder
STLs (stl/z_axis/z_bed_holder_200.stl, z_bottom_holder_200.stl, z_top_holder_200.stl) are new; every other STL is shared.
"""
import copy

BASE = dict(
    key="300", label="300 mm", fx=460, fy=440, bed=310, hole=240, vx=300, vy=294,
    rail_x=375, rail_y=350, belt_path=1782.6, belt_m=1.90,
    zt=301, zmax=298, up=400, rod=370, screw=351, pan_h=570,
    xmax=305.0, ymax=294.5, mesh_x=276, mesh_y=278, home_x=176.5, home_y=162.36,
)

# 200 mm bed (214 mm MK2b-style plate, 209 mm hole spacing). Option B (chosen by omar): frame shrinks 100 mm in X and Y
# with a redrawn bed arm. Belt path shrinks by 2 x (dX + dY).
BASE["pl"] = dict(holder_front_edge=49.2, holder_rear_edge=84.8,
                  screw_from_front=182.2, front_rod_from_front=62.2, rear_rod_from_rear=97.8, bed_from_side=55.0, bed_from_front=27.2)
V200 = dict(BASE, key="200", label="200 mm")
_dx, _dy = 100, 100
V200.update(
    fx=BASE["fx"] - _dx, fy=BASE["fy"] - _dy, bed=214, hole=209,
    vx=BASE["vx"] - _dx, vy=200,   # print area 200 x 200 (sim/variants.json)
    rail_x=BASE["rail_x"] - _dx, rail_y=BASE["rail_y"] - _dy,
    belt_path=round(BASE["belt_path"] - 2 * (_dx + _dy), 1), belt_m=1.50,
    zt=221, zmax=218, up=320, rod=290, screw=271, pan_h=490,
    xmax=BASE["xmax"] - _dx, ymax=BASE["ymax"] - _dy,
    mesh_x=BASE["mesh_x"] - _dx, mesh_y=BASE["mesh_y"] - _dy,
)
V200["home_x"] = round((V200["vx"] / 2) + 26.5, 2)
# Z part placement from the frame inner faces: cad/z_axis.py placement() (300 values are written into data.py)
V200["pl"] = dict(holder_front_edge=14.7, holder_rear_edge=50.3,
                  screw_from_front=132.2, front_rod_from_front=27.7, rear_rod_from_rear=63.3, bed_from_side=53.0, bed_from_front=25.2)
V200["home_y"] = round((V200["vy"] / 2) + 12.36, 2)

VARIANTS = {"300": BASE, "200": V200}
SIZES = [("300", "300 mm"), ("200", "200 mm")]


def n(v):
    return f"{v:g}"


def rules(v):
    """(old, new) pairs turning the 300 mm text into the variant's text. Longest/most specific first."""
    b = BASE
    top_x, bot_y = v["fx"] - 40, v["fy"] - 40
    r = [
        # key numbers + frame
        ("460 × 440 × 420 mm", f"{v['fx']} × {v['fy']} × {v['up'] + 20} mm"),
        ("300 × 294 × 301 mm", f"{v['vx']} × {v['vy']} × {v['zt']} mm"),
        ("rods 4× 370 mm · screws 2× 351 mm", f"rods 4× {v['rod']} mm · screws 2× {v['screw']} mm"),
        ("Rods: <b>4× 370 mm</b>", f"Rods: <b>4× {v['rod']} mm</b>"),
        ("<b>2× ≈ 351 mm</b>", f"<b>2× ≈ {v['screw']} mm</b>"),
        ("X 375 mm · Y 2× 350 mm at Y −160 … +190", f"X {v['rail_x']} mm · Y 2× {v['rail_y']} mm at Y −160 … +{v['rail_y'] - 160}"),
        ("310 × 310, 240 × 240 holes", f"{v['bed']} × {v['bed']}, {v['hole']} × {v['hole']} holes"),
        (", centred 17.8 mm forward", ", centring to be confirmed"),
        ("expected 240 × 240 on a 310 bed", f"expected {v['hole']} × {v['hole']} on a {v['bed']} bed"),
        ("X −6.25 … 305 · Y 0 … 294.5 · Z 298", f"X −6.25 … {n(v['xmax'])} · Y 0 … {n(v['ymax'])} · Z {v['zmax']}"),
        ("X −6.25 … 305, Y 0 … 294.5, Z max 298", f"X −6.25 … {n(v['xmax'])}, Y 0 … {n(v['ymax'])}, Z max {v['zmax']}"),
        ("176.5, 162.36</code>", f"{n(v['home_x'])}, {n(v['home_y'])}</code>"),
        ("(10,10 → 276,278)", f"(10,10 → {v['mesh_x']},{v['mesh_y']})"),
        ("Total travel ≈ 301 mm (Klipper <code>position_max: 298</code>)", f"Total travel ≈ {v['zt']} mm (Klipper <code>position_max: {v['zmax']}</code>)"),
        # Z part placement (cad/z_axis.py placement())
        ("front edge <b>49.2 mm</b>", f"front edge <b>{v['pl']['holder_front_edge']:.1f} mm</b>"),
        ("rear edge <b>84.8 mm</b>", f"rear edge <b>{v['pl']['holder_rear_edge']:.1f} mm</b>"),
        ("Checks: lead screw centre 182.2 mm from the front face, rods 62.2 mm from the front and 97.8 mm from the rear, X beam ends 48 mm from each side, bed edge 55 mm from the sides and 27.2 mm from the front.",
         f"Checks: lead screw centre {v['pl']['screw_from_front']:.1f} mm from the front face, rods {v['pl']['front_rod_from_front']:.1f} mm from the front and "
         f"{v['pl']['rear_rod_from_rear']:.1f} mm from the rear, X beam ends 48 mm from each side, bed edge {v['pl']['bed_from_side']:.0f} mm from the sides and {v['pl']['bed_from_front']:.1f} mm from the front."),
        # belts
        ("1782.6 mm", f"{n(v['belt_path'])} mm"),
        ("1.90 m", f"{v['belt_m']:.2f} m"),
        # frame cut list (guide)
        ("Cut 2× 440 → <b>420 mm</b> (top X), 2× 500 → <b>420 mm</b> (bottom X) and 1× 500 → <b>420 mm</b> (X beam); one 500 stays spare.",
         f"Cut one piece per member from the kit (13 cuts, one 500 stays spare): top Y 2× <b>{v['fy']} mm</b>, top X 2× <b>{top_x} mm</b>, "
         f"bottom X 2× <b>{top_x} mm</b>, bottom Y 2× <b>{bot_y} mm</b>, uprights 4× <b>{v['up']} mm</b> and the X beam <b>{top_x} mm</b>."),
        ("2020: 500 ×3, 440 ×2", "2020: 500 ×3, 440 ×4, 400 ×6"),
        ("2020: 400 ×4", f"2020: {v['up']} ×4"),
        ("The 4× 400 uprights run full height", f"The 4× {v['up']} uprights run full height"),
        ("(frame 420 tall)", f"(frame {v['up'] + 20} tall)"),
        ("The two <b>440 Y members run through the corners</b>; the two 420 X members fit between them. Outside: 460 × 440.",
         f"The two <b>{v['fy']} Y members run through the corners</b>; the two {top_x} X members fit between them. Outside: {v['fx']} × {v['fy']}."),
        ("2020: 440 ×2", f"2020: {v['fy']} ×2"),
        ("The two <b>420 X members</b> and the two 400 Y members fit between the uprights (stand the uprights on the floor first). Same 460 × 440 outside.",
         f"The two <b>{top_x} X members</b> and the two {bot_y} Y members fit between the uprights (stand the uprights on the floor first). Same {v['fx']} × {v['fy']} outside."),
        ("2020: 420 ×2", f"2020: {top_x} ×2"),
        ("2020: 400 ×2", f"2020: {bot_y} ×2"),
        # rails
        ("Cut 500 → 375 (1×, 15 holes) and 500 → 350 (2×, 14 holes)",
         f"Cut 500 → {v['rail_x']} (1×, {v['rail_x'] // 25} holes) and 500 → {v['rail_y']} (2×, {v['rail_y'] // 25} holes)"),
        ("each 440 mm Y member", f"each {v['fy']} mm Y member"),
        ("MGN12 350 ×2", f"MGN12 {v['rail_y']} ×2"),
        ("Y −160 … +190</b>", f"Y −160 … +{v['rail_y'] - 160}</b>"),
        ("the 420 beam into the joints", f"the {top_x} beam into the joints"),
        ("Then the 375 X rail", f"Then the {v['rail_x']} X rail"),
        ("2020 420 beam", f"2020 {top_x} beam"),
        ("MGN12 375", f"MGN12 {v['rail_x']}"),
        # plates: 15 replaces 8 (Z bed holder), 16 replaces 11 (feet)
        ("17 plates (batches 8–10 ×2)", "15 plates (batch 15 ×2)"),
        ("Batches 1–11", "Batches 1–7, 9, 10, 15, 16"),
        ("Batches 8–10 (Z bed holder, bottom holder, top holder) print twice.", "Batch 15 (200 mm Z bed holder) prints twice and replaces batch 8; batches 9 and 10 hold both 200 mm holders on one plate; batch 16 replaces batch 11."),
        ("Batch 9 ×2", "Batch 9"),
        ("Batch 10 ×2", "Batch 10"),
        ("Batch 11 feet", "Batch 16 feet"),
        ("Batch 8 ×2", "Batch 15 ×2"),
        # enclosure
        ("484 × 496 × 573 mm", f"{v['fx'] + 24} × {v['fy'] + 56} × {v['pan_h'] + 3 + 0} mm"),
        # nozzle brush warning refers to the 300 bed offset
        (" (−1.25 on a 310 mm bed)", ""),
        ("460 mm frame", f"{v['fx']} mm frame"),
        # klipper reference config
        ("position_max: 305.0          # 1.27 mm shy of the +X stop (frame X +156.27)",
         f"position_max: {v['xmax']:.1f}          # stay ~1 mm shy of your measured +X stop"),
        ("position_endstop: 294.5      # +Y stop (frame Y_nozzle +126.71)",
         f"position_endstop: {v['ymax']}      # measure your +Y stop"),
        ("position_max: 294.5", f"position_max: {v['ymax']}"),
        ("# -X stop (frame X -156.25) is 6.25 mm left of bed X 0", "# -X stop is 6.25 mm left of bed X 0 (measure to confirm)"),
        ("home_xy_position: 176.5, 162.36", f"home_xy_position: {n(v['home_x'])}, {n(v['home_y'])}"),
        ("mesh_max: 276, 278           # probe reach: bed X <= 278.8, Y <= 281.7",
         f"mesh_max: {v['mesh_x']}, {v['mesh_y']}           # probe reach: bed X <= {v['xmax'] - 26.2:.1f}, Y <= {v['ymax'] - 12.8:.1f}"),
        ("# Dardexy reference config (Rev 20.6), bed option B (shifted 17.8 mm forward)",
         "# Dardexy reference config (Rev 20.6), 200 mm bed option, numbers from sim/variants.json. Verify every limit on the machine."),
    ]
    return r


def _walk(o, fn):
    if isinstance(o, str):
        return fn(o)
    if isinstance(o, list):
        return [_walk(x, fn) for x in o]
    if isinstance(o, tuple):
        return tuple(_walk(x, fn) for x in o)
    if isinstance(o, dict):
        return {k: _walk(x, fn) for k, x in o.items()}
    return o


def item_overrides(v):
    """BOM lines whose type or notes change, keyed by item name."""
    top_x, bot_y = v["fx"] - 40, v["fy"] - 40
    return {
        "2020, top Y (through corners)": dict(spec=f"{v['fy']} mm", source="make", note="Cut from 440"),
        "2020, top X": dict(spec=f"{top_x} mm", note="Cut from 440"),
        "2020, bottom X (between uprights)": dict(spec=f"{top_x} mm", note="Cut from 400" if v["key"] == "200" else "Cut from 500"),
        "2020, uprights": dict(spec=f"{v['up']} mm", note="Cut from 400" if v["up"] != 400 else ""),
        "2020, bottom Y": dict(spec=f"{bot_y} mm", source="make", note="Cut from 400"),
        "2020, X beam": dict(spec=f"{top_x} mm"),
        "MGN12 linear rail": dict(spec=f"1× {v['rail_x']} + 2× {v['rail_y']} mm"),
        "2020, Z bed X beams": dict(spec="224 mm", note="Both from the spare 500; drill 2× Ø4.5 per beam on the centre line, 7.5 mm from each end"),
        "2020 profile 500 mm, extra": dict(qty="0", note="Not needed: both 224 mm beams fit in the spare 500"),
                "Frame foot, 65 mm": dict(batch=16),
        "Bed insulation mat": dict(spec="3 mm cork or silicone, 214 × 214", note="Under the heated bed; the X beams sit 13 mm below it"),
        "Z bed holder": dict(file="stl/z_axis/z_bed_holder_200.stl", used="Z · 200 mm holder, plate printed twice", batch=15),
        "Z bottom holder": dict(file="stl/z_axis/z_bottom_holder_200.stl", used="Z · 200 mm holder, both on one plate"),
        "Z top holder": dict(file="stl/z_axis/z_top_holder_200.stl", used="Z · 200 mm holder, both on one plate"),
        "M3×8 SHCS": dict(qty="52", buy="5 packs", used="Rails 31 · X-joints 8 · toolhead 11 · door catches 2"),
        "M3×40 SHCS": dict(qty="4", buy="1 pack", used="200 mm bed screws 4", note=""),
        "M4×40 SHCS": dict(name="M3 thumb nut + spring", qty="4", source="buy", store="Counter", spec="Bed levelling, thumb nuts up to Ø18 mm", note="214 MK2b bed has M3 holes; the screws are the M3×40 above"),
        "Heated bed": dict(spec=f"{v['bed']} × {v['bed']}, {v['hole']} × {v['hole']} M4 holes"),
    }


def apply(key, data):
    """Return (reference, klipper_cfg, bom, guide, plates, bundles, notice) for a size key."""
    v = VARIANTS[key]
    ref, cfg, bom, guide = data.REFERENCE, data.KLIPPER_CFG, copy.deepcopy(data.BOM), copy.deepcopy(data.GUIDE)
    plates, bundles = list(data.PLATES), list(data.BUNDLES)
    if key == "300":
        return ref, cfg, bom, guide, plates, bundles, ""
    pairs = rules(v)
    hits = {old: 0 for old, _ in pairs}

    def sub(s):
        for old, new in pairs:
            if old in s:
                hits[old] += s.count(old)
                s = s.replace(old, new)
        return s

    ref, cfg, guide = _walk(ref, sub), sub(cfg), _walk(guide, sub)
    miss = [o for o, c in hits.items() if not c]
    if miss:
        raise SystemExit("variant rules matched nothing (data.py text changed?): " + "; ".join(m[:50] for m in miss))
    ov = item_overrides(v)
    seen = set()
    for c in bom:
        for it in c["items"]:
            if it["name"] in ov:
                key = it["name"]
                it.update(ov[key])
                seen.add(key)
            for f in ("spec", "qty", "note", "used", "buy"):
                it[f] = sub(it[f])
    if seen != set(ov):
        raise SystemExit("BOM overrides matched nothing: " + ", ".join(sorted(set(ov) - seen)))
    # acrylic panels shrink; DXFs for this size are not published yet
    dx, dy = BASE["fx"] - v["fx"], BASE["fy"] - v["fy"]
    panel = {"left side": (496 - dy, v["pan_h"]), "right side": (496 - dy, v["pan_h"]), "rear": (478 - dx, v["pan_h"]),
             "door": (477 - dx, v["pan_h"] - 2), "lid": (484 - dx, 496 - dy)}
    for c in bom:
        for it in c["items"]:
            if it["name"].startswith("Acrylic panel, "):
                w, h = panel[it["name"].split(", ", 1)[1]]
                it.update(spec=f"{w} × {h} mm, 3 mm clear", file=it["file"].replace("dxf/enclosure/", "dxf/enclosure_200/"))
    # 200 mm plates 15/16 replace 8/11; 9 and 10 hold both (shorter) holders on one plate. Sliced (OrcaSlicer 2.3.1, X1C).
    pend = " · time and filament are the 300 mm plate's"
    swap = {8: (15, "Z bed holder ×2 (200 mm)", "Replaces batch 8 · print twice · sliced", "4h 36m", 97),
            9: (9, "Z bottom (200 mm)", "Both bottom holders on one plate · sliced", "8h 01m", 204),
            10: (10, "Z top (200 mm)", "Both top holders on one plate · sliced", "9h 43m", 246),
            11: (16, "Feet (200 mm build)", "Replaces batch 11 · feet ×4" + pend, None, None)}
    plates = [p for p in plates if p[0] not in swap] + [(swap[p[0]][0], swap[p[0]][1], "", swap[p[0]][3] or p[3], swap[p[0]][4] or p[4], swap[p[0]][2])
                                                        for p in data.PLATES if p[0] in swap]
    plates.sort(key=lambda p: p[0])
    bundles = [(n_, p, s, d + " · 300 mm set; swap in the three *_200.stl Z holders") for n_, p, s, d in bundles]
    notice = ("200 mm option: 214 mm plate, 209 mm holes, frame 360 × 340 mm. "
              "Only the three Z holder STLs differ (bed, bottom and top holder; the 2020 X beams are cut to 224 mm); every other printed part is shared with the 300 mm build.")
    return ref, cfg, bom, guide, plates, bundles, notice
