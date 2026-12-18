"""Family T "TAB" (70 x 108): tab-top pass with thick white border, name pill, subject line,
and an AirTag back with a screwed retaining cover (variants window / closed)."""
from __future__ import annotations
from build123d import *
from passlib import *
from passlib import _cap

LETTER = "T"
NAME = "Tab"
SIZE = (70, 108)
VARIANTS = ("plain", "relief", "window", "closed")

ROLE_T = {
    "hall":  dict(lines=["HALL", "PASS"], color="#F29A0B", icon="hall_scene"),
    "boys":  dict(lines=["BOYS\u2019", "BATHROOM"], color="#1F4FB5", icon="man_bars"),
    "girls": dict(lines=["GIRLS\u2019", "BATHROOM"], color="#6B2FA0", icon="woman_bars"),
    "nurse": dict(lines=["NURSE", "PASS"], color="#C62828", icon="plus_frame"),
}
PREF_CAPS = {"hall": [11.5, 11.5], "nurse": [11.5, 11.5], "boys": [10.0, 7.4], "girls": [10.0, 7.4]}

C = (0.0, -8.0)
Z_TOP = 12.6
Z_REC = 9.6
SLOT = (0.0, 47.5, 24.0, 5.5)
PILOTS = [(C[0] + sx * 16.5, C[1] + sy * 16.5) for sx in (-1, 1) for sy in (-1, 1)]
MAIN_BAND = (11.0, 34.0)
MAIN_TOP = 33.5


# ---------------------------------------------------------------- outline
def _body_rr(w=70.0, h=96.0, r=10.0):
    return Pos(0, -6) * RectangleRounded(w, h, r)


def outline() -> Sketch:
    body = _body_rr()
    tab = Pos(0, 48) * Rectangle(40, 12)
    tab = fillet(tab.vertices().filter_by_position(Axis.Y, 53.5, 54.5), 5)
    sk = body + tab
    return _fil_inner(sk)


def _fil_inner(sk):
    vs = [v for v in sk.vertices() if abs(v.Y - 42) < 0.05 and abs(abs(v.X) - 20) < 0.05]
    assert len(vs) == 2, len(vs)
    return fillet(vs, 4)


def _slot_sketch():
    return Pos(SLOT[0], SLOT[1]) * SlotOverall(SLOT[2], SLOT[3])


def _slot_cut(z0=-1.0, z1=13.0):
    return Pos(0, 0, z0) * extrude(_slot_sketch(), z1 - z0)


def _plate_solid(front_chamfer=0.5, back_chamfer=1.0):
    p = extrude(outline(), T_PLATE)
    if front_chamfer:
        p = chamfer(p.edges().filter_by_position(Axis.Z, -0.01, 0.01), front_chamfer)
    if back_chamfer:
        p = chamfer(p.edges().filter_by_position(Axis.Z, T_PLATE - 0.01, T_PLATE + 0.01), back_chamfer)
    return p


def plate() -> Part:
    return _plate_solid() - _slot_cut(-1, 5)


# ---------------------------------------------------------------- front artwork
def _tracked(s, cap, max_w, track, grow=0.0):
    """text_line with extra letter spacing (per glyph) and optional stroke growth; returns (sketch, cap, width)."""
    sk, cap_u, _w = text_line(s, cap, 1e6)
    faces = sorted(sk.faces(), key=lambda fc: fc.center().X)
    out = None
    for i, fc in enumerate(faces):
        g = Sketch(Compound([fc.moved(Location((i * track, 0, 0)))]))
        if grow:
            g = offset(g, grow)
        out = g if out is None else out + g
    bb = out.bounding_box()
    out = out.moved(Location((-bb.center().X, 0, 0)))
    if bb.size.X > max_w:
        k = max_w / bb.size.X
        out, cap_u, bb = out.scale(k), cap_u * k, bb.size.X * k
        return out, cap_u, bb
    return out, cap_u, bb.size.X


