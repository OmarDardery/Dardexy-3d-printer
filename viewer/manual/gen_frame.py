"""Generate data/frame.json: the Frame part of the 3D scroll manual (300 mm, Rev 20.6).

Coordinates: mm, X right, Y back, Z up, floor Z = 0, frame centred on X/Y = 0.
Every object: id, kind (profile|bracket|screw|tnut), pos, R = [x, y, z] local axes in world space,
and `acts` (scene, order, type in|move|out|len, ...). The JS engine turns scene progress into poses.
"""
import json
import math
from pathlib import Path

OUT = Path(__file__).resolve().parent / "data" / "frame.json"
X_YR, Y_C = 220.0, 210.0          # Y-member centre line X, X-member centre line Y
Z_BOT, Z_TOP = 10.0, 410.0        # centre heights of the bottom / top layers
objs, scenes = [], []
V = lambda *a: [float(x) for x in a]
add = lambda a, b: [x + y for x, y in zip(a, b)]
mul = lambda a, k: [x * k for x in a]
cross = lambda a, b: [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]


def axes_z(z, xhint=(1, 0, 0)):
    """Right-handed local axes with local z = `z`."""
    x = [xhint[i] - z[i] * sum(xhint[j] * z[j] for j in range(3)) for i in range(3)]
    n = math.sqrt(sum(c * c for c in x))
    if n < 1e-6:
        return axes_z(z, (0, 1, 0))
    x = [c / n for c in x]
    return [x, cross(z, x), list(z)]


def scene(sid, title, text, cam_pos, cam_target, check="", part="frame"):
    scenes.append(dict(id=sid, part=part, title=title, text=text, check=check,
                       cam=dict(pos=cam_pos, target=cam_target), counts={}))
    return sid


def obj(oid, kind, pos, R, acts, **kw):
    objs.append(dict(id=oid, kind=kind, pos=pos, R=R, acts=acts, **kw))


def member(oid, axis, centre, length, label, explode, enter_scene, order):
    z = {"x": V(1, 0, 0), "y": V(0, 1, 0), "z": V(0, 0, 1)}[axis]
    R = axes_z(z, (0, 0, 1) if axis != "z" else (1, 0, 0))
    obj(oid, "profile", centre, R,
        [dict(scene="F1", order=len(objs), type="in", frm=V(0, 0, -60)),
         dict(scene=enter_scene, order=order, type="move", frm=explode)],
        length=length, label=label)


