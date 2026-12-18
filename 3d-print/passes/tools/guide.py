#!/usr/bin/env python3
"""Guide-style picture pages with a reference AirTag. usage: guide.py OUTDIR  (run airtag.py OUTDIR/_tag first)"""
import json, os, subprocess, sys, tempfile, math
from PIL import Image, ImageDraw, ImageFont
OUT = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(OUT, "_renders"); os.makedirs(R, exist_ok=True)
PANEL = "#DDE4EC"; INK = "#17263B"; GRN = "#0F6B55"; MUT = "#5B6470"; AMB = "#B4520F"
F = lambda s, w="Bold": ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", s)
FAMS = [("F", "Arch", "Twist-lock lid", "Hall"), ("G", "Ticket", "Hooked door", "Boys"), ("H", "Cell", "Sloped cap", "Girls"),
        ("I", "Grip", "Dovetail rail", "Nurse"), ("J", "Pebble", "Clamshell slab", "Hall")]
ROLES = ["Hall", "Boys", "Girls", "Nurse"]
NODE = dict(os.environ, NODE_PATH=subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip())
tmp = tempfile.mkdtemp()

def man(L, N, role, var):
    d = os.path.join(OUT, f"{L}_{N}"); return d, json.load(open(os.path.join(d, f"{L}_{N}_{role}_{var}.json")))

def parts(L, N, role, var, ex=None, tag=False, skip=(), only=None, flip=False):
    d, M = man(L, N, role, var); ex = ex or {}; ps = []
    for p in M["parts"]:
        if p["label"] == "tag_dummy" or p["label"] in skip or (only and p["label"] not in only): continue
        e = dict(stl=os.path.join(d, p["stl"]), color=p["color"])
        if p["label"] == "screws": e.update(metal=True, color="#C9CCD1")
        if p["label"] == "white": e.update(rough=0.5)
        if p["label"] in ex: e["offset"] = [0, 0, ex[p["label"]]]
        ps.append(e)
    if tag:
        x, y = M["meta"]["pocket"]; z = ex.get("tag", 0) + (-1.6 if flip else 0); sfx = "_flip" if flip else ""
        ps.append(dict(stl=os.path.join(OUT, f"_tag/airtag_white{sfx}.stl"), color="#FAFAF8", rough=0.35, offset=[x, y, z]))
        ps.append(dict(stl=os.path.join(OUT, f"_tag/airtag_steel{sfx}.stl"), color="#D5D8DC", metal=True, rough=0.2, offset=[x, y, z]))
    return ps, M

def render(ps, views, w, h, rot=None, ground=False):
    sc = dict(exposure=0.82 if ground else 1.25, env=0.6 if ground else 0.9, key=1.9 if ground else 2.2, w=w, h=h, bg=PANEL, parts=ps, views=views, rot=rot or [0, 0, 0], ground=ground)
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f: json.dump(sc, f)
    subprocess.run(["node", os.path.join(HERE, "render.mjs"), f.name], check=True, env=NODE)

LAY = [-math.pi / 2, 0, 0]   # back of the pass facing up, lying on a table
def exploded(L, N, role, o, w=1100, h=1000, span=95, eye=(0.62, 0.78, 1.0)):
    ps, M = parts(L, N, role, "Tracker", ex=dict(lid=78, screws=104, tag=22) if L == 'J' else dict(lid=42, screws=70, tag=20), tag=True)
    render(ps, [dict(out=o, eye=list(eye), span=span)], w, h, rot=LAY, ground=True); return M

def page(title, sub, n, total=5):
    P = Image.new("RGB", (2480, 3508), "white"); D = ImageDraw.Draw(P)
    D.text((150, 110), "MR. ALEX   /   SCIENCE", font=F(34), fill=GRN); D.text((1240, 110), "DOHA   \u2022   PROTOTYPE 02", font=F(34), fill=GRN, anchor="ma")
    D.text((2330, 110), f"0{n}   /   0{total}", font=F(34), fill=GRN, anchor="ra"); D.line((150, 180, 2330, 180), fill="#D9DEE4", width=3)
    D.text((150, 240), title, font=F(104), fill=INK)
    y = 390
    for ln in sub: D.text((150, y), ln, font=F(38, "Regular"), fill=MUT); y += 52
    D.line((150, 3330, 2330, 3330), fill="#D9DEE4", width=3)
    D.text((150, 3360), "HALL PASSES   /   DECEMBER 2026", font=F(32), fill=MUT); D.text((2330, 3360), "CAD CHECKED   \u2022   PHYSICAL TRIAL PENDING", font=F(32), fill=AMB, anchor="ra")
    return P, D

