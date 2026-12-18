"""Shared design system for the school pass families (F-J).

Units: mm. Model frame (same as the PassLab brief): viewed from the BACK,
+Y up, origin at drawing centre, Z=0 is the front face lying on the bed.
Front artwork is authored in FRONT-VIEW coordinates (x to the reader's right)
and mirrored in X when it is cut into the model, so it reads correctly from
the front. Back engraving is authored directly in model coordinates.
"""
from __future__ import annotations
import json, math, os, re
from dataclasses import dataclass, field
from build123d import *

FONT = "/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf"
if not os.path.exists(FONT):  # fallback named in the brief
    FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
CAP = None  # cap-height / font_size, measured once

# ---- fixed hardware and fit numbers (brief values, all provisional until coupon) ----
T_PLATE = 4.0          # plain plate and tracker front thickness
INLAY = 0.6            # white inlay depth (3 layers at 0.20)
TAG_D, TAG_H = 31.9, 8.0       # Apple nominal envelope
SEAT_D, SEAT_H = 32.6, 8.6     # trial seat: 0.35 radial, 0.6 axial
Z_SEAT = T_PLATE + SEAT_H      # 12.6: top of housing / underside of lid
PILOT_D, PILOT_H = 4.4, 5.6    # heat-set insert pilot (M3, OD5 x 4)
CLR_D, CSK_D, CSK_H = 3.6, 6.0, 1.2
SCREW_L = 8.0
SLOT_W, SLOT_H = 26.0, 6.0
MIN_STROKE = 0.84      # two 0.42 extrusions
WHITE = "#F4F1EA"

ROLES = {
    "hall":  dict(lines=["HALL", "PASS"], color="#C8641B", icon="door", name="Hall"),
    "boys":  dict(lines=["BOYS\u2019", "BATHROOM", "PASS"], color="#1F4FB5", icon="man", name="Boys"),
    "girls": dict(lines=["GIRLS\u2019", "BATHROOM", "PASS"], color="#6B2FA0", icon="woman", name="Girls"),
    "nurse": dict(lines=["NURSE", "PASS"], color="#0F7B55", icon="plus", name="Nurse"),
}


# ------------------------------------------------------------------ text
def _cap():
    global CAP
    if CAP is None:
        bb = Text("H", 10, font_path=FONT).bounding_box()
        CAP = bb.size.Y / 10
    return CAP


def text_line(s: str, cap_h: float, max_w: float, track: float = 0.0):
    """One centred line. Returns (sketch, cap_h_used, width). Shrinks to fit max_w."""
    fs = cap_h / _cap()
    t = Text(s, fs, font_path=FONT)
    bb = t.bounding_box()
    if bb.size.X > max_w:
        k = max_w / bb.size.X
        cap_h *= k
        t = Text(s, fs * k, font_path=FONT)
        bb = t.bounding_box()
    # centre on the bbox in x; put the cap band (baseline..cap) centred on y=0
    hb = Text("H", cap_h / _cap(), font_path=FONT).bounding_box()
    t = t.moved(Location((-bb.center().X, -hb.center().Y, 0)))
    return t, cap_h, bb.size.X


def text_block(lines, box_w, box_h, caps, gap=0.42):
    """Stack lines to fill a box centred on the origin.
    caps: preferred cap height per line (relative weights + upper bounds).
    Returns (sketch, [cap heights used])."""
    k = 1.0
    for _ in range(6):
        made = [text_line(s, c * k, box_w) for s, c in zip(lines, caps)]
        used = [m[1] for m in made]
        g = gap * max(used)
        total = sum(used) + g * (len(used) - 1)
        if total <= box_h + 1e-6:
            break
        k *= box_h / total
    y = total / 2
    parts = []
    for (sk, c, _w) in made:
        y -= c / 2
        parts.append(sk.moved(Location((0, y, 0))))
        y -= c / 2 + g
    out = parts[0]
    for p in parts[1:]:
        out = out + p
    return out, used


# ------------------------------------------------------------------ icons (unit height, centred)
def _rr(w, h, r):
    return RectangleRounded(w, h, min(r, w / 2 - 1e-3, h / 2 - 1e-3))


