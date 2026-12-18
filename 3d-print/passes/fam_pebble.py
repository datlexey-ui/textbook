"""Family J "PEBBLE": 80 x 120 superellipse slab, clamshell tracker (uniform slab, labyrinth seam)."""
from __future__ import annotations
import math
from build123d import *
from passlib import *

LETTER = "J"; NAME = "Pebble"; SIZE = (80.0, 120.0)
LAYOUT = Layout(icon=(0, 27, 30, 24), main=(0, -9, 68, 38), teacher=(0, -44, 58, 13), cap_main=14.5)

A, B, N = 40.0, 60.0, 5.0
SLOT_Y = 49.0
TAG_XY = (0.0, -8.0)
Z_RIDGE_TOP, Z_LID_TOP, Z_GROOVE_TOP = 14.2, 16.2, 14.5
SCREW_XY = [(27, 43), (-27, 43), (27, -43), (-27, -43)]   # filled in finally by _screws()
_cache = {}


def _pts(n=240):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        out.append(Vector(A * math.copysign(abs(c) ** (2 / N), c), B * math.copysign(abs(s) ** (2 / N), s)))
    return out


def outline() -> Sketch:
    if "o" not in _cache:
        sp = Spline(*_pts(), periodic=True)
        _cache["o"] = Sketch(obj=[Face(Wire([sp]))])
    return _cache["o"]


def _ring(d_out, d_in) -> Sketch:
    return offset(outline(), -d_out) - offset(outline(), -d_in)


def _outline_edges(shape, z, tol=0.05):
    return [e for e in shape.edges()
            if abs(e.bounding_box().min.Z - z) < tol and abs(e.bounding_box().max.Z - z) < tol
            and e.bounding_box().size.X > 20]


def _slab(z0, z1):
    return Pos(0, 0, z0) * extrude(outline(), z1 - z0)


def _slot(z0, z1):
    return strap_slot(0, SLOT_Y, z0, z1)


def plate() -> Part:
    s = _slab(0, T_PLATE)
    s = chamfer(_outline_edges(s, 0), 0.5)
    s = chamfer(_outline_edges(s, T_PLATE), 1.0)
    return s - _slot(-0.1, T_PLATE + 0.1)


def _one(p):
    return p if isinstance(p, Part) else Part(p)


def _screws():
    """Move screws inward along the diagonal (0.5 steps) until csk and pilot clear ridge/groove by 1.2."""
    if "s" in _cache:
        return _cache["s"]
    ridge = extrude(_ring(3.0, 4.6), 1.0)
    groove = extrude(_ring(2.7, 4.9), 1.0)
    out = []; log = []
    for (x0, y0) in SCREW_XY:
        L = math.hypot(x0, y0); ux, uy = x0 / L, y0 / L
        k = 0.0
        while True:
            x, y = x0 - ux * k, y0 - uy * k
            c = Pos(x, y, 0) * Cylinder(3.0, 1.0)
            p = Pos(x, y, 0) * Cylinder(2.2, 1.0)
            dc = c.distance_to(groove); dp = p.distance_to(ridge)
            if dc >= 1.2 and dp >= 1.2:
                break
            k += 0.5
        out.append((round(x, 3), round(y, 3)))
        log.append(dict(start=(x0, y0), moved=k, csk_to_groove=round(dc, 2), pilot_to_ridge=round(dp, 2)))
    _cache["s"] = out; _cache["slog"] = log
    return out


def _tray():
    t = _slab(0, Z_SEAT)
    t = chamfer(_outline_edges(t, 0), 0.5)
    ridge = Pos(0, 0, Z_SEAT) * extrude(_ring(3.0, 4.6), Z_RIDGE_TOP - Z_SEAT)
    try:
        ridge = chamfer(_outline_edges(ridge, Z_RIDGE_TOP), 0.3)
    except Exception as e:
        _cache["ridge_chamfer"] = f"failed: {e}"
    t = t + ridge
    t = t - _slot(-0.1, Z_SEAT + 0.1) - tag_seat(*TAG_XY)
    for (x, y) in _screws():
        t = t - insert_pilot(x, y, Z_SEAT)
    return t


def _lid(notice=True):
    l = _slab(Z_SEAT, Z_LID_TOP)
    l = chamfer(_outline_edges(l, Z_LID_TOP), 2.0)
    l = l - Pos(0, 0, Z_SEAT - 0.01) * extrude(_ring(2.7, 4.9), Z_GROOVE_TOP - Z_SEAT + 0.01)
    l = l - _slot(Z_SEAT - 0.1, Z_LID_TOP + 0.1)
    for (x, y) in _screws():
        l = l - csk_hole(x, y, Z_SEAT, Z_LID_TOP)
    if notice:
        l = l - back_text(TRACKER_NOTICE, 4.2, TAG_XY[0], TAG_XY[1], Z_LID_TOP, 0.6, 40)
    return l


def build(role, variant, teacher="Mr. Alex", subject="Science"):
    col = ROLES[role]["color"]
    art, info = front_art(role, teacher, subject, LAYOUT)
    if variant == "plain":
        if 'plate' not in _cache: _cache['plate'] = plate()
        body, white = inlay(_cache['plate'], art)
        return {"parts": {"body": (body, col, True), "white": (white, WHITE, True)},
                "meta": dict(art=info, depth=T_PLATE, slot=[(0, SLOT_Y, SLOT_W, SLOT_H)])}
    scr = _screws()
    if 'tray' not in _cache: _cache['tray'] = _tray(); _cache['lid'] = _lid()
    tray = _cache['tray']
    body, white = inlay(tray, art)
    lid = _cache['lid']
    tag = tag_dummy(*TAG_XY)
    sc = Compound([screw_dummy(x, y, Z_LID_TOP, SCREW_L) for (x, y) in scr], label="screw_dummy")
    return {"parts": {"body": (body, col, True), "white": (white, WHITE, True), "lid": (lid, col, True),
                      "tag_dummy": (tag, "#D9D9D9", False), "screws": (sc, "#8A8D91", False)},
            "meta": dict(pocket=TAG_XY, screws=[(x, y, Z_LID_TOP, SCREW_L) for (x, y) in scr],
                         pilots=[(x, y, Z_SEAT) for (x, y) in scr], lid_print="inner_face_down",
                         depth=Z_LID_TOP, slot=[(0, SLOT_Y, SLOT_W, SLOT_H)], art=info,
                         screw_log=_cache.get("slog"), ridge_chamfer=_cache.get("ridge_chamfer", "ok"))}
