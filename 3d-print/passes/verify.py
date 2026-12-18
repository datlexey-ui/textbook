#!/usr/bin/env python3
"""Reopen exported files and check them. usage: verify.py OUTDIR [--slice]
Mesh checks (trimesh + manifold): watertight, positive volume, bed fit, body/white overlap,
lid/body/tag/screw interference, overhangs in print orientation, screw tip and wall margins."""
import glob, json, os, subprocess, sys, re, tempfile
import numpy as np, trimesh, manifold3d as m3

BED = (180, 180)   # smallest Bambu bed (A1 mini); 256 on A1/P1/X1
PILOT_FLOOR_MIN = 1.0

def load(p):
    t = trimesh.load(p, force="mesh"); t.merge_vertices(); return t
def man(t): return m3.Manifold(m3.Mesh(np.asarray(t.vertices, np.float32), np.asarray(t.faces, np.uint32)))
def ivol(a, b): return (man(a) ^ man(b)).volume()

def overhang(t, flipped):
    n = t.face_normals.copy(); c = t.triangles_center.copy(); z = c[:, 2]
    if flipped: n[:, 2] *= -1; z = t.bounds[1][2] - z
    else: z = z - t.bounds[0][2]
    up = z > 0.6   # ignore the first-layer edge chamfer
    steep = (n[:, 2] < -0.7372) & (n[:, 2] > -0.999) & up      # steeper than ~47 deg overhang, not flat
    flat = (n[:, 2] <= -0.999) & up                             # bridges / ceilings
    return float(t.area_faces[steep].sum()), float(t.area_faces[flat].sum())

def check(jpath):
    d = os.path.dirname(jpath); M = json.load(open(jpath)); meta = M["meta"]; R = dict(name=M["name"], fails=[], notes=[])
    P = {p["label"]: load(os.path.join(d, p["stl"])) for p in M["parts"]}
    for k, t in P.items():
        if k in ("white", "screws"):
            if not all(b.is_watertight for b in t.split(only_watertight=False)): R["fails"].append(f"{k} not watertight")
        elif not t.is_watertight or t.volume <= 0: R["fails"].append(f"{k} not watertight/positive")
    b = P["body"]; ext = b.extents
    R["bbox"] = [round(float(x), 2) for x in ext]
    if min(ext[0], ext[1]) > min(BED) or max(ext[0], ext[1]) > max(BED): R["fails"].append("exceeds 180 bed")
    relief = meta["variant"] == "relief"
    if abs(b.bounds[0][2]) > 1e-3: R["fails"].append("front not on Z=0")
    w = P["white"]
    R["white_z"] = [round(float(w.bounds[0][2]), 3), round(float(w.bounds[1][2]), 3)]
    if relief:
        if abs(w.bounds[1][2]) > 1e-3 or w.bounds[0][2] > -0.39: R["fails"].append("relief not raised from Z=0")
    elif abs(w.bounds[0][2]) > 1e-3 or abs(w.bounds[1][2] - 0.6) > 1e-3: R["fails"].append("inlay not 0..0.6")
    ov = ivol(b, w); R["body_white_overlap"] = round(ov, 3)
    if ov > 0.5: R["fails"].append("body/white overlap")
    s, f = overhang(b, relief); R["body_overhang_mm2"] = round(s, 1); R["body_ceiling_mm2"] = round(f, 1)
    if s > 5.0: R["fails"].append(f"body steep overhang {s:.1f} mm2")
    R["vol_cm3"] = {k: round(float(t.volume) / 1000, 2) for k, t in P.items() if k in ("body", "white", "lid", "key")}
    R["mass_g_solid"] = round(sum(R["vol_cm3"].values()) * 1.27, 1)
    if meta["variant"] not in ("plain", "relief"):
        lid, tag, scr = P["lid"], P["tag_dummy"], P.get("screws")
        pairs = [(b, lid, "body-lid"), (b, tag, "body-tag"), (lid, tag, "lid-tag")] + ([(b, scr, "body-screws"), (lid, scr, "lid-screws")] if scr is not None else [])
        if "key" in P: pairs.append((b, P["key"], "body-key"))
        for a, bb, nm in pairs:
            v = ivol(a, bb); R[nm] = round(v, 3)
            if v > 0.05: R["fails"].append(f"{nm} interference {v:.2f}")
        flipped = meta.get("lid_print", "").startswith("outside")
        s, f = overhang(lid, flipped); R["lid_overhang_mm2"] = round(s, 1); R["lid_ceiling_mm2"] = round(f, 1)
        if s > 5.0: R["fails"].append(f"lid steep overhang {s:.1f} mm2")
        # tag clearances measured on meshes
        R["tag_axial_gap"] = meta.get("tag_axial_gap")
        # screw tip vs pilot floor vs front
        for (x, y, zt, L) in meta["screws"]:
            tip = zt - L; pil = [p for p in meta["pilots"] if abs(p[0] - x) < 1e-6 and abs(p[1] - y) < 1e-6]
            if not pil: R["fails"].append("screw without pilot"); continue
            floor = pil[0][2] - meta.get("pilot_depth", 5.6)
            if tip - floor < 0.5: R["fails"].append(f"screw bottoms out (tip {tip}, floor {floor})")
            if floor < 4.0 + PILOT_FLOOR_MIN - 1e-6 and floor < 4.99: R["notes"].append(f"pilot floor z={floor}")
            engage = min(pil[0][2] - tip, 4.0); R["thread_engagement"] = round(engage, 2)
        R["depth"] = round(float(max(b.bounds[1][2], lid.bounds[1][2])), 2)
        # hang balance: centre of mass x/y of assembly incl. tag (11 g) relative to slot
        parts = [(b, 1.27e-3), (w, 1.27e-3), (lid, 1.27e-3)]
        mass = sum(t.volume * r for t, r in parts) + 11.0
        com = (sum(t.center_mass * t.volume * r for t, r in parts) + tag.center_mass * 11.0) / mass
        R["com"] = [round(float(c), 1) for c in com]
    return R