pages = []
# ---------- page 1: board
P, D = page("Five new ways to build a hall pass", ["Four destinations share one visual system. Each design comes as a 4 mm plain pass and as a second",
            "version with a closed, removable AirTag cover. The right column shows the tracker back."], 1)
X0, Y0, C = 480, 640, 370; D.rectangle((X0 - 20, Y0 - 10, 2330, Y0 + 5 * 500 + 10), fill=PANEL)
cols = ROLES + ["Back"]
for j, c in enumerate(cols):
    D.text((X0 + j * C + C / 2, Y0 - 50), {"Boys": "BOYS\u2019", "Girls": "GIRLS\u2019"}.get(c, c.upper()), font=F(32), fill=GRN, anchor="mm")
for i, (L, N, sub, _r) in enumerate(FAMS):
    y = Y0 + i * 500
    D.text((150, y + 170), L, font=F(84), fill=GRN if L != "I" else AMB); D.text((150, y + 275), N, font=F(40), fill=INK)
    for j, c in enumerate(cols):
        o = f"{tmp}/{L}_{c}.png"
        if c == "Back":
            ps, _ = parts(L, N, "Hall", "Tracker"); render(ps, [dict(out=o, eye=[-0.22, -0.28, -1], span=80)], 500, 660, rot=[0, math.pi, 0])
        else:
            ps, _ = parts(L, N, c, "Plain"); render(ps, [dict(out=o, eye=[0, 0, -1], span=80)], 500, 660)
        P.paste(Image.open(o).resize((C, int(C * 660 / 500)), Image.LANCZOS), (X0 + j * C, y + 6))
D.text((150, 3180), "My first print would be I, the Grip.", font=F(54), fill=INK)
D.text((150, 3255), "A carry handle, the largest words and a lid held by rails. Plain passes are the default for student trips.", font=F(36, "Regular"), fill=MUT)
pages.append(P)
# ---------- page 2: inside all five
P, D = page("Inside the five passes", ["Each tracker version opens with a PH1 screwdriver and holds the AirTag in a closed seat with a little room:",
            "0.35 mm around and 0.6 mm above. The AirTag is shown for scale and is fitted only after printing."], 2)
pos = [(150, 560), (1260, 560), (150, 1480), (1260, 1480), (705, 2400)]
for (L, N, sub, role), (x, y) in zip(FAMS, pos):
    o = f"{tmp}/{L}_ex.png"; M = exploded(L, N, role, o); m = M["meta"]
    P.paste(Image.open(o).resize((1070, 800), Image.LANCZOS).crop((0, 0, 1070, 800)), (x, y))
    D.text((x + 30, y + 24), L, font=F(72), fill=GRN); D.text((x + 110, y + 34), N, font=F(44), fill=INK)
    D.text((x + 110, y + 90), f"{sub}  \u2022  {len(m['screws'])} \u00d7 M3\u00d78", font=F(28, "Medium"), fill=MUT)
pages.append(P)
# ---------- page 3: Grip detail with callouts
P, D = page("Inside the Grip", ["One M3 \u00d7 8 mm screw and one brass insert. The lid slides in on dovetail rails and is held on three sides,",
            "so an adult can change the battery without discarding the pass."], 3)
o = f"{tmp}/grip_big.png"; exploded("I", "Grip", "Hall", o, w=1300, h=1500, span=90)
P.paste(Image.open(o), (150, 560))
items = [("01", "Fastener", ["M3 \u00d7 0.5, 90\u00b0 countersunk, 8 mm long", "including the head. It only stops", "the lid sliding back."]),
         ("02", "Sliding lid", ["44 \u00d7 56 \u00d7 4 mm with 45\u00b0 edges.", "ITEM / TRACKER / FITTED is engraved", "on the outside."]),
         ("03", "AirTag", ["\u00d831.9 \u00d7 8.0 mm. The seat is \u00d832.6 \u00d7 8.6,", "so it drops in and lifts out freely."]),
         ("04", "Housing", ["A 4 mm front carries the seat, the", "rails and one heat-set insert.", "Prints face down, no supports."])]
y = 600
for n, t, ls in items:
    D.text((1520, y), n, font=F(46), fill=GRN); D.text((1620, y), t, font=F(46), fill=GRN); y += 76
    for l in ls: D.text((1520, y), l, font=F(34, "Regular"), fill=MUT); y += 48
    y += 60
D.text((150, 2130), "Assembly sequence", font=F(60), fill=INK)
steps = [("Check the fit before using heat.", "Print the coupon first. Try the lid in the rails and the dummy disc in the seat. Pick the pilot (4.2, 4.4 or 4.6 mm) that suits the insert."),
         ("Seat the insert squarely.", "Use a temperature-controlled iron with an M3 tip. Press flush, let it cool. Keep the AirTag away from hot tools."),
         ("Slide the lid in from the handle side.", "It should run freely and stop against the far end. Start the screw by hand and stop at first firm contact."),
         ("Inspect after handling and drops.", "Fit an AirTag only for approved equipment use. Check that its sound alert is still audible through the lid.")]
