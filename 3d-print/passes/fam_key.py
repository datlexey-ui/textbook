"""Family K "KEY" (84 x 124): bordered hall pass, screw-free bayonet lid with printed spring detent,
opened with a printed teacher key."""
from __future__ import annotations
import math
from build123d import *
from passlib import *

LETTER = "K"
NAME = "Key"
SIZE = (84, 124)

BORDER_OUT = (0, -6, 76, 104, 9.0)     # cx, cy, w, h, R
BORDER_W = 1.3


def _extras(role):
    cx, cy, w, h, r = BORDER_OUT
    outer = Pos(cx, cy) * RectangleRounded(w, h, r)
    inner = Pos(cx, cy) * RectangleRounded(w - 2 * BORDER_W, h - 2 * BORDER_W, r - BORDER_W)
    return outer - inner


LAYOUT = Layout(icon=(0, -5, 30, 24), main=(0, 27, 64, 28), teacher=(0, -42, 58, 13),
                cap_main=13.0, extras=_extras, main3=(0, 25, 66, 32), icon3=(0, -9, 28, 20))

# ---------------- constants (mechanism numbers identical to fam_arch, new centre)
P = (0.0, -10.0)
R_HOUSE, Z_TOP = 33.0, 16.6
R_BORE, R_GROOVE = 27.3, 29.4
R_LID = 27.0
LOCKED_LUGS = (30, 150, 270)
LUG_W = 20.0
SLOT_XY = (0.0, 52.0)

# detent
A_FIX, A_TIP, A_CUT = 195.0, 246.0, 248.7
R_SLIT0, R_SLIT1 = 23.7, 25.0
R_ARM = 27.0
PAD_A0 = 231.0
R_PAD_IN = 21.6
R_JOG0 = 20.3
HOLE_R, HOLE_A, HOLE_D = 24.2, 238.5, 2.6
BARB_R, BARB_A0, BARB_A1, BARB_RAMP0 = 28.1, 240.0, 246.0, 234.0
BARB_Z1 = 14.0
NOTCH = (R_BORE, 28.5, 235.0, 246.5, 14.3)     # r0, r1, a0 (spec 239.5, see report), a1, ztop
SOCKETS = [(14.0, 90.0), (14.0, 200.0), (14.0, 330.0)]
KEY_REL = (23.1, 238.5)
Z_KEY = (Z_TOP, Z_TOP + 6.0)


def _pol(r, a):
    return (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)))


def outline():
    rect = Rectangle(84, 124)
    return fillet(rect.vertices(), 13)


def _plate_solid():
    p = extrude(outline(), T_PLATE)
    p = chamfer(p.edges().filter_by_position(Axis.Z, -0.01, 0.01), 0.5)
    p = chamfer(p.edges().filter_by_position(Axis.Z, T_PLATE - 0.01, T_PLATE + 0.01), 1.0)
    return p


def plate() -> Part:
    return _plate_solid() - strap_slot(SLOT_XY[0], SLOT_XY[1], -1, T_PLATE + 1)


# ---------------- polar helpers, origin = mechanism centre (local frame), Z absolute
def _face(edges):
    return Face(Wire(edges))


def _prism(face, z0, z1):
    return Pos(0, 0, z0) * Solid.extrude(face, Vector(0, 0, z1 - z0))


def sector(r0, r1, a0, a1, z0, z1):
    o = Edge.make_circle(r1, start_angle=a0, end_angle=a1)
    i = Edge.make_circle(r0, start_angle=a0, end_angle=a1)
    l1 = Edge.make_line(Vector(*_pol(r0, a0), 0), Vector(*_pol(r1, a0), 0))
    l2 = Edge.make_line(Vector(*_pol(r0, a1), 0), Vector(*_pol(r1, a1), 0))
    return _prism(_face([o, l1, i, l2]), z0, z1)


def poly(pts, z0, z1):
    return _prism(Face(Wire.make_polygon([Vector(x, y, 0) for x, y in pts], close=True)), z0, z1)


def _revolve(pts, deg=360.0):
    f = Face(Wire.make_polygon([Vector(r, 0, z) for r, z in pts], close=True))
    return Solid.revolve(f, deg, Axis.Z)


