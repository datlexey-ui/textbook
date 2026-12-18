#!/usr/bin/env python3
"""Fit coupon set for the first print-shop order: Grip housing + rail lid (no plate art),
AirTag dummy disc, and an insert pilot block with 4.2 / 4.4 / 4.6 holes (notch marks the 4.2 end)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build123d import *
from passlib import *
import fam_grip as g

def parts():
    r = g.build("hall", "tracker")["parts"]
    box = Pos(0, -14, 0) * Box(60, 68, 40, align=(Align.CENTER, Align.CENTER, Align.MIN))
    housing = (r["body"][0] + r["white"][0]) & box          # one colour, plate stub + housing
    lid = r["lid"][0]
    dummy = Cylinder(TAG_D / 2, TAG_H, align=(Align.CENTER, Align.CENTER, Align.MIN))
    blk = Box(36, 12, 8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    for x, d in ((-11, 4.2), (0, 4.4), (11, 4.6)):
        blk -= insert_pilot(x, 0, 8, d=d)
    blk -= Pos(-18, 0, 0) * Cylinder(1.5, 8, align=(Align.CENTER, Align.CENTER, Align.MIN))
    c = "#C8641B"
    return {"grip_housing": (housing, c, True), "grip_lid": (lid, c, True),
            "tag_dummy_print": (Pos(0, -70, 0) * dummy, c, True), "insert_coupon": (Pos(0, -95, 0) * blk, c, True)}

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    m = export_config(parts(), os.path.join(out, "00_Fit"), "00_Fit_Coupon", dict(note="print lid and housing separately; all single colour"))
    for p in m["parts"]: print(p["label"], p["volume_mm3"])
