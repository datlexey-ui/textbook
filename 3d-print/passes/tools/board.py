#!/usr/bin/env python3
"""Render the comparison board and per-family sheets from an output dir. usage: board.py OUTDIR"""
import glob, json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__))
BG = "#ECE7DD"; INK = "#1B2A3A"; MUT = "#6B6F76"
F = lambda s, w="Bold": ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", s)
FAMS = [("F", "Arch", "Twist-lock lid"), ("G", "Ticket", "Hooked door"), ("H", "Cell", "Frustum cap"),
        ("I", "Grip", "Dovetail rail"), ("J", "Pebble", "Clamshell slab")]
ROLES = ["Hall", "Boys", "Girls", "Nurse"]

def man(L, N, role, var):
    d = os.path.join(OUT, f"{L}_{N}"); M = json.load(open(os.path.join(d, f"{L}_{N}_{role}_{var}.json"))); return d, M

def scene(L, N, role, var, views, explode=None, w=700, h=700, skip=(), rot=None):
    d, M = man(L, N, role, var); parts = []
    for p in M["parts"]:
        if p["label"] in skip: continue
        e = dict(stl=os.path.join(d, p["stl"]), color=p["color"])
        if p["label"] == "screws": e["metal"] = True
        if explode and p["label"] in explode: e["offset"] = [0, 0, explode[p["label"]]]
        parts.append(e)
    return dict(w=w, h=h, bg=BG, parts=parts, views=views, rot=rot or [0, 0, 0])

def run(sc):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f: json.dump(sc, f)
    env = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
    subprocess.run(["node", os.path.join(HERE, "render.mjs"), f.name], check=True, env=env)

tmp = tempfile.mkdtemp(); S = 84  # mm half-height, same scale everywhere
cell = {}
for L, N, _ in FAMS:
    for r in ROLES:
        o = f"{tmp}/{L}_{r}.png"; run(scene(L, N, r, "Plain", [dict(out=o, eye=[0, 0, -1], span=S)])); cell[L, r] = o
    o = f"{tmp}/{L}_back.png"; run(scene(L, N, "Hall", "Tracker", [dict(out=o, eye=[-0.25, -0.3, -1], span=S)], skip=("tag_dummy",), rot=[0, 3.14159265, 0])); cell[L, "Back"] = o
    o1, o2, o3 = f"{tmp}/{L}_exp.png", f"{tmp}/{L}_side.png", f"{tmp}/{L}_q.png"
    run(scene(L, N, "Hall", "Tracker", [dict(out=o1, eye=[-0.75, -0.7, -1.0], span=100)], explode=dict(lid=30, screws=50, tag_dummy=12), w=900, h=900, rot=[0, 3.14159265, 0]))
    run(scene(L, N, "Hall", "Tracker", [dict(out=o2, eye=[1, 0, 0], up=[0, 1, 0], span=S), dict(out=o3, eye=[-0.7, -0.5, -1], span=S)], skip=("tag_dummy",)))
    cell[L, "exp"], cell[L, "side"], cell[L, "q"] = o1, o2, o3

# ---- board
C = 440; X0 = 250; Y0 = 190; cols = ROLES + ["Back"]
W = X0 + C * 5 + 40; H = Y0 + C * 5 + 110
B = Image.new("RGB", (W, H), BG); D = ImageDraw.Draw(B)
D.text((40, 36), "Five original school passes", font=F(54), fill=INK)
D.text((42, 104), "Plain 4 mm fronts at one scale. Right column: tracker version, closed, from the back. CAD renders.", font=F(22, "Medium"), fill=MUT)
for j, c in enumerate(cols):
    t = {"Boys": "BOYS\u2019", "Girls": "GIRLS\u2019", "Back": "TRACKER BACK"}.get(c, c.upper())
    D.text((X0 + j * C + C / 2, Y0 - 24), t, font=F(20), fill=MUT, anchor="mm")
for i, (L, N, sub) in enumerate(FAMS):
    y = Y0 + i * C
    D.text((40, y + C / 2 - 44), L, font=F(60), fill=INK); D.text((100, y + C / 2 - 34), N, font=F(30), fill=INK)
    D.text((100, y + C / 2 + 6), sub, font=F(18, "Medium"), fill=MUT)
    for j, c in enumerate(cols):
        im = Image.open(cell[L, c]).resize((C, C), Image.LANCZOS); B.paste(im, (X0 + j * C, y))
D.text((40, H - 70), "Predicted, not measured: physical trial pending. Trackers are for approved asset recovery only; the plain pass is the student default.", font=F(20, "Medium"), fill=MUT)
os.makedirs(os.path.join(OUT, "_renders"), exist_ok=True)
B.save(os.path.join(OUT, "_renders", "board.png"))
# ---- sheets
for L, N, sub in FAMS:
    Sh = Image.new("RGB", (2000, 1000), BG); D = ImageDraw.Draw(Sh)
    Sh.paste(Image.open(cell[L, "exp"]).resize((900, 900), Image.LANCZOS), (40, 90))
    Sh.paste(Image.open(cell[L, "q"]).resize((520, 520), Image.LANCZOS), (950, 90))
    Sh.paste(Image.open(cell[L, "side"]).resize((520, 520), Image.LANCZOS), (1460, 90))
    Sh.paste(Image.open(cell[L, "Back"]).resize((400, 400), Image.LANCZOS), (950, 600))
    D.text((40, 28), f"{L}  {N}", font=F(46), fill=INK); D.text((330, 44), sub + "  \u2022  exploded tracker stack, three-quarter front, side, closed back", font=F(20, "Medium"), fill=MUT)
    d, M = man(L, N, "Hall", "Tracker"); m = M["meta"]
    lines = [f"Size {m['size'][0]:g} x {m['size'][1]:g} x {m['depth']:g} mm", f"Screws {len(m['screws'])} x M3x8 into brass inserts", f"Lid prints {m['lid_print'].split(' ')[0].replace('_', ' ')}", "Tag seat dia 32.6 x 8.6 (tag 31.9 x 8.0)"]
    for k, t in enumerate(lines): D.text((1390, 640 + k * 44), t, font=F(24, "Medium"), fill=INK)
    Sh.save(os.path.join(OUT, "_renders", f"sheet_{L}_{N}.png"))
print("done")
