"""Family G - TICKET (82 x 126). Admission-ticket stub plate with side notches.
Tracker variant: battery-door style lid, hooked by two tongues, held by two M3 screws."""
from __future__ import annotations
from build123d import *
from passlib import *

LETTER = "G"
NAME = "Ticket"
SIZE = (82.0, 126.0)

HW, HH = 41.0, 63.0
NOTCH_R, NOTCH_Y = 6.0, -31.0
SLOT_Y = 54.0
Z_TOP = 16.6          # lid outside face
DOT_D = 2.4
DOT_XS = [-27 + 6 * i for i in range(10)]


def _dots(role):
    sk = None
    for x in DOT_XS:
        c = Pos(x, NOTCH_Y) * Circle(DOT_D / 2)
        sk = c if sk is None else sk + c
    return sk


LAYOUT = Layout(icon=(0, 31, 30, 23), main=(0, -1, 68, 33), teacher=(0, -46.5, 62, 13),
                cap_main=13.0, extras=_dots)

# lid / housing numbers
LID_C = (0, 6)
LID_W, LID_H, LID_R = 44.0, 56.0, 5.0
REC_W, REC_H, REC_R = 44.8, 56.8, 5.4
HOUS_W, HOUS_Y0, HOUS_Y1, HOUS_R = 52.0, -27.0, 41.0, 9.0
Z_LID0 = Z_SEAT
TONGUE_X = (11.0, -11.0)
TONGUE_W, TONGUE_Y0, TONGUE_Y1, TONGUE_Z1 = 10.0, 34.0, 36.6, 14.6
POCKET_W, POCKET_Y1, POCKET_Z1 = 10.8, 37.3, 14.95
# tilt draft: lid end face (y,z) -> (y,z)
LID_DRAFT = ((34.0, 13.0), (32.6, 16.6))
REC_DRAFT = ((34.4, 13.0), (33.0, 16.6))
SCREWS = [(15.0, -16.0), (-15.0, -16.0)]
TAG_XY = (0.0, 11.0)
TONGUE_ROOT_Y = 32.0   # tongues are rooted inside the lid body


def outline() -> Sketch:
    sk = RectangleRounded(82, 126, 7)
    sk = sk - Pos(HW, NOTCH_Y) * Circle(NOTCH_R) - Pos(-HW, NOTCH_Y) * Circle(NOTCH_R)
    try:
        pts = [v for v in sk.vertices() if abs(abs(v.X) - HW) < 0.01 and abs(v.Y - NOTCH_Y) > 5.9
               and abs(v.Y - NOTCH_Y) < 6.1]
        if len(pts) == 4:
            sk = fillet(pts, 1.5)
    except Exception:
        pass
    return sk


def plate() -> Part:
    p = extrude(outline(), T_PLATE)
    e0 = p.edges().filter_by_position(Axis.Z, -0.01, 0.01)
    p = chamfer(e0, 0.5)
    e1 = p.edges().filter_by_position(Axis.Z, T_PLATE - 0.01, T_PLATE + 0.01)
    p = chamfer(e1, 1.0)
    p = p - strap_slot(0, SLOT_Y, -1, T_PLATE + 1)
    return p


def _rr_solid(w, h, r, cx, cy, z0, z1):
    return Pos(cx, cy, z0) * extrude(RectangleRounded(w, h, r), z1 - z0).moved(Location((0, 0, 0)))


def _box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def _housing():
    hy = (HOUS_Y0 + HOUS_Y1) / 2
    hous = _rr_solid(HOUS_W, HOUS_Y1 - HOUS_Y0, HOUS_R, 0, hy, T_PLATE, Z_TOP)
    top = hous.edges().filter_by_position(Axis.Z, Z_TOP - 0.01, Z_TOP + 0.01)
    hous = chamfer(top, 1.5)
    return hous


def _pockets():
    p = None
    for tx in TONGUE_X:
        b = _box(tx - POCKET_W / 2, tx + POCKET_W / 2, 32.5, POCKET_Y1, Z_SEAT, POCKET_Z1)
        p = b if p is None else p + b
    return p


def _recess_cutter():
    """Recess prism with its +y end slanted: vertical at y=34.4 below z=13, leaning back above."""
    (ya, za), (yb, zb) = REC_DRAFT
    r = Pos(LID_C[0], LID_C[1], Z_SEAT) * extrude(RectangleRounded(REC_W, REC_H, REC_R), Z_TOP - Z_SEAT + 1.0)
    # remove from the cutter everything beyond the slanted plane above z=za (extended to top+1)
    slope = (yb - ya) / (zb - za)
    ztop = Z_TOP + 1.0
    ytop = ya + slope * (ztop - za)
    cutaway = _wedge_pts([(ya, za), (ytop, ztop), (ya + 3, ztop), (ya + 3, za)])
    return r - cutaway


