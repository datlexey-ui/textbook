"""Family H 'CELL': flat-top hexagon pass with frustum-cap tracker."""
from __future__ import annotations
import math
from build123d import *
from passlib import *

LETTER = "H"; NAME = "Cell"; SIZE = (113.2, 98.0)
LAYOUT = Layout(icon=(0, 22, 30, 18), main=(0, -7, 92, 34), teacher=(0, -36.5, 58, 12), cap_main=15.0)

FLATS = 98.0
R_CIRC = FLATS / 2 / math.cos(math.radians(30))
R_FIL = 10.0
SLOT_XY = (0.0, 39.5)
P = (0.0, -3.0)
F_BASE, F_TOP, Z_BASE, Z_TOP = 68.0, 54.0, T_PLATE, 16.6
R_BASE = 6.0
R_TOPF = R_BASE * F_TOP / F_BASE
SCREW_R = 23.5
SCREW_ANG = (60, 180, 300)
PEG_ANG = (0, 120, 240)
PEG_D, PEG_H, PEG_CH = 5.0, 2.0, 0.4
SOCK_D, SOCK_H = 5.5, 2.4
LID_CH = 0.6


def _hex(flats, r):
    R = flats / 2 / math.cos(math.radians(30))
    sk = RegularPolygon(R, 6)
    return fillet(sk.vertices(), r)


def outline() -> Sketch:
    return _hex(FLATS, R_FIL)


def plate() -> Part:
    p = extrude(outline(), T_PLATE)
    p = chamfer(p.edges().filter_by_position(Axis.Z, -0.01, 0.01), 0.5)
    p = chamfer(p.edges().filter_by_position(Axis.Z, T_PLATE - 0.01, T_PLATE + 0.01), 1.0)
    return p - strap_slot(*SLOT_XY)


def _pol(r, a, c=P):
    return (c[0] + r * math.cos(math.radians(a)), c[1] + r * math.sin(math.radians(a)))


def frustum() -> Part:
    w0 = Plane.XY.offset(Z_BASE) * Pos(*P) * _hex(F_BASE, R_BASE)
    w1 = Plane.XY.offset(Z_TOP) * Pos(*P) * _hex(F_TOP, R_TOPF)
    return Solid.make_loft([w0.face().outer_wire(), w1.face().outer_wire()], True)


def _box(z0, z1):
    return Pos(0, 0, (z0 + z1) / 2) * Box(300, 300, z1 - z0)


def parts_raw():
    fr = frustum()
    housing = fr & _box(Z_BASE - 1, Z_SEAT)
    lid = fr & _box(Z_SEAT, Z_TOP + 1)
    lid = chamfer(lid.faces().sort_by(Axis.Z)[-1].edges(), LID_CH)
    body = plate() + housing
    body = body - tag_seat(*P)
    pilots = []; screws = []; pegs = []
    for a in SCREW_ANG:
        x, y = _pol(SCREW_R, a)
        body = body - insert_pilot(x, y, Z_SEAT)
        lid = lid - csk_hole(x, y, Z_SEAT, Z_TOP)
        pilots.append((round(x, 4), round(y, 4), Z_SEAT)); screws.append((round(x, 4), round(y, 4), Z_TOP, SCREW_L))
    for a in PEG_ANG:
        x, y = _pol(SCREW_R, a)
        peg = Pos(x, y, Z_SEAT) * Cylinder(PEG_D / 2, PEG_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
        peg = chamfer(peg.faces().sort_by(Axis.Z)[-1].edges(), PEG_CH)
        body = body + peg
        lid = lid - Pos(x, y, Z_SEAT - 0.01) * Cylinder(SOCK_D / 2, SOCK_H + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    lid = lid - back_text(TRACKER_NOTICE, 3.8, P[0], P[1], Z_TOP, 0.6, 30)
    return body, lid, pilots, screws


def build(role, variant, teacher="Mr. Alex", subject="Science"):
    art, info = front_art(role, teacher, subject, LAYOUT)
    col = ROLES[role]["color"]
    meta = dict(art=info, slot=[(SLOT_XY[0], SLOT_XY[1], SLOT_W, SLOT_H)], size=SIZE)
    if variant == "plain":
        body, white = inlay(plate(), art)
        meta["depth"] = T_PLATE
        return {"parts": {"body": (body, col, True), "white": (white, WHITE, True)}, "meta": meta}
    body, lid, pilots, screws = parts_raw()
    body, white = inlay(body, art)
    tag = tag_dummy(*P)
    sc = Compound([screw_dummy(x, y, z, L) for x, y, z, L in screws])
    meta.update(pocket=P, screws=screws, pilots=pilots, depth=Z_TOP, lid_print="inner_face_down (Z=12.6 face on bed, lid is a frustum so walls lean inward, no supports)")
    return {"parts": {"body": (body, col, True), "white": (white, WHITE, True), "lid": (lid, col, True),
                      "tag_dummy": (tag, "#D9D9D9", False), "screws": (sc, "#8A8D91", False)}, "meta": meta}