def icon(name: str, h: float):
    if name == "plus":
        a, b = 1.0, 0.34
        sk = _rr(a, b, 0.05) + _rr(b, a, 0.05)
    elif name == "man":
        head = Pos(0, 0.385) * Circle(0.115)
        torso = Pos(0, 0.04) * _rr(0.50, 0.40, 0.09)
        legs = Pos(-0.105, -0.30) * _rr(0.17, 0.40, 0.04) + Pos(0.105, -0.30) * _rr(0.17, 0.40, 0.04)
        sk = head + torso + legs
    elif name == "woman":
        head = Pos(0, 0.385) * Circle(0.115)
        dress = make_hull((Pos(0, 0.19) * _rr(0.30, 0.10, 0.045) + Pos(0, -0.18) * _rr(0.66, 0.08, 0.035)).edges())
        legs = Pos(-0.10, -0.33) * _rr(0.13, 0.34, 0.04) + Pos(0.10, -0.33) * _rr(0.13, 0.34, 0.04)
        sk = head + dress + legs
    elif name == "door":
        s = 0.15  # stroke
        W, H = 0.60, 1.0
        frame = Pos(-0.20, 0) * (_rr(W, H, 0.08) - _rr(W - 2 * s, H - 2 * s, 0.02))
        gap = Pos(-0.20 + W / 2, 0) * Rectangle(3 * s, 0.56)        # open the right jamb
        shaft = Pos(0.08, 0) * Rectangle(0.46, 0.17)
        head = make_face(Polyline((0.27, 0.27), (0.56, 0.0), (0.27, -0.27), close=True))
        sk = (frame - gap) + shaft + head
    elif name in ("man_bars", "woman_bars"):
        fig = icon(name.split("_")[0], 1.0)
        bar = _rr(0.055, 0.86, 0.027)
        sk = fig + Pos(-0.52, 0) * bar + Pos(0.52, 0) * bar
    elif name == "plus_frame":
        sk = (_rr(1.0, 1.0, 0.20) - _rr(0.84, 0.84, 0.13)) + _rr(0.56, 0.19, 0.03) + _rr(0.19, 0.56, 0.03)
    elif name == "hall_scene":
        s_ = 0.075                                   # stroke
        frame = Pos(0, 0.06) * (Rectangle(0.50, 0.88) - Pos(0, -s_ / 2) * Rectangle(0.50 - 2 * s_, 0.88 - s_))
        leaf = make_face(Polyline((0.06, 0.40), (0.25 - s_, 0.44), (0.25 - s_, -0.38), (0.06, -0.30), close=True))
        leaf -= Pos(0.105, 0.03) * Circle(0.032)     # knob
        def locker(sgn):
            q = make_face(Polyline((sgn * 0.34, 0.34), (sgn * 0.62, 0.42), (sgn * 0.62, -0.50), (sgn * 0.34, -0.33), close=True))
            for k in (0.43, 0.53):                   # door gaps
                q -= make_face(Polyline((sgn * (k - 0.022), 0.5), (sgn * (k + 0.022), 0.5), (sgn * (k + 0.022), -0.6), (sgn * (k - 0.022), -0.6), close=True))
            return q
        floor = make_face(Polyline((-0.25, -0.40), (0.25, -0.40), (0.40, -0.50), (-0.40, -0.50), close=True))
        floor -= Pos(0, -0.45) * Rectangle(0.045, 0.2)
        sk = frame + leaf + locker(1) + locker(-1) + floor
    else:
        raise ValueError(name)
    bb = sk.bounding_box()
    sk = sk.moved(Location((-bb.center().X, -bb.center().Y, 0)))
    return sk.scale(h / bb.size.Y)


# ------------------------------------------------------------------ front artwork
@dataclass
class Layout:
    """Boxes in FRONT-VIEW coords: (cx, cy, w, h)."""
    icon: tuple
    main: tuple
    teacher: tuple
    cap_main: float = 13.0
    cap_teacher: float = 4.6
    cap_subject: float = 4.0
    extras: object = None           # optional callable(role) -> Sketch of accents
    main3: tuple | None = None      # optional different main box for 3-line roles
    icon3: tuple | None = None


def front_art(role: str, teacher: str, subject: str, lay: Layout):
    r = ROLES[role]
    three = len(r["lines"]) == 3
    mb = lay.main3 if (three and lay.main3) else lay.main
    ib = lay.icon3 if (three and lay.icon3) else lay.icon
    caps = [lay.cap_main, lay.cap_main * 0.62, lay.cap_main * 0.62] if three else [lay.cap_main] * 2
    main, used = text_block(r["lines"], mb[2], mb[3], caps)
    art = main.moved(Location((mb[0], mb[1], 0)))
    ic = icon(r["icon"], ib[3])
    if ic.bounding_box().size.X > ib[2]:
        ic = ic.scale(ib[2] / ic.bounding_box().size.X)
    art = art + ic.moved(Location((ib[0], ib[1], 0)))
    tb = lay.teacher
    tch, used_t = text_block([teacher.upper(), subject.upper()], tb[2], tb[3],
                             [lay.cap_teacher, lay.cap_subject], gap=0.55)
    art = art + tch.moved(Location((tb[0], tb[1], 0)))
    if lay.extras:
        art = art + lay.extras(role)
    info = dict(cap_main=[round(u, 2) for u in used], cap_teacher=[round(u, 2) for u in used_t])
    return art, info


