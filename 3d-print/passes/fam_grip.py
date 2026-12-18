"""Family I  GRIP: 90 x 140 pass with a carry handle opening and a raised grip bead."""
from __future__ import annotations
from passlib import *

LETTER = "I"; NAME = "Grip"; SIZE = (90, 140)

W, H, R = 90.0, 140.0, 18.0
OPEN_W, OPEN_H, OPEN_Y = 60.0, 22.0, 46.0
BEAD_OFF = 5.0
BEAD_Z0, BEAD_Z1 = T_PLATE, 6.5


def _rule(role):
    return Pos(0, -45.5) * SlotOverall(28, 1.2)


LAYOUT = Layout(icon=(0, 19, 34, 24), main=(0, -19, 76, 42), teacher=(0, -56.5, 64, 13),
                cap_main=17.0, extras=_rule)

# ---- tracker numbers
HX, HY0, HY1, HZ1 = 26.0, -44.0, 16.0, 16.6
LID_Z0, LID_Z1 = Z_SEAT, 16.6
CH_HW0 = 22.25          # channel half width at Z=12.6 (normal gap 0.177)
LID_HW0 = 22.0
SEAT_XY = (0.0, -16.0)
SCREW_XY = (0.0, 9.0)


def outline():
    return RectangleRounded(W, H, R)


def plate():
    p = extrude(outline(), T_PLATE)
    p = chamfer(p.edges().filter_by_position(Axis.Z, -0.01, 0.01), 0.5)
    p = chamfer(p.edges().filter_by_position(Axis.Z, T_PLATE - 0.01, T_PLATE + 0.01), 1.0)
    p = p - strap_slot(0, OPEN_Y, -1, T_PLATE + 1, OPEN_W, OPEN_H)
    f = p.edges().filter_by_position(Axis.Z, -0.01, 0.01).filter_by_position(Axis.Y, 30, 62)
    return chamfer(f, 0.5)


def bead():
    ring = extrude(SlotOverall(OPEN_W + 2 * BEAD_OFF, OPEN_H + 2 * BEAD_OFF) - SlotOverall(OPEN_W, OPEN_H),
                   BEAD_Z1 - BEAD_Z0)
    ring = chamfer(ring.edges().filter_by_position(Axis.Z, BEAD_Z1 - BEAD_Z0 - 0.01, BEAD_Z1 - BEAD_Z0 + 0.01), 1.0)
    return Pos(0, OPEN_Y, BEAD_Z0) * ring


def _prism_yz(pts, half=60):
    return extrude(Plane.YZ * Polygon(*pts, align=None), half, both=True)


def _prism_xz(pts, half=100):
    return extrude(Plane.XZ * Polygon(*pts, align=None), half, both=True)


def housing():
    h = Pos(0, (HY0 + HY1 + 10) / 2, T_PLATE) * extrude(RectangleRounded(2 * HX, HY1 + 10 - HY0, 6.0), HZ1 - T_PLATE)
    h = chamfer(h.edges().filter_by_position(Axis.Z, HZ1 - 0.01, HZ1 + 0.01), 2.0)
    return h & Pos(0, (HY0 + HY1) / 2, 10) * Box(2 * HX + 2, HY1 - HY0, 30)


def channel():
    e = 1.0  # extend beyond top and open end
    yz = _prism_yz([(-40.25, LID_Z0), (HY1 + 5, LID_Z0), (HY1 + 5, HZ1 + e), (-36.25 + e, HZ1 + e)])
    hw_top = CH_HW0 - (HZ1 + e - LID_Z0)
    xz = _prism_xz([(-CH_HW0, LID_Z0), (CH_HW0, LID_Z0), (hw_top, HZ1 + e), (-hw_top, HZ1 + e)])
    return yz & xz


def lid(role):
    c = 0.5
    yz = _prism_yz([(-40.0, LID_Z0), (HY1, LID_Z0), (HY1, LID_Z1 - c), (HY1 - c, LID_Z1), (-36.0, LID_Z1)])
    hw1 = LID_HW0 - (LID_Z1 - LID_Z0)
    xz = _prism_xz([(-LID_HW0, LID_Z0), (LID_HW0, LID_Z0), (hw1, LID_Z1), (-hw1, LID_Z1)])
    l = yz & xz
    for gy in (1.5, -1.0, -3.5):
        l = l - Pos(0, gy, LID_Z1 - 0.6) * Box(14, 1.2, 1.0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    l = l - csk_hole(*SCREW_XY, LID_Z0, LID_Z1)
    l = l - back_text(TRACKER_NOTICE, 3.6, 0, -18, LID_Z1, 0.6, 30)
    return l


def _one(shape):
    s = shape.solids()
    return s[0] if len(s) == 1 else shape


def build(role, variant, teacher="Mr. Alex", subject="Science"):
    col = ROLES[role]["color"]
    base = plate() + bead()
    meta = dict(slot=[(0, OPEN_Y, OPEN_W, OPEN_H)], depth=BEAD_Z1)
    if variant == "tracker":
        base = base + housing()
        base = base - channel() - tag_seat(*SEAT_XY) - insert_pilot(*SCREW_XY, LID_Z0)
        meta["depth"] = HZ1
    art, info = front_art(role, teacher, subject, LAYOUT)
    body, white = inlay(base, art)
    body = _one(body)
    meta["art"] = info
    parts = {"body": (body, col, True), "white": (white, WHITE, True)}
    if variant == "tracker":
        parts["lid"] = (_one(lid(role)), col, True)
        parts["tag_dummy"] = (tag_dummy(*SEAT_XY), "#D9D9D9", False)
        parts["screws"] = (Compound([screw_dummy(*SCREW_XY, LID_Z1, SCREW_L)]), "#8A8D91", False)
        meta.update(pocket=SEAT_XY, screws=[(*SCREW_XY, LID_Z1, SCREW_L)], pilots=[(*SCREW_XY, LID_Z0)],
                    lid_print="inner_face_down (Z=12.6 wide face on bed, 45deg dovetail sides/lead, no supports)")
    meta["variant"] = variant
    return dict(parts=parts, meta=meta)