def main():
    global objs, scenes
    # ------------------------------------------------------------------ scenes
    S = {}
    S["F1"] = scene("F1", "The frame at a glance",
        "A HyperCube 300 V2 frame, Rev 20.6: <b>460 × 440 × 420 mm</b> outside, 420 × 400 mm inside. 14 pieces of 2020 "
        "from the original kit, joined with corner brackets. No aluminium to buy.",
        V(900, -900, 620), V(0, 0, 200), "Outside 460 × 440 × 420 mm.")
    S["F2"] = scene("F2", "Make the 5 cuts",
        "Cut with a saw, deburr, and re-tap the cut ends if a joint screws into them. "
        "2 × 440 → <b>420</b> (top X), 2 × 500 → <b>420</b> (bottom X), 1 × 500 → <b>420</b> (X beam). "
        "One 500 stays spare.",
        V(330, -1280, 430), V(0, -600, 10), "All five cut pieces measure 420 mm.")
    S["F3"] = scene("F3", "Stand the four uprights",
        "4 × 400 mm uprights stand on the floor at the corners. They run the full height, from the floor to the "
        "underside of the top Y members.", V(750, -700, 320), V(0, 0, 200))
    S["F4"] = scene("F4", "Fit the bottom layer",
        "2 × 420 X members and 2 × 400 Y members fit <b>between</b> the uprights. Each end gets a corner bracket "
        "(2 × M5×8 + 2 × M5 T-nut): 8 joints.", V(650, -600, 250), V(0, 0, 20))
    S["F5"] = scene("F5", "Lay the top Y members across the uprights",
        "The two <b>440 Y members run through the corners</b>: they sit on top of the uprights. Mercury's stepper "
        "mounts and front towers sit on their ends.", V(750, -700, 560), V(0, 0, 400))
    S["F6"] = scene("F6", "Fit the top X members",
        "2 × 420 X members fit between the Y members. The two front joints use corner brackets. The two rear joints "
        "<b>must</b> be tapped-end joints (no corner bracket): the Y bumpers reach Y +199.85.",
        V(700, -650, 560), V(0, 0, 410))
    S["F7"] = scene("F7", "Square the frame",
        "Measure the diagonals on every face. They must be equal before anything else goes on. Loosen, tap square "
        "and re-tighten the brackets if not.", V(1000, -1000, 450), V(0, 0, 200), "Equal diagonals on all six faces.")

    # ------------------------------------------------------------------ cut demo (stock rack, in front of the frame)
    RACK_Y = -640.0
    bars = [("cut_top_x_l", 440, 420, "Top X"), ("cut_top_x_r", 440, 420, "Top X"),
            ("cut_bot_x_l", 500, 420, "Bottom X"), ("cut_bot_x_r", 500, 420, "Bottom X"),
            ("cut_beam", 500, 420, "X beam")]
    for i, (bid, l0, l1, lab) in enumerate(bars):
        y = RACK_Y + i * 28
        R = axes_z(V(1, 0, 0), (0, 0, 1))
        # the -z end stays put: centre moves by (l1-l0)/2 along local z
        obj(bid, "profile", V(0, y, 10), R,
            [dict(scene="F2", order=0, type="in", frm=V(0, 0, -50)),
             dict(scene="F2", order=i + 1, type="len", l0=l0, l1=l1),
             dict(scene="F3", order=0, type="out", to=V(0, 0, -50))],
            length=l0, label=lab)
        off = l0 - l1
        obj(bid + "_off", "profile", V(l1 / 2.0, y, 10), R,
            [dict(scene="F2", order=i + 1, type="in", frm=V(0, 0, 0)),
             dict(scene="F2", order=i + 1, type="out", to=V(0, 0, -120))], length=off, label="offcut", cut=True)
    obj("spare500", "profile", V(0, RACK_Y + 5 * 28 + 10, 10), axes_z(V(1, 0, 0), (0, 0, 1)),
        [dict(scene="F2", order=0, type="in", frm=V(0, 0, -50)), dict(scene="F3", order=0, type="out", to=V(0, 0, -50))],
        length=500, label="Spare 500", dim=True)

    # ------------------------------------------------------------------ members (final positions + exploded offset)
    for sx in (-1, 1):
        for sy in (-1, 1):
            n = ("L" if sx < 0 else "R") + ("F" if sy < 0 else "B")
            member("up_" + n, "z", V(X_YR * sx, Y_C * sy, 200), 400, "Upright 400", V(sx * 160, sy * 160, 0), "F3", 0)
    for sy in (-1, 1):
        n = "F" if sy < 0 else "B"
        member("bx_" + n, "x", V(0, Y_C * sy, Z_BOT), 420, "Bottom X 420", V(0, sy * 140, 0), "F4", 0)
        member("tx_" + n, "x", V(0, Y_C * sy, Z_TOP), 420, "Top X 420", V(0, sy * 140, 120), "F6", 0)
    for sx in (-1, 1):
        n = "L" if sx < 0 else "R"
        member("by_" + n, "y", V(X_YR * sx, 0, Z_BOT), 400, "Bottom Y 400", V(sx * 140, 0, 0), "F4", 1)
        member("ty_" + n, "y", V(X_YR * sx, 0, Z_TOP), 440, "Top Y 440", V(sx * 140, 0, 120), "F5", 0)

    # ------------------------------------------------------------------ joints
    joint_scenes = []


    def bracket_joint(jid, title, text, c, nA, nB, scene_id, cam_off, order0):
        """One corner bracket: plate 1 on the face with normal nA, plate 2 on the face with normal nB."""
        w = cross(nB, nA)
        plates = [(nA, nB), (nB, nA)]           # (plate normal, direction the plate extends)
        sid = scene(scene_id, title, text, add(c, cam_off), c, "Both screws seat flush, brackets square to both members.")
        # T-nuts slide into the slots first, then the bracket, then the screws
        objs_here = []
        for k, (n, d) in enumerate(plates):
            tpos = add(add(c, mul(d, 10)), mul(n, -3))
            obj(f"{jid}_tn{k}", "tnut", tpos, axes_z(n, w), [dict(scene=sid, order=order0 + k, type="in", frm=mul(w, 45))])
        obj(f"{jid}_br", "bracket", c, [w, nB, nA], [dict(scene=sid, order=order0 + 2, type="in", frm=add(mul(nA, 40), mul(nB, 40)))])
        for k, (n, d) in enumerate(plates):
            spos = add(add(c, mul(d, 10)), mul(n, 3))
            obj(f"{jid}_sc{k}", "screw", spos, axes_z(n, w),
                [dict(scene=sid, order=order0 + 3 + k, type="in", frm=mul(n, 28), spin=3)], spec="M5×8")
        return sid


    Z, nZ = V(0, 0, 1), V(0, 0, -1)
    j = 0
    for sy in (-1, 1):
        for sx in (-1, 1):
            cn = ("front" if sy < 0 else "rear") + "-" + ("left" if sx < 0 else "right")
            ins = V(-sx * 110, -sy * 110, 70)
            j += 1
            bracket_joint(f"jb{j}", f"Bottom {cn}: X member to upright",
                          "Slide two M5 T-nuts into the slots, set the bracket in the inside corner and drive 2 × M5×8.",
                          V(210 * sx, 210 * sy, 20), Z, V(-sx, 0, 0), f"F4.{j}", ins, 0)
            j += 1
            bracket_joint(f"jb{j}", f"Bottom {cn}: Y member to upright",
                          "Same again on the Y member: 2 T-nuts, bracket, 2 × M5×8.",
                          V(220 * sx, 200 * sy, 20), Z, V(0, -sy, 0), f"F4.{j}", ins, 0)
    for sy in (-1, 1):
        for sx in (-1, 1):
            cn = ("front" if sy < 0 else "rear") + "-" + ("left" if sx < 0 else "right")
            j += 1
            bracket_joint(f"jt{j}", f"Top {cn}: upright to Y member",
                          "Bracket under the Y member against the upright's inner face: 2 T-nuts, bracket, 2 × M5×8.",
                          V(220 * sx, 200 * sy, 400), nZ, V(0, -sy, 0), f"F5.{j - 8}", V(-sx * 110, -sy * 120, -80), 0)
    for sx in (-1, 1):
        cn = "front-" + ("left" if sx < 0 else "right")
        j += 1
        bracket_joint(f"jx{j}", f"Top {cn}: X member to Y member",
                      "Vertical bracket in the inside corner between the X member's face and the Y member's inner face.",
                      V(210 * sx, -200, 410), V(0, 1, 0), V(-sx, 0, 0), f"F6.{j - 12}", V(-sx * 120, 120, 90), 0)
    for sx in (-1, 1):
        cn = "rear-" + ("left" if sx < 0 else "right")
        j += 1
        sid = scene(f"F6.{j - 12}", f"Top {cn}: tapped-end joint (no bracket)",
                    "The X member's end is tapped. Drive 1 × M5 through the Y member into it. The corner stays clear for the Y bumpers "
                    "(they reach Y +199.85), so no internal bracket here. 1 × M5×30 per joint.",
                    V(-sx * 20 + 230 * sx, 330, 460), V(215 * sx, 210, 410), "Joint closes with no gap.")
        obj(f"jr{j}_sc", "screw", V(230 * sx, 210, 410), axes_z(V(sx, 0, 0), (0, 0, 1)),
            [dict(scene=sid, order=0, type="in", frm=mul(V(sx, 0, 0), 40), spin=5)], spec="M5×30")

    # order scenes: overview, cuts, uprights, bottom, top Y, top X, squaring
    order = ["F1", "F2", "F3", "F4"] + [s["id"] for s in scenes if s["id"].startswith("F4.")] \
        + ["F5"] + [s["id"] for s in scenes if s["id"].startswith("F5.")] \
        + ["F6"] + [s["id"] for s in scenes if s["id"].startswith("F6.")] + ["F7"]
    by_id = {s["id"]: s for s in scenes}
    scenes[:] = [by_id[i] for i in order]
    # the F4/F5/F6 intro scenes carry the members; the .n scenes carry the brackets
    for s in scenes:
        s["counts"] = {}
    for o in objs:
        if o["kind"] == "screw":
            sc = o["acts"][0]["scene"]
            by_id[sc]["counts"][o["spec"]] = by_id[sc]["counts"].get(o["spec"], 0) + 1
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(json.dumps(dict(part=dict(id="frame", title="Frame", summary="2020 frame, 460 × 440 × 420 mm"),
                                   scenes=scenes, objects=objs), separators=(",", ":")))
    print(len(scenes), "scenes,", len(objs), "objects,", sum(1 for o in objs if o["kind"] == "screw"), "screws")


if __name__ == "__main__":
    main()