def _stack(lines, caps, max_w, top, band_h, gap_k=0.28):
    """Stack text lines (each fitted to max_w) from y=top downwards; scale to fit band_h."""
    k = 1.0
    for _ in range(8):
        made = [text_line(s, c * k, max_w) for s, c in zip(lines, caps)]
        used = [m[1] for m in made]
        g = gap_k * max(used)
        total = sum(used) + g * (len(used) - 1)
        if total <= band_h + 1e-6:
            break
        k *= band_h / total
    y = top
    out = None
    for (sk, c, _w) in made:
        y -= c / 2
        p = sk.moved(Location((0, y, 0)))
        out = p if out is None else out + p
        y -= c / 2 + g
    return out, used, top - total


def front_art(role, teacher, subject):
    r = ROLE_T[role]
    border = Pos(0, -6) * (RectangleRounded(63, 89, 7) - RectangleRounded(63 - 4.4, 89 - 4.4, 7 - 2.2))
    main, used, bottom = _stack(r["lines"], PREF_CAPS[role], 52.0, MAIN_TOP, MAIN_TOP - MAIN_BAND[0])
    ic = icon(r["icon"], 28.0)
    if ic.bounding_box().size.X > 44:
        ic = ic.scale(44 / ic.bounding_box().size.X)
    ic = ic.moved(Location((0, -6, 0)))
    pill = Pos(0, -30.5) * SlotOverall(50, 9.5)
    nm, cap_n, w_n = _tracked(teacher.upper(), 5.2, 42.0, 0.35)
    pill = pill - nm.moved(Location((0, -30.5, 0)))
    sub, cap_s, w_s = _tracked(subject.upper(), 4.2, 30.0, 0.4, 0.05)
    sub = sub.moved(Location((0, -42.5, 0)))
    dx = w_s / 2 + 2.5 + 2.5
    dash = Pos(dx, -42.5) * RectangleRounded(5, 1.1, 0.5) + Pos(-dx, -42.5) * RectangleRounded(5, 1.1, 0.5)
    art = border + main + ic + pill + sub + dash
    info = dict(cap_main=[round(u, 2) for u in used], cap_teacher=[round(cap_n, 2)], cap_subject=round(cap_s, 2),
                main_block_y=(round(bottom, 2), MAIN_TOP), name_w=round(w_n, 2), subject_w=round(w_s, 2),
                icon_bbox=[round(v, 2) for v in (ic.bounding_box().min.X, ic.bounding_box().min.Y,
                                                 ic.bounding_box().max.X, ic.bounding_box().max.Y)])
    return art, info


# ---------------------------------------------------------------- tracker body
def _rim():
    ring = _body_rr() - _body_rr(70 - 7.2, 96 - 7.2, 10 - 3.6)
    r = Pos(0, 0, T_PLATE) * extrude(ring, Z_TOP - T_PLATE)
    return chamfer(r.edges().filter_by_position(Axis.Z, Z_TOP - 0.01, Z_TOP + 0.01), 1.0)


def _tab_block():
    clip = Pos(0, 47) * Rectangle(80, 14)           # y 40..54
    sk = outline() & clip
    blk = Pos(0, 0, T_PLATE) * extrude(sk, 2.0)
    try:
        es = [e for e in blk.edges() if abs(e.center().Z - 6.0) < 0.01 and e.center().Y > 42.5]
        blk = chamfer(es, 1.0)
    except Exception:
        pass
    return blk


def _boss():
    return Pos(C[0], C[1], T_PLATE) * extrude(RectangleRounded(52, 52, 9), Z_TOP - T_PLATE)