def inlay(plate: Part, art, depth: float = INLAY):
    """Split a plate (front at Z=0) into body + flush white inlay. art is front-view."""
    art_m = mirror(art, Plane.YZ)
    white = extrude(art_m, depth) & plate
    body = plate - white
    return body, white


# ------------------------------------------------------------------ primitives in model coords
def slot2d(w=SLOT_W, h=SLOT_H):
    return SlotOverall(w, h)


def strap_slot(x=0.0, y=0.0, z0=0.0, z1=T_PLATE, w=SLOT_W, h=SLOT_H):
    return Pos(x, y, z0) * extrude(slot2d(w, h), z1 - z0)


def tag_seat(x, y, z_top=Z_SEAT, d=SEAT_D, depth=SEAT_H):
    return Pos(x, y, z_top - depth) * Cylinder(d / 2, depth, align=(Align.CENTER, Align.CENTER, Align.MIN))


def tag_dummy(x, y, z_floor=T_PLATE):
    """Non-printing device envelope sitting on the seat floor."""
    return Pos(x, y, z_floor) * Cylinder(TAG_D / 2, TAG_H, align=(Align.CENTER, Align.CENTER, Align.MIN))


def insert_pilot(x, y, z_top=Z_SEAT, d=PILOT_D, depth=PILOT_H):
    return Pos(x, y, z_top - depth) * Cylinder(d / 2, depth, align=(Align.CENTER, Align.CENTER, Align.MIN))


def csk_hole(x, y, z_bot, z_top):
    """Clearance bore with a 90 deg countersink opening at z_top."""
    bore = Pos(x, y, z_bot - 0.01) * Cylinder(CLR_D / 2, z_top - z_bot + 0.02,
                                              align=(Align.CENTER, Align.CENTER, Align.MIN))
    cone = Pos(x, y, z_top - CSK_H) * Cone(CLR_D / 2, CSK_D / 2, CSK_H,
                                           align=(Align.CENTER, Align.CENTER, Align.MIN))
    return bore + cone


def screw_dummy(x, y, z_head_top, length=SCREW_L):
    """DIN 965 style M3 envelope, head flush at z_head_top, pointing -Z."""
    head = Pos(x, y, z_head_top - CSK_H) * Cone(1.5, 2.8, CSK_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    shank = Pos(x, y, z_head_top - length) * Cylinder(1.5, length - CSK_H,
                                                      align=(Align.CENTER, Align.CENTER, Align.MIN))
    return head + shank


def back_text(lines, cap, x, y, z_top, depth=0.6, max_w=40, rot=0):
    """Engraving tool for an outside back face at z_top. Readable from the back."""
    blk, _ = text_block(lines, max_w, 99, [cap] * len(lines), gap=0.6)
    blk = Rot(0, 0, rot) * blk
    return Pos(x, y, z_top - depth) * extrude(blk, depth + 0.01)


TRACKER_NOTICE = ["ITEM", "TRACKER", "FITTED"]


# ------------------------------------------------------------------ export
def safe(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9_-]+", "_", s).strip("_")


def export_config(parts: dict, outdir: str, name: str, meta: dict | None = None):
    """parts: {label: (Part, hex colour, printable bool)}. Writes STEP + STL per part,
    one multipart 3MF of printable parts (shared origin) and a manifest."""
    os.makedirs(outdir, exist_ok=True)
    man = dict(name=name, parts=[], meta=meta or {})
    mesher = Mesher()
    for label, (shape, col, printable) in parts.items():
        base = f"{name}__{label}"
        export_step(shape, os.path.join(outdir, base + ".step"))
        export_stl(shape, os.path.join(outdir, base + ".stl"), tolerance=0.02, angular_tolerance=0.2)
        if printable:
            shape.label = label
            shape.color = Color(col)
            mesher.add_shape(shape, linear_deflection=0.02, angular_deflection=0.2)
        man["parts"].append(dict(label=label, color=col, printable=printable, stl=base + ".stl",
                                 step=base + ".step", volume_mm3=round(shape.volume, 1)))
    mesher.write(os.path.join(outdir, name + ".3mf"))
    with open(os.path.join(outdir, name + ".json"), "w") as f:
        json.dump(man, f, indent=1)
    return man
