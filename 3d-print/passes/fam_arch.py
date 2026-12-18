"""Family F "ARCH" (80 x 124): arched plate, curved strap slot, twist-lock bayonet tracker lid."""
from __future__ import annotations
import math
from build123d import *
from passlib import *

LETTER = "F"
NAME = "Arch"
SIZE = (80, 124)

# ---------------- layout (front-view boxes)
def _extras(role):
    return Pos(0, -35.5, 0) * SlotOverall(24, 1.2)

LAYOUT = Layout(icon=(0, 25, 30, 24), main=(0, -11, 66, 34), teacher=(0, -47, 60, 12.5),
                cap_main=13.0, extras=_extras)

# ---------------- constants
P = (0.0, -14.0)
ARCH_C = (0.0, 22.0)
R_HOUSE, Z_TOP = 33.0, 16.6
R_BORE, R_GROOVE = 27.3, 29.4
R_LID = 27.0
SCREW_XY = (P[0], P[1] + 22.6)
LOCKED_LUGS = (30, 150, 270)
LUG_W = 20.0


def outline():
    rect = Pos(0, -20) * Rectangle(80, 84)
    rect = fillet(rect.vertices().filter_by_position(Axis.Y, -62.5, -61.5), 14)
    return rect + Pos(*ARCH_C) * Circle(40)


def _slot_sketch():
    a0, a1 = 64.0, 116.0
    rm, w = 32.0, 6.0
    d = math.degrees((w / 2) / rm)           # end-cap centres pulled in so the round ends reach 64/116
    s0, s1 = a0 + d, a1 - d
    ring = Circle(35) - Circle(29)
    pts = [(0, 0)] + [(60 * math.cos(math.radians(s0 + (s1 - s0) * i / 6)),
                       60 * math.sin(math.radians(s0 + (s1 - s0) * i / 6))) for i in range(7)]
    wedge = Polygon(*pts, align=None)
    sec = ring & wedge
    caps = [Pos(rm * math.cos(math.radians(s)), rm * math.sin(math.radians(s))) * Circle(3) for s in (s0, s1)]
    return Pos(*ARCH_C) * (sec + caps[0] + caps[1])


def _plate_solid():
    p = extrude(outline(), T_PLATE)
    p = chamfer(p.edges().filter_by_position(Axis.Z, -0.01, 0.01), 0.5)
    p = chamfer(p.edges().filter_by_position(Axis.Z, T_PLATE - 0.01, T_PLATE + 0.01), 1.0)
    return p


def plate() -> Part:
    return _plate_solid() - Pos(0, 0, -1) * extrude(_slot_sketch(), T_PLATE + 2)