def _wedge_pts(pts, x=60.0):
    with BuildPart() as bp:
        with BuildSketch(Plane.YZ.offset(-x / 2)):
            Polygon(*pts, align=None)
        extrude(amount=x)
    return bp.part


TONGUE_RS = 2.0   # root slope run: tongue top ramps down 45 deg from y=34 toward the lid body
TONGUE_TB = 1.0   # tip bottom 45 deg chamfer (needed so the lid can be hinged in)
TONGUE_TC = 0.0   # tip top chamfer


def _tongues(tc=None, tb=None, rs=None):
    tc = TONGUE_TC if tc is None else tc
    tb = TONGUE_TB if tb is None else tb
    rs = TONGUE_RS if rs is None else rs
    z0, z1, y1 = Z_LID0, TONGUE_Z1, TONGUE_Y1
    pts = [(TONGUE_Y0 - rs, z0), (y1 - tb, z0)]
    if tb > 0:
        pts.append((y1, z0 + tb))
    pts.append((y1, z1 - tc))
    if tc > 0:
        pts.append((y1 - tc, z1))
    pts.append((TONGUE_Y0, z1))
    if rs < z1 - z0:
        pts.append((TONGUE_Y0 - rs, z1 - rs))
    pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
    t = None
    for tx in TONGUE_X:
        with BuildPart() as bp:
            with BuildSketch(Plane.YZ.offset(tx - TONGUE_W / 2)):
                Polygon(*pts, align=None)
            extrude(amount=TONGUE_W)
        t = bp.part if t is None else t + bp.part
    return t


def make_lid(tongue_chamfer=None, lid_draft=None, tb=None, rs=None):
    lid_draft = lid_draft or LID_DRAFT
    lid = Pos(LID_C[0], LID_C[1], Z_LID0) * extrude(RectangleRounded(LID_W, LID_H, LID_R), Z_TOP - Z_LID0)
    top = lid.edges().filter_by_position(Axis.Z, Z_TOP - 0.01, Z_TOP + 0.01)
    lid = chamfer(top, 0.5)
    (ya, za), (yb, zb) = lid_draft
    slope = (yb - ya) / (zb - za)
    ztop = Z_TOP + 1.0
    ytop = ya + slope * (ztop - za)
    lid = lid - _wedge_pts([(ya, za), (ytop, ztop), (ya + 3, ztop), (ya + 3, za)])
    lid = lid + _tongues(tongue_chamfer, tb, rs)
    for (x, y) in SCREWS:
        lid = lid - csk_hole(x, y, Z_LID0, Z_TOP)
    lid = lid - back_text(TRACKER_NOTICE, 3.6, 0, 12, Z_TOP, depth=0.6, max_w=34)
    return lid


def make_body_tracker():
    body = plate() + _housing()
    body = body - _recess_cutter() - _pockets()
    body = body - tag_seat(*TAG_XY)
    for (x, y) in SCREWS:
        body = body - insert_pilot(x, y, Z_SEAT)
    return body


def _solid(p):
    s = p.solids()
    return s[0] if len(s) == 1 else p


def build(role, variant, teacher="Mr. Alex", subject="Science", tongue_chamfer=0.0, lid_draft=None):
    art, info = front_art(role, teacher, subject, LAYOUT)
    col = ROLES[role]["color"]
    if variant == "plain":
        body, white = inlay(plate(), art)
        return {"parts": {"body": (body, col, True), "white": (white, WHITE, True)},
                "meta": dict(depth=T_PLATE, slot=[(0, SLOT_Y, SLOT_W, SLOT_H)], art=info)}
    body, white = inlay(make_body_tracker(), art)
    lid = make_lid(tongue_chamfer, lid_draft)
    tag = tag_dummy(*TAG_XY)
    scr = Compound([screw_dummy(x, y, Z_TOP) for (x, y) in SCREWS], label="screws")
    parts = {"body": (body, col, True), "white": (white, WHITE, True), "lid": (lid, col, True),
             "tag_dummy": (tag, "#D9D9D9", False), "screws": (scr, "#8A8D91", False)}
    meta = dict(pocket=TAG_XY, screws=[(x, y, Z_TOP, SCREW_L) for (x, y) in SCREWS],
                pilots=[(x, y, Z_SEAT) for (x, y) in SCREWS], lid_print="inner_face_down",
                depth=Z_TOP, slot=[(0, SLOT_Y, SLOT_W, SLOT_H)], art=info)
    return {"parts": parts, "meta": meta}
