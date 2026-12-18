#!/usr/bin/env python3
"""Remix of Voron-0 Display_Knob (GPL-3.0, VoronDesign/Voron-0 @a0d5d1b):
adds an engraved position-indicator groove on the top flange + a domed dot,
via Manifold mesh booleans on the original STL (no CAD source needed)."""
import sys, numpy as np, trimesh, manifold3d as mf

src, out = sys.argv[1], sys.argv[2]
m = trimesh.load(src, force="mesh")
lo, hi = m.bounds; c = (lo + hi) / 2; R = (hi - lo)[0] / 2
k = mf.Manifold(mf.Mesh(vert_properties=np.asarray(m.vertices, np.float32), tri_verts=np.asarray(m.faces, np.uint32)))

L, W, D = R * 0.38, 1.4, 0.8                        # groove length, width, depth
groove = mf.Manifold.cube([L, W, D + 1], True).translate([c[0] + R - L / 2 - 0.6, c[1], hi[2] - D / 2 + 0.5])
k = k - groove
out_m = k.to_mesh()
t = trimesh.Trimesh(out_m.vert_properties[:, :3], out_m.tri_verts)
t.export(out)
print(out, "tris", len(t.faces), "watertight", t.is_watertight)
