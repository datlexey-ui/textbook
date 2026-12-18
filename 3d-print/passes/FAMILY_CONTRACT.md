# Family module contract

Each pass family lives in `fam_<name>.py` next to `passlib.py` and is built with build123d (0.14).
Read `passlib.py` first: it owns typography, icons, inlay, hardware primitives and export. Do not edit it.

## Frame
- mm. Model frame is viewed from the BACK: +Y up, origin at the drawing centre, Z=0 = front face on the bed, parts grow in +Z.
- Front artwork boxes in `Layout` are FRONT-VIEW coordinates. All five families are left-right symmetric, so front x = model x in practice.
- Stack for tracker variants unless the family spec says otherwise: front plate Z 0..4, housing Z 4..12.6 (`Z_SEAT`), lid above `Z_SEAT`.

## Module API
```python
LETTER = "F"; NAME = "Arch"; SIZE = (w, h)
LAYOUT = Layout(...)
def outline() -> Sketch                      # outer 2D profile, no holes
def plate() -> Part                          # 4 mm plate with strap slot/handle and edge chamfers
def build(role, variant, teacher="Mr. Alex", subject="Science") -> dict
```
`variant` is `"plain"` or `"tracker"`. `build` returns
```python
{"parts": {label: (Part, hex_colour, printable_bool)}, "meta": {...}}
```
- plain parts: `body`, `white`.
- tracker parts: `body` (plate + housing, one solid), `white`, `lid`, plus non-printing `tag_dummy` and `screws` (Compound of `screw_dummy`) with printable=False. Colours: body and lid = `ROLES[role]["color"]`, white = `WHITE`, tag_dummy `#D9D9D9`, screws `#8A8D91`.
- All parts are in ASSEMBLED position in the model frame (shared origin).
- `meta` for tracker: `pocket=(x,y)`, `screws=[(x,y,z_head_top,length)]`, `pilots=[(x,y,z_top)]`, `lid_print="inner_face_down"` etc, `depth=` overall Z, `slot=[(x,y,w,h)]`, plus `art` info returned by `front_art`.
- Use `front_art(role, teacher, subject, LAYOUT)` then `inlay(solid, art)` on the finished body so the body and white never overlap.

## Rules
- Every printable part must be ONE valid solid (`len(part.solids()) == 1`, `part.is_valid`), except `white` which is many solids.
- Print orientation: body prints front (Z=0) down. No overhang steeper than 45 deg from vertical, no supports, bridges <= 12 mm. State the lid print orientation in meta and make the lid support-free in that orientation.
- Mating clearance between lid and housing: 0.25 to 0.4 mm per side as specified; seat faces touch (0 gap).
- Plate edges: 0.5 chamfer on the front outer perimeter (Z=0), 1.0 chamfer on the back outer perimeter of the 4 mm plate. Housing outer top edges 1.5 to 2 chamfer where the spec says. If a chamfer fails, build it by other means (offset + loft, or revolve) rather than dropping it.
- Tracker notice: engrave `TRACKER_NOTICE` 0.6 deep into the lid's outside face with `back_text`. It must be readable from the back.
- Hardware: use `tag_seat`, `insert_pilot`, `csk_hole`, `screw_dummy`, `tag_dummy` from passlib. M3x8 countersunk screws, head flush with lid outside.

## Self-check before reporting (write a throwaway script in /tmp, not in the repo)
1. All four roles x both variants build; print each part's volume, validity and solid count.
2. Interference: `(a & b).volume` must be < 0.05 mm3 for body-lid, body-tag_dummy, lid-tag_dummy, lid-screws shank region is expected to be clear because of the csk holes, body-screws expected clear because of pilots. Report every number.
3. Walls: report the minimum distances asked for in the family spec.
4. Mechanism checks listed in the family spec.
5. Render and LOOK at the result. Export with `export_config(parts, "/tmp/<name>_out", "<name>_<role>_<variant>")`, then write a scene JSON and run
   `NODE_PATH=$(npm root -g) node tools/render.mjs scene.json` (see the header of `tools/render.mjs`; eye `[0,0,-1]` is the front view, `[0,0,1]` the back view, up `[0,1,0]`; use `offset` to explode the lid/tag/screws in +Z for one view). Read the PNGs and fix anything that looks wrong: text overlapping the slot or edges, crowded layout, icon touching text, housing poking past the outline.

Report back: file path, any deviation from the spec with the reason, the check numbers, and the paths of your PNGs. Do not commit or push. Do not write to /mnt/project-files.