y = 2240
for k, (h, b) in enumerate(steps, 1):
    D.text((150, y), str(k), font=F(44), fill=GRN); D.text((260, y), h, font=F(44), fill=INK); D.text((260, y + 62), b, font=F(32, "Regular"), fill=MUT); y += 190
D.text((150, 3250), "No certified child resistance, impact rating or water seal. Use a clip or a school-approved breakaway lanyard.", font=F(32, "Regular"), fill=AMB)
pages.append(P)

# ---------- page 4: K Key, the classic look with a keyed lock
P, D = page("K  Key: the original look, locked", ["The front keeps the bordered look of the first picture. The back needs no screws: the lid twists shut,",
            "clicks, and only opens with the printed teacher key."], 4)
D.rectangle((150, 560, 2330, 1230), fill=PANEL)
for j, r in enumerate(ROLES + ["BackClosed", "BackKey"]):
    o = f"{tmp}/K_{r}.png"
    if r == "BackClosed": ps, _ = parts("K", "Key", "Hall", "Tracker", skip=("key",)); render(ps, [dict(out=o, eye=[-0.22, -0.28, -1], span=80)], 500, 660, rot=[0, math.pi, 0])
    elif r == "BackKey": ps, _ = parts("K", "Key", "Hall", "Tracker"); render(ps, [dict(out=o, eye=[-0.22, -0.28, -1], span=80)], 500, 660, rot=[0, math.pi, 0])
    else: ps, _ = parts("K", "Key", r, "Plain"); render(ps, [dict(out=o, eye=[0, 0, -1], span=80)], 500, 660)
    P.paste(Image.open(o).resize((360, 475), Image.LANCZOS), (160 + j * 362, 590))
    D.text((160 + j * 362 + 180, 1190), {"Boys": "BOYS\u2019", "Girls": "GIRLS\u2019", "BackClosed": "BACK, LOCKED", "BackKey": "KEY ON"}.get(r, r.upper()), font=F(26), fill=GRN, anchor="mm")
o = f"{tmp}/K_ex.png"; ps, M = parts("K", "Key", "Hall", "Tracker", ex=dict(lid=40, key=84, tag=20), tag=True)
render(ps, [dict(out=o, eye=[0.62, 0.78, 1.0], span=92)], 1300, 1400, rot=LAY, ground=True); P.paste(Image.open(o), (150, 1290))
o = f"{tmp}/K_lid.png"; ps, _ = parts("K", "Key", "Hall", "Tracker", only=("lid",)); render(ps, [dict(out=o, eye=[0, 0, -1], span=31)], 800, 800, rot=[0, math.pi, 0])
P.paste(Image.open(o).resize((560, 560), Image.LANCZOS), (1500, 1290)); D.text((1500, 1870), "Lid from outside: spring arm, barb and key sockets", font=F(26, "Medium"), fill=MUT)
items = [("01", "Teacher key", ["Three drive pins and one release pin.", "Fits one way only."]),
         ("02", "Twist lid", ["Three bayonet lugs carry the load.", "A printed spring arm clicks into", "a notch and blocks rotation."]),
         ("03", "AirTag", ["Seat \u00d832.6 \u00d7 8.6 for a \u00d831.9 \u00d7 8.0 tag."]),
         ("04", "Housing", ["One piece with the 4 mm front.", "No screws, inserts or supports."])]
y = 1960
for n, t, ls in items:
    D.text((1500, y), n, font=F(40), fill=GRN); D.text((1590, y), t, font=F(40), fill=GRN); y += 62
    for l in ls: D.text((1500, y), l, font=F(30, "Regular"), fill=MUT); y += 42
    y += 30
D.text((150, 2750), "How the lock works", font=F(60), fill=INK)
steps = [("Close.", "Drop the lid in with its lugs at the gaps and turn it 60\u00b0 clockwise. The spring arm rides over a hump and clicks."),
         ("Locked.", "The barb has a flat face against the notch, so the lid cannot turn back. A coin or fingernail has nothing to grip."),
         ("Open.", "Press the key on. Its offset pin pulls the arm in 1 mm and frees the barb. Turn 60\u00b0 anticlockwise and lift.")]
y = 2850
for k, (h, b) in enumerate(steps, 1):
    D.text((150, y), str(k), font=F(42), fill=GRN); D.text((240, y), h, font=F(42), fill=INK); D.text((240, y + 58), b, font=F(31, "Regular"), fill=MUT); y += 140
D.text((150, 3275), "Predicted from CAD, not yet printed. A determined adult with a pin could still release it; no childproof or tamper claim.", font=F(30, "Regular"), fill=AMB)
pages.append(P)