def _body_solid(teacher, subject):
    b = _plate_solid(0.5, 0.0)
    b = b + _tab_block() + _rim() + _boss()
    b = b - Pos(C[0], C[1], Z_REC) * extrude(RectangleRounded(46.6, 46.6, 6.3), Z_TOP - Z_REC + 1)
    b = b - tag_seat(C[0], C[1], z_top=Z_REC, depth=7.2)
    for (x, y) in PILOTS:
        b = b - insert_pilot(x, y, z_top=Z_REC, depth=6.2)
    b = b - Pos(C[0], C[1] - 23.2, Z_REC) * Cylinder(5, Z_TOP - Z_REC + 1, align=(Align.CENTER, Align.CENTER, Align.MIN))
    b = b - _slot_cut()
    top, _ = text_block(["ITEM TRACKER", "FITTED"], 52, 99, [4.0, 4.0], gap=0.6)
    bot, _ = text_block([teacher.upper(), subject.upper()], 50, 99, [3.4, 3.4], gap=0.6)
    b = b + Pos(0, 28.5, T_PLATE - 0.01) * extrude(top, 0.61)
    b = b + Pos(0, -43.5, T_PLATE - 0.01) * extrude(bot, 0.61)
    return b


def _lid_solid(variant):
    d = Pos(C[0], C[1], Z_REC) * extrude(RectangleRounded(46, 46, 6), Z_TOP - Z_REC)
    d = chamfer(d.edges().filter_by_position(Axis.Z, Z_TOP - 0.01, Z_TOP + 0.01), 0.5)
    for (x, y) in PILOTS:
        d = d - csk_hole(x, y, Z_REC, Z_TOP)
    d = d - Pos(C[0], C[1], Z_REC - 0.01) * Cylinder(16.3, 11.0 - Z_REC + 0.01, align=(Align.CENTER, Align.CENTER, Align.MIN))
    if variant == "window":
        d = d - Pos(C[0], C[1], 11.0 - 0.01) * Cylinder(12, Z_TOP - 11.0 + 0.02, align=(Align.CENTER, Align.CENTER, Align.MIN))
        d = d - Pos(C[0], C[1], Z_TOP - 0.8) * Cone(12, 12.8, 0.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    else:
        d = d - back_text(TRACKER_NOTICE, 3.0, C[0], C[1], Z_TOP, depth=0.5, max_w=26)
    return d


def _relief(role, art, info):
    body = _plate_solid(0.0, 0.5) - _slot_cut(-1, 5)
    clip = Pos(0, 0, -0.8) * extrude(outline(), 0.8)
    white = (Pos(0, 0, -0.8) * extrude(mirror(art, Plane.YZ), 0.8)) & clip
    white = white - _slot_cut(-1.5, 1)
    return body, white


def build(role, variant, teacher="Mr. Alex", subject="Science"):
    art, info = front_art(role, teacher, subject)
    col = ROLE_T[role]["color"]
    slot = [SLOT]
    if variant == "plain":
        body, white = inlay(plate(), art)
        return {"parts": {"body": (body, col, True), "white": (white, WHITE, True)},
                "meta": dict(art=info, depth=T_PLATE, slot=slot)}
    if variant == "relief":
        body, white = _relief(role, art, info)
        return {"parts": {"body": (body, col, True), "white": (white, WHITE, True)},
                "meta": dict(art=info, depth=4.8, slot=slot, body_print="back_face_down (front up)",
                             front_style="relief", swap_height_mm=4.0)}
    body, white = inlay(_body_solid(teacher, subject), art)
    lid = _lid_solid(variant)
    scr = Compound([screw_dummy(x, y, Z_TOP, 8.0) for (x, y) in PILOTS], label="screws")
    parts = {"body": (body, col, True), "white": (white, WHITE, True), "lid": (lid, col, True),
             "tag_dummy": (tag_dummy(C[0], C[1], z_floor=2.4), "#D9D9D9", False),
             "screws": (scr, "#8A8D91", False)}
    meta = dict(pocket=C, screws=[(x, y, Z_TOP, 8.0) for (x, y) in PILOTS],
                pilots=[(x, y, Z_REC) for (x, y) in PILOTS], pilot_depth=6.2, depth=Z_TOP,
                tag_axial_gap=0.6, tag_radial_gap=0.35, slot=slot, art=info, cover=variant,
                lid_print="outside_face_down", body_print="front_face_down (all walls vertical, no supports)")
    return {"parts": parts, "meta": meta}
