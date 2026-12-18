# 3D-print design toolchain (Claude + cloud)

Code-first CAD → mesh validation → test slice → preview, all headless. Runs in a Claude Code cloud container (Ubuntu 24.04) and on macOS.

## Stack

| Layer | Tool | Why | Cloud | Mac |
|---|---|---|---|---|
| Parametric CAD (Python) | build123d 0.14 (OCCT B-rep) | fillets/chamfers, STEP export, scriptable by Claude | pip | pip (venv) |
| Parametric CAD (SCAD) | OpenSCAD 2026 master, Manifold backend | huge library ecosystem (Gridfinity, BOSL2); renders in <1 s | built from source (`setup.sh`) | `brew install --cask openscad@snapshot` |
| Mesh edit / booleans | manifold3d, trimesh | remix downloaded STLs without source | pip | pip |
| Printability checks | `tools/validate.py` | watertight, winding, bed fit, wall thickness (ray cast), overhang >45° area | ✓ | ✓ |
| Slice check | PrusaSlicer 2.7 CLI | proves it slices; layers, time, grams | apt | OrcaSlicer (has Flashforge profiles) |
| Preview | `tools/render.py` (matplotlib) | 4-view PNG, no GPU | ✓ | ✓ |
| Organic / visual | Blender + Blender MCP | Claude drives Blender on the Mac directly | – | connected |

Notes:
- apt `openscad` is 2021.01: fails on current Gridfinity/BOSL2 (trailing-comma syntax). `setup.sh` builds master headless (~10 min, 4 cores).
- `pythonscad` wheel exists but its `scad()` evaluator mis-handles some libraries; not used.
- Partial `/nix` install was abandoned (sandbox tar breaks symlinks); conda-forge has no OpenSCAD.

## Usage

```bash
./setup.sh                 # one-time install (cloud)
./build_all.sh             # build → render → validate → slice every model
python3 tools/validate.py part.stl --bed 220,220,250 --min-wall 0.8 --slice tools/printer.ini
python3 tools/render.py part.stl part.png
```

`validate.py` exits non-zero on failure; thresholds: walls ≥ 0.8 mm (2 × 0.4 nozzle lines), overhang area ≤ 5 %, fits bed. Edit `tools/printer.ini` (bed, nozzle, layer) to match the printer.

## Models

| Model | Source / license | Change |
|---|---|---|
| `designs/phone_stand.py` | original | side-profile extrusion, prints on its side: no supports, layer lines along load path, cable notch |
| `remixes/gridfinity_sd/sd_card_bin.scad` | [kennetek/gridfinity-rebuilt-openscad](https://github.com/kennetek/gridfinity-rebuilt-openscad) @910e22d, MIT | 2×1×4U bin, 5 SD + 8 microSD slots, magnet holes |
| `remixes/voron_knob/remix.py` | [VoronDesign/Voron-0](https://github.com/VoronDesign/Voron-0) `Display_Knob_x1.stl` @a0d5d1b, GPL-3.0 (remix stays GPL-3.0) | engraved position-indicator groove via Manifold boolean on the STL |

## Validation results (generic 0.4 mm PLA, 0.2 mm layers, 20 % gyroid)

| Model | Size mm | Min wall mm | Overhang | Layers | Time | g | Result |
|---|---|---|---|---|---|---|---|
| phone_stand | 100 × 98 × 70 | 4.5 | 0.4 % | 350 | 5h 40m | 76 | PASS |
| sd_card_bin | 83.5 × 41.5 × 31.6 | 1.8 | 2.6 % | 158 | 4h 32m | 49 | PASS |
| knob_indicator | 20.2 × 20.2 × 13.4 | 0.4 | 7.1 % | 67 | 21m | 3.2 | PASS* |

\* Knob is validated with relaxed limits (`--min-wall 0.4 --max-overhang 0.10`): the 0.4 mm ribs and small bore bridges come from the upstream Voron part, which the community prints routinely. Previews: `out/*.png`; full reports: `out/*.json`.

## Real-world checklist before printing

1. Set `tools/printer.ini` to the actual printer bed and nozzle; re-run `build_all.sh`.
2. Print-in-place clearances ≥ 0.3 mm, press fits 0.1–0.2 mm; test with a small coupon first.
3. Slice the STL in the printer's own slicer (FlashPrint / OrcaSlicer) and check the layer preview before sending.

## Claude connections

- **Cloud session**: everything above runs here; STLs land in this repo / PR.
- **Blender MCP** (on the Mac): `execute_blender_code`, renders, screenshots. Open Blender, then ask Claude.
- **Remote Control** on the Mac: Claude runs OpenSCAD/OrcaSlicer CLIs locally and writes into the *3D Claude Design* folder.
- Optional MCP servers worth adding later: OpenSCAD MCP, FreeCAD MCP (community projects; review before installing).