# ---------- page 5: T Tab, matching the design board picture
P, D = page("T  Tab: built from your design board", ["Tab-top pass with a thick white border, name pill and the icons from your picture. Nurse is now red.",
            "The AirTag sits in a 4-screw cover: with a window so you can see it, or fully closed."], 5)
D.rectangle((150, 560, 2330, 1250), fill=PANEL)
cells = [("Hall", "Plain"), ("Boys", "Plain"), ("Girls", "Plain"), ("Nurse", "Plain"), ("Hall", "Window"), ("Hall", "Closed")]
for j, (r, v) in enumerate(cells):
    o = f"{tmp}/T_{r}_{v}.png"
    if v == "Plain": ps, _ = parts("T", "Tab", r, v); render(ps, [dict(out=o, eye=[0, 0, -1], span=66)], 500, 660)
    else: ps, _ = parts("T", "Tab", r, v, tag=(v == "Window"), flip=True); render(ps, [dict(out=o, eye=[-0.2, -0.25, -1], span=68)], 500, 660, rot=[0, math.pi, 0])
    P.paste(Image.open(o).resize((360, 475), Image.LANCZOS), (160 + j * 362, 600))
    lab = {"Boys": "BOYS\u2019", "Girls": "GIRLS\u2019"}.get(r, r.upper()) if v == "Plain" else {"Window": "BACK, WINDOW", "Closed": "BACK, CLOSED"}[v]
    D.text((160 + j * 362 + 180, 1200), lab, font=F(26), fill=GRN, anchor="mm")
o = f"{tmp}/T_ex.png"; ps, M = parts("T", "Tab", "Hall", "Window", ex=dict(lid=44, screws=70, tag=22), tag=True, flip=True)
render(ps, [dict(out=o, eye=[0.62, 0.78, 1.0], span=84)], 1300, 1300, rot=LAY, ground=True); P.paste(Image.open(o), (150, 1310))
o = f"{tmp}/T_relief.png"; ps, _ = parts("T", "Tab", "Nurse", "Relief")
render(ps, [dict(out=o, eye=[-0.45, 0.9, -0.9], span=62)], 800, 620, rot=[math.pi / 2, 0, 0], ground=True)
P.paste(Image.open(o), (1500, 1310)); D.text((1500, 1945), "Raised version: 0.8 mm letters, prints face up", font=F(26, "Medium"), fill=MUT)
items = [("A", "Window cover", ["AirTag visible through a \u00d824 window,", "held by a 4.3 mm lip and 4 screws."]),
         ("B", "Closed cover", ["Fully enclosed, engraved", "ITEM / TRACKER / FITTED."]),
         ("C", "Plain, flush white", ["4 mm, no AirTag, two colours on", "a Bambu AMS, printed face down."]),
         ("D", "Plain, raised", ["One colour, or one filament swap", "to white at 4.0 mm. No AMS needed."])]
y = 2010
for n, t, ls in items:
    D.text((1500, y), n, font=F(40), fill=GRN); D.text((1570, y), t, font=F(40), fill=GRN); y += 58
    for l in ls: D.text((1500, y), l, font=F(30, "Regular"), fill=MUT); y += 40
    y += 22
D.text((150, 2680), "Fit, checked in CAD", font=F(60), fill=INK)
rows = ["Size 70 \u00d7 108 \u00d7 12.6 mm (plain 4 mm). Larger than the 58 \u00d7 90 in the picture so the words read across a hallway and the screws fit.",
        "AirTag \u00d831.9 \u00d7 8.0. Seat \u00d832.6 with 8.6 of height: 0.35 mm around and 0.6 mm above, so it is never squeezed.",
        "Four M3 \u00d7 8 countersunk screws into brass heat-set inserts, 4 mm of thread, tips stop 1.2 mm short of the pilot floor.",
        "Cover sits 0.3 mm clear in a recess, below a protective rim. No supports. Front skin under the AirTag is 2.4 mm.",
        "Smallest printed stroke 0.84 mm (two passes of a 0.4 nozzle). All 16 files in this family pass the mesh and interference checks."]
y = 2780
for t in rows:
    D.text((150, y), "\u2022", font=F(34), fill=GRN); D.text((200, y), t, font=F(31, "Regular"), fill=MUT); y += 84
D.text((150, 3250), "The window shows the tag, so anyone can see it is fitted. Use it only on passes approved for asset recovery.", font=F(30, "Regular"), fill=AMB)
pages.append(P)
for i, p in enumerate(pages, 1): p.save(os.path.join(R, f"guide_p{i}.png"))
pages[0].save(os.path.join(R, "PassLab2_Guide.pdf"), save_all=True, append_images=pages[1:], resolution=300)
print("ok")
