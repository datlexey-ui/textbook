#!/usr/bin/env python3
"""Printability checks: manifold, bed fit, overhangs, wall thickness, optional slice."""
import argparse, json, subprocess, re, sys, os, tempfile
import numpy as np, trimesh

def walls(m, n=4000, eps=1e-3):
    pts, fi = trimesh.sample.sample_surface_even(m, n, seed=1)
    nrm = m.face_normals[fi]
    o = pts - nrm * eps
    loc, ri, _ = m.ray.intersects_location(o, -nrm, multiple_hits=False)
    d = np.full(len(o), np.inf)
    d[ri] = np.linalg.norm(loc - o[ri], axis=1) + eps
    return d[np.isfinite(d)]

def overhang(m, ang=45.0):
    zmin = m.bounds[0][2]
    nz = m.face_normals[:, 2]
    fz = m.triangles_center[:, 2]
    bad = (nz < -np.cos(np.radians(90 - ang))) & (fz > zmin + 0.2)
    return float(m.area_faces[bad].sum()), float(m.area_faces[bad].sum() / m.area)

def slice_(path, cfg):
    with tempfile.TemporaryDirectory() as td:
        g = os.path.join(td, "o.gcode")
        cmd = ["prusa-slicer", "--export-gcode", "--load", cfg, "-o", g, path]
        r = subprocess.run(cmd, capture_output=True, text=True)
        if r.returncode or not os.path.exists(g):
            return {"ok": False, "err": (r.stderr or r.stdout)[-400:]}
        t = open(g, errors="ignore").read()
        f = lambda k: (re.search(rf"; {re.escape(k)} = (.+)", t) or [None, None])[1]
        return {"ok": True, "layers": t.count(";LAYER_CHANGE"),
                "time": f("estimated printing time (normal mode)"),
                "filament_g": f("total filament used [g]"),
                "filament_mm": f("filament used [mm]")}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("stl"); p.add_argument("--bed", default="256,256,256")
    p.add_argument("--min-wall", type=float, default=0.8)
    p.add_argument("--max-overhang", type=float, default=0.05, help="area fraction >45deg allowed")
    p.add_argument("--slice", metavar="INI"); p.add_argument("--json")
    a = p.parse_args()
    m = trimesh.load(a.stl, force="mesh")
    bed = np.array([float(x) for x in a.bed.split(",")])
    ext = m.extents
    w = walls(m)
    oa, of = overhang(m)
    r = {"file": os.path.basename(a.stl), "tris": len(m.faces),
         "watertight": bool(m.is_watertight), "winding_ok": bool(m.is_winding_consistent),
         "volume_ok": bool(m.is_volume), "bodies": len(m.split(only_watertight=False)),
         "size_mm": [round(x, 2) for x in ext], "fits_bed": bool((ext <= bed).all()),
         "volume_cm3": round(m.volume / 1000, 2),
         "wall_min_mm": round(float(np.percentile(w, 1)), 2), "wall_med_mm": round(float(np.median(w)), 2),
         "overhang_area_frac": round(of, 4)}
    if a.slice: r["slice"] = slice_(a.stl, a.slice)
    chk = {"manifold": r["watertight"] and r["winding_ok"] and r["volume_ok"],
           "bed": r["fits_bed"], "walls": r["wall_min_mm"] >= a.min_wall,
           "overhang": of <= a.max_overhang}
    if a.slice: chk["slice"] = r["slice"]["ok"]
    r["checks"] = chk; r["pass"] = all(chk.values())
    s = json.dumps(r, indent=1); print(s)
    if a.json: open(a.json, "w").write(s)
    sys.exit(0 if r["pass"] else 1)

if __name__ == "__main__": main()
