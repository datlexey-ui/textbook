#!/usr/bin/env python3
"""Reference AirTag for pictures only (nominal dia 31.9 x 8.0). Model frame: sits on the seat floor at Z=4,
white shell toward the lid. Writes white + steel STLs at the origin (x=y=0)."""
import sys, os
from build123d import *
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
steel = Pos(0, 0, 4.0) * Cylinder(12.9, 2.2, align=(Align.CENTER, Align.CENTER, Align.MIN))
steel = fillet(steel.edges().group_by(Axis.Z)[0], 1.6)
white = Pos(0, 0, 5.2) * Cylinder(15.95, 6.8, align=(Align.CENTER, Align.CENTER, Align.MIN))
white = fillet(white.edges().group_by(Axis.Z)[-1], 3.2)
white = fillet(white.edges().group_by(Axis.Z)[0], 1.0)
export_stl(white, f"{out}/airtag_white.stl", tolerance=0.01, angular_tolerance=0.1)
export_stl(steel, f"{out}/airtag_steel.stl", tolerance=0.01, angular_tolerance=0.1)
print(white.bounding_box(), steel.bounding_box())
m = lambda s: mirror(s, Plane.XY.offset(8.0))   # flipped: steel side toward the cover
export_stl(m(white), f"{out}/airtag_white_flip.stl", tolerance=0.01, angular_tolerance=0.1)
export_stl(m(steel), f"{out}/airtag_steel_flip.stl", tolerance=0.01, angular_tolerance=0.1)