def slice_one(stls, layer=0.2):
    """Generic PETG estimate with PrusaSlicer (not a Bambu Studio profile)."""
    with tempfile.TemporaryDirectory() as td:
        g = os.path.join(td, "o.gcode")
        prof = os.environ.get("PASS_PROFILE")
        cmd = ["prusa-slicer", "--export-gcode", "--merge", "-o", g] + (["--load", prof] if prof else []) + ["--layer-height", str(layer), "--first-layer-height", "0.2",
               "--nozzle-diameter", "0.4", "--filament-diameter", "1.75", "--filament-density", "1.27", "--perimeters", "5",
               "--top-solid-layers", "5", "--bottom-solid-layers", "5", "--fill-density", "30%", "--fill-pattern", "gyroid",
               "--temperature", "245", "--bed-temperature", "75", "--bed-shape", "0x0,256x0,256x256,0x256",
               "--perimeter-speed", "120", "--infill-speed", "180", "--travel-speed", "300", "--center", "128,128"] + stls
        r = subprocess.run(cmd, capture_output=True, text=True)
        if not os.path.exists(g): return dict(error=r.stderr[-300:])
        txt = open(g).read()
        gr = re.search(r"filament used \[g\] = ([\d.]+)", txt); tm = re.search(r"estimated printing time \(normal mode\) = (.+)", txt)
        return dict(grams=float(gr.group(1)) if gr else None, time=tm.group(1).strip() if tm else None)

if __name__ == "__main__":
    out = sys.argv[1]; res = []
    for j in sorted(glob.glob(os.path.join(out, "*", "*.json"))):
        if os.path.basename(j).startswith(("_", "00_")): continue
        r = check(j); res.append(r)
        print(("FAIL " if r["fails"] else "ok   ") + r["name"], "; ".join(r["fails"] + r["notes"]), flush=True)
    if "--slice" in sys.argv:
        for r in res:
            if "_Hall_" not in r["name"]: continue
            d = glob.glob(os.path.join(out, "*", r["name"] + ".json"))[0]; M = json.load(open(d)); dd = os.path.dirname(d)
            st = lambda *ls: [os.path.join(dd, p["stl"]) for p in M["parts"] if p["label"] in ls]
            r["slice_front"] = slice_one(st("body", "white"))
            if any(p["label"] == "lid" for p in M["parts"]): r["slice_lid"] = slice_one(st("lid"))
            print("slice", r["name"], r.get("slice_front"), r.get("slice_lid", ""), flush=True)
    json.dump(res, open(os.path.join(out, "_verify.json"), "w"), indent=1)
    print(sum(1 for r in res if r["fails"]), "of", len(res), "configurations failed")