def _wedge(a0, a1, z0, z1, r=60.0, n=8):
    pts = [(0, 0)] + [_pol(r, a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    return poly(pts, z0, z1)


def _at_P(s):
    return Pos(P[0], P[1], 0) * s


# ---------------- housing
def _groove_cutter():
    full = _revolve([(R_BORE - 0.5, Z_SEAT), (R_GROOVE, Z_SEAT), (R_GROOVE, 14.2),
                     (R_BORE, 16.3), (R_BORE - 0.5, 16.3)])
    cut = None
    for c in (90, 210, 330):
        sec = full & _wedge(c - 70.5, c + 13, Z_SEAT - 1, Z_TOP + 1)
        gap = Pos(0, 0, Z_SEAT) * Cylinder(R_GROOVE, Z_TOP - Z_SEAT + 0.5, align=(Align.CENTER, Align.CENTER, Align.MIN)) \
            & _wedge(c - 13, c + 13, Z_SEAT - 1, Z_TOP + 1)
        piece = sec + gap
        cut = piece if cut is None else cut + piece
    return cut


def _housing():
    h = Pos(P[0], P[1], T_PLATE) * Cylinder(R_HOUSE, Z_TOP - T_PLATE, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return chamfer(h.edges().filter_by_position(Axis.Z, Z_TOP - 0.01, Z_TOP + 0.01), 1.5)


def _body_solid():
    b = _plate_solid() + _housing()
    b = b - strap_slot(SLOT_XY[0], SLOT_XY[1], -1, T_PLATE + 1)
    b = b - tag_seat(*P)
    b = b - Pos(P[0], P[1], Z_SEAT) * Cylinder(R_BORE, Z_TOP - Z_SEAT + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    b = b - _at_P(_groove_cutter())
    r0, r1, a0, a1, zt = NOTCH
    b = b - _at_P(sector(r0 - 0.05, r1, a0, a1, Z_SEAT, zt))
    return b


# ---------------- lid (local frame, centre at origin)
def _lid_local(flex=0.0):
    """Returns lid solid in local frame. flex>0 returns a Compound with the arm region moved inward."""
    d = Cylinder(R_LID, Z_TOP - Z_SEAT, align=(Align.CENTER, Align.CENTER, Align.MIN)).moved(Location((0, 0, Z_SEAT)))
    d = chamfer(d.edges().filter_by_position(Axis.Z, Z_TOP - 0.01, Z_TOP + 0.01), 0.6)
    lug = _revolve([(26, 12.6), (29, 12.6), (29, 14.35), (27, 16.35), (26, 16.35)], LUG_W)
    for c in LOCKED_LUGS:
        d = d + Rot(0, 0, c - LUG_W / 2) * lug
    # barb
    p0, p1, p2 = _pol(26.5, BARB_RAMP0), _pol(R_ARM, BARB_RAMP0), _pol(BARB_R, BARB_A0)
    p3, p4 = _pol(BARB_R, BARB_A1), _pol(26.5, BARB_A1)
    edges = [Edge.make_line(Vector(*p0, 0), Vector(*p1, 0)), Edge.make_line(Vector(*p1, 0), Vector(*p2, 0)),
             Edge.make_circle(BARB_R, start_angle=BARB_A0, end_angle=BARB_A1),
             Edge.make_line(Vector(*p3, 0), Vector(*p4, 0)),
             Edge.make_circle(26.5, start_angle=BARB_RAMP0, end_angle=BARB_A1)]
    barb = _prism(_face(edges), Z_SEAT, BARB_Z1)
    sel = barb.edges().filter_by_position(Axis.Z, Z_SEAT - 0.01, Z_SEAT + 0.01)
    sel = [e for e in sel if e.geom_type == GeomType.CIRCLE and abs(e.radius - BARB_R) < 1e-6]   # outer arc only (ramp edge too short to chamfer)
    barb = chamfer(sel, 0.6)
    d = d + barb
    # slits
    z0, z1 = Z_SEAT - 0.5, Z_TOP + 0.5
    rm = (R_SLIT0 + R_SLIT1) / 2
    a_cap = A_FIX + math.degrees(0.65 / rm)
    cut = sector(R_SLIT0, R_SLIT1, a_cap, PAD_A0, z0, z1)
    cut += Pos(*_pol(rm, a_cap), z0) * Cylinder(0.65, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    u = (math.cos(math.radians(PAD_A0)), math.sin(math.radians(PAD_A0)))
    v = (-u[1], u[0])
    s0, s1, w = R_JOG0, R_SLIT1, 1.3
    strip = [(s * u[0] + t * v[0], s * u[1] + t * v[1]) for s, t in ((s0, -w), (s1, -w), (s1, 0.0), (s0, 0.0))]
    cut += poly(strip, z0, z1)
    cut += sector(R_JOG0, R_PAD_IN, PAD_A0 - 2.0, A_CUT, z0, z1)
    cut += sector(R_JOG0, R_ARM + 0.1, A_TIP, A_CUT, z0, z1)
    d = d - cut
    # release hole + funnel
    hx, hy = _pol(HOLE_R, HOLE_A)
    d = d - Pos(hx, hy, z0) * Cylinder(HOLE_D / 2, z1 - z0, align=(Align.CENTER, Align.CENTER, Align.MIN))
    d = d - Pos(hx, hy, Z_TOP - 0.9) * Cone(HOLE_D / 2, HOLE_D / 2 + 0.9, 0.9, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # key sockets
    for r, a in SOCKETS:
        x, y = _pol(r, a)
        d = d - Pos(x, y, Z_TOP - 3.0) * Cylinder(2.0, 3.1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    # engraving
    d = d - back_text(["ITEM TRACKER"], 3.0, 0, 9.0, Z_TOP, max_w=34)
    d = d - back_text(["FITTED"], 3.0, 0, -9.0, Z_TOP, max_w=34)
    if not flex:
        return d
    mask = sector(R_SLIT1 - 0.15, 32, 205.0, A_TIP + 0.5, 10, 20) + sector(R_PAD_IN - 0.15, 32, PAD_A0 - 0.1, A_TIP + 0.5, 10, 20)
    arm = d & mask
    base = d - mask
    ux, uy = _pol(1.0, HOLE_A)
    return base, Pos(-flex * ux, -flex * uy, 0) * arm


def _lid_solid():
    return _at_P(_lid_local())


def flexed_lid(flex=1.0):
    base, arm = _lid_local(flex)
    return _at_P(base), _at_P(arm)


# ---------------- key
def _key_solid():
    d = _pol(KEY_REL[0], KEY_REL[1])
    sk = Circle(27.0)
    for i in range(10):                         # thumb-wheel scallops
        sk -= Pos(*_pol(29.5, 36 * i)) * Circle(4.5)
    plate_k = extrude(sk, Z_KEY[1] - Z_KEY[0]).moved(Location((0, 0, Z_KEY[0])))
    plate_k = chamfer(plate_k.edges().filter_by_position(Axis.Z, Z_KEY[1] - 0.01, Z_KEY[1] + 0.01), 1.0)
    k = plate_k
    for r, a in SOCKETS:
        x, y = _pol(r, a)
        pin = Pos(x, y, 13.9) * Cylinder(1.8, 16.7 - 13.9, align=(Align.CENTER, Align.CENTER, Align.MIN))
        pin = chamfer(pin.edges().filter_by_position(Axis.Z, 13.89, 13.91), 0.4)
        k = k + pin
    x, y = d
    k = k + Pos(x, y, 13.2) * Cone(0.5, 1.2, Z_TOP - 13.2, align=(Align.CENTER, Align.CENTER, Align.MIN)) \
        + Pos(x, y, Z_TOP - 0.01) * Cylinder(1.2, 0.1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    return _at_P(k)


def _single(s):
    return Part(s) if not isinstance(s, Part) else s


def build(role, variant, teacher="Mr. Alex", subject="Science"):
    art, info = front_art(role, teacher, subject, LAYOUT)
    col = ROLES[role]["color"]
    if variant == "plain":
        body, white = inlay(plate(), art)
        return {"parts": {"body": (body, col, True), "white": (white, WHITE, True)},
                "meta": dict(art=info, depth=T_PLATE, slot=_slot_meta())}
    body, white = inlay(_body_solid(), art)
    lid = _lid_solid()
    key = _key_solid()
    parts = {"body": (body, col, True), "white": (white, WHITE, True), "lid": (lid, col, True),
             "key": (key, "#2B2F36", True), "tag_dummy": (tag_dummy(*P), "#D9D9D9", False)}
    meta = dict(pocket=P, screws=[], pilots=[], depth=Z_TOP, slot=_slot_meta(),
                lid_print="inner_face_down (Z=12.6 on the bed; lugs and barb sit on the bed; only the 0.6 barb chamfer lip)",
                key_print="upside_down (plate Z=22.6 face on the bed, pins point up; pin tips chamfered 0.4)",
                body_print="front_face_down (support-free)",
                mechanism="screw-free bayonet twist-lock, 3 lugs; in-plane spring arm in lid (195..246 deg) with barb "
                          "that snaps into a housing notch at the locked pose; teacher key: 3 drive pins + cam release "
                          "pin at 242 deg that flexes the arm inward; locked lug centres 30/150/270, entry = +60",
                art=info)
    return {"parts": parts, "meta": meta}


def _slot_meta():
    return [(SLOT_XY[0], SLOT_XY[1], SLOT_W, SLOT_H)]