def _wedge(a0, a1, z0, z1, r=60.0, n=8):
    pts = [(0, 0)] + [(r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                       r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    return Pos(P[0], P[1], z0) * extrude(Polygon(*pts, align=None), z1 - z0)


def _revolve(pts, deg=360.0):
    f = Face(Wire.make_polygon([Vector(r, 0, z) for r, z in pts], close=True))
    return Solid.revolve(f, deg, Axis.Z)


def _groove_cutter():
    full = Pos(P[0], P[1], 0) * _revolve([(R_BORE - 0.5, Z_SEAT), (R_GROOVE, Z_SEAT), (R_GROOVE, 14.2),
                                          (R_BORE, 16.3), (R_BORE - 0.5, 16.3)])
    cut = None
    for c in (90, 210, 330):
        sec = full & _wedge(c - 70.5, c + 13, Z_SEAT - 1, Z_TOP + 1)
        gap = (Pos(P[0], P[1], Z_SEAT) * Cylinder(R_GROOVE, Z_TOP - Z_SEAT + 0.5,
               align=(Align.CENTER, Align.CENTER, Align.MIN))) & _wedge(c - 13, c + 13, Z_SEAT - 1, Z_TOP + 1)
        piece = sec + gap
        cut = piece if cut is None else cut + piece
    return cut


def _housing():
    h = Pos(P[0], P[1], T_PLATE) * Cylinder(R_HOUSE, Z_TOP - T_PLATE, align=(Align.CENTER, Align.CENTER, Align.MIN))
    h = chamfer(h.edges().filter_by_position(Axis.Z, Z_TOP - 0.01, Z_TOP + 0.01), 1.5)
    return h


def _body_solid():
    b = _plate_solid() + _housing()
    b = b - (Pos(0, 0, -1) * extrude(_slot_sketch(), T_PLATE + 2))
    b = b - tag_seat(*P)
    b = b - Pos(P[0], P[1], Z_SEAT) * Cylinder(R_BORE, Z_TOP - Z_SEAT + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    b = b - _groove_cutter()
    b = b - insert_pilot(*SCREW_XY, z_top=Z_SEAT)
    return b


def _lid_solid():
    d = Pos(P[0], P[1], Z_SEAT) * Cylinder(R_LID, Z_TOP - Z_SEAT, align=(Align.CENTER, Align.CENTER, Align.MIN))
    d = chamfer(d.edges().filter_by_position(Axis.Z, Z_TOP - 0.01, Z_TOP + 0.01), 0.6)
    lug = _revolve([(26, 12.6), (29, 12.6), (29, 14.35), (27, 16.35), (26, 16.35)], LUG_W)
    for c in LOCKED_LUGS:
        d = d + Pos(P[0], P[1], 0) * Rot(0, 0, c - LUG_W / 2) * lug
    d = d - csk_hole(SCREW_XY[0], SCREW_XY[1], Z_SEAT, Z_TOP)
    d = d - Pos(P[0], P[1], Z_TOP - 1.8) * Box(22, 2.6, 1.9, align=(Align.CENTER, Align.CENTER, Align.MIN))
    d = d - back_text(["ITEM TRACKER"], 3.0, P[0], P[1] + 9, Z_TOP, max_w=36)
    d = d - back_text(["FITTED"], 3.0, P[0], P[1] - 9, Z_TOP, max_w=36)
    return d


def _single(s):
    s = Part(s) if not isinstance(s, Part) else s
    return s


def build(role, variant, teacher="Mr. Alex", subject="Science"):
    art, info = front_art(role, teacher, subject, LAYOUT)
    col = ROLES[role]["color"]
    if variant == "plain":
        body, white = inlay(plate(), art)
        return {"parts": {"body": (body, col, True), "white": (white, WHITE, True)},
                "meta": dict(art=info, depth=T_PLATE, slot=_slot_meta())}
    body, white = inlay(_body_solid(), art)
    lid = _lid_solid()
    scr = Compound([screw_dummy(SCREW_XY[0], SCREW_XY[1], Z_TOP, SCREW_L)], label="screws")
    parts = {"body": (body, col, True), "white": (white, WHITE, True), "lid": (lid, col, True),
             "tag_dummy": (tag_dummy(*P), "#D9D9D9", False), "screws": (scr, "#8A8D91", False)}
    meta = dict(pocket=P, screws=[(SCREW_XY[0], SCREW_XY[1], Z_TOP, SCREW_L)],
                pilots=[(SCREW_XY[0], SCREW_XY[1], Z_SEAT)], depth=Z_TOP, slot=_slot_meta(),
                lid_print="inner_face_down (lugs sit on the bed and taper upward, no overhang)",
                body_print="front_face_down (support-free: groove cone ceiling is 45 deg)",
                mechanism="twist-lock bayonet, 3 lugs, lock screw stops rotation; locked lug centres 30/150/270, entry = +60",
                art=info)
    return {"parts": parts, "meta": meta}


def _slot_meta():
    bb = extrude(_slot_sketch(), 1).bounding_box()
    return [(round(bb.center().X, 2), round(bb.center().Y, 2), round(bb.size.X, 2), round(bb.size.Y, 2))]
