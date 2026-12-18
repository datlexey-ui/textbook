#!/usr/bin/env python3
"""Original design: parametric phone/tablet stand with cable pass-through.
Modelled as a 2D side profile extruded along Z, so it prints lying on its side:
all walls vertical, no supports, layer lines run along the load path."""
import sys, math
from build123d import *

W = 70        # stand width (print height), mm
T = 5         # plate thickness
ANG = 65      # back-rest angle from horizontal, deg
BACK = 105    # back-rest length
BASE = 100    # base depth
LIP = 16      # front lip height
SHELF = 13    # gap between lip and back-rest (fits phone + case)
CABLE = 14    # cable notch width (0 = none)
R = 1.5       # 2D corner rounding

a = math.radians(ANG)
x0 = T + SHELF                                  # back-rest foot
top = (x0 + BACK * math.cos(a), BACK * math.sin(a))
bx = BASE - T                                   # brace foot
bt = (x0 + 0.55 * BACK * math.cos(a), 0.55 * BACK * math.sin(a))  # brace top

def bar(p, q, t):
    dx, dy = q[0] - p[0], q[1] - p[1]; L = math.hypot(dx, dy)
    r = Rectangle(L + t, t).rotate(Axis.Z, math.degrees(math.atan2(dy, dx)))
    return r.translate(((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 0))

prof = (Rectangle(BASE, T, align=Align.MIN)
        + Rectangle(T, LIP, align=Align.MIN)
        + bar((x0, T / 2), top, T)
        + bar((bx, T / 2), bt, T * 0.9))
prof -= Rectangle(BASE * 3, 100, align=(Align.CENTER, Align.MAX))   # flat bottom at y=0
for f in prof.faces(): print(f.bounding_box())

part = extrude(prof, W)
if CABLE:
    part -= Pos(x0 / 2, LIP / 2, W / 2) * Box(x0 + 2, LIP + 2, CABLE)
part = part.clean()
for r in (R, R / 2):
    try:
        part = fillet(part.edges().filter_by(Axis.Z), r); break
    except Exception as e:
        print("fillet", r, "skipped", file=sys.stderr)

out = sys.argv[1] if len(sys.argv) > 1 else "phone_stand.stl"
export_stl(part, out, tolerance=0.02, angular_tolerance=0.1)
bb = part.bounding_box(); print(f"{out}: {bb.size.X:.1f} x {bb.size.Y:.1f} x {bb.size.Z:.1f} mm, vol {part.volume/1000:.1f} cm3")
