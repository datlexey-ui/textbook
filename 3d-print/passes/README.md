# School passes, families F to J

Five original pass families, each in four roles (Hall, Boys', Girls', Nurse) and two backs (plain 4 mm student default, enclosed tracker version for approved asset recovery). 40 configurations, all generated from `passlib.py` + `fam_*.py`.

![board](renders/board.png)

| | Family | Size (mm) | Tracker closure | Screws | Plain g¹ | Tracker g¹ |
|---|---|---|---|---|---|---|
| F | Arch | 80 x 124 x 16.6 | Twist-lock lid, 3 bayonet lugs, screw stops rotation | 1 | 33 | 60 |
| G | Ticket | 82 x 126 x 16.6 | Recessed door, 2 hooks + 2 screws | 2 | 37 | 65 |
| H | Cell | 110 x 98 x 16.6 | Sloped hex cap, 3 screws + 3 locating pegs | 3 | 30 | 56 |
| I | Grip | 90 x 140 x 16.6 | Dovetail lid slides in, captured on 3 sides, screw stops sliding | 1 | 44 | 70 |
| J | Pebble | 80 x 120 x 16.2 | Full clamshell, ridge-and-groove seam | 4 | 33 | 100 |
| K | Key | 84 x 124 x 16.6 | Classic bordered front. Screw-free twist lid, printed spring arm clicks into a notch, opens only with the printed teacher key | 0 | 38 | 65 |

¹ PrusaSlicer estimate, PETG 1.27 g/cm3, 0.4 nozzle, 0.20 layers, 5 walls, 5 top/bottom, 30 % gyroid. Excludes AirTag (11 g), screws, inserts and purge. Re-slice in Bambu Studio for a quote.

## Ranking (predicted, nothing measured yet)

Score 1 to 5. Weights: retention 30, impact 20, printability 15, readability 15, service 10, comfort 10.

| Family | Ret | Imp | Print | Read | Serv | Comf | Total | Most likely failure | Improvement to try |
|---|---|---|---|---|---|---|---|---|---|
| I Grip | 5 | 4 | 4 | 5 | 4.5 | 4 | **4.50** | Dovetail too tight or loose after print shrink | Tune channel half-width (22.25) from the coupon |
| H Cell | 4 | 5 | 5 | 3.5 | 4 | 4 | 4.28 | Seam on the slope opens if a screw loosens | Thread-locker or a fourth screw |
| G Ticket | 4 | 4 | 3.5 | 4.5 | 4 | 4 | 4.00 | Hook pocket bridge sags, door sits proud | Shorten hooks to 8 mm wide |
| F Arch | 4 | 4 | 3 | 4 | 5 | 4 | 3.95 | Ledge layers peel under a hard pull on the lid | Thicken ledge, raise housing to 17.6 |
| J Pebble | 4 | 3.5 | 4.5 | 4.5 | 3.5 | 3.5 | 3.95 | Mass (about 110 g with tag) cracks a corner in a drop | 15 % infill, 4 walls, or shrink to 72 x 108 |

Pick: **Grip** for both tracker and plain (handle, largest text, one screw). Runner-up for plain: Ticket.

## T Tab (built from Alex's design board picture)
Tab-top pass, 70 x 108, thick white border, name pill, icons with detail. Nurse is red here. Variants: `plain` (4 mm, flush inlay, face down), `relief` (4 mm + 0.8 raised art, prints face up, one colour or one filament swap at 4.0 mm), `window` and `closed` (12.6 mm, AirTag in a recessed 4-screw cover; window dia 24 shows the tag, closed is engraved). Seat dia 32.6, 8.6 axial room (floor Z2.4, cover counterbore to Z11.0). Pilots 6.2 deep. Cover prints outside face down. Sliced estimate: plain 28 g, tracker body 49 g + cover 5 to 6 g.

## Thingiverse survey (2026-12-18, pages read, no files downloaded or reused)
| Thing | Closure | Takeaway |
|---|---|---|
| 4852416 Hard Case (CC BY) | 4 x M3x8 threaded into plastic | Same screw count and length as T; we use brass inserts instead of plastic threads |
| 5995464 Twist and Lock Keyring (CC BY) | Twist, locks with a small block and hole, release by pulling apart | Same idea as the K Key detent; K adds a key so it cannot be released by hand |
| 6887670 Screw top lid (CC0) | Printed thread, wants 0.1 mm layers | Threads need fine layers; avoided |
| 4837318 Print in place (CC BY) | Hinge, needs 0.1 mm layers and supports | Too delicate for a school pass |
| 4897997 Badge Holders (CC BY) | Snug press fit, needs supports | Press fit loosens; avoided |
| 4865092 Badge Holder (CC BY-NC) | Clip-on like a can badge | Non-commercial licence; idea only |

## K Key lock (added after the ranking)
- Bayonet lugs carry the load. An in-plane spring arm in the lid (23 mm long, 2 mm thick, about 0.6 % strain, about 1.4 N) carries a barb that drops into a housing notch at the locked pose.
- The key has three drive pins and one release pin set 1.1 mm inboard of its hole, so pressing the key on pulls the arm in 1 mm and frees the barb.
- CAD checks: locked lid blocked at +2 deg and at +0.5 mm lift; with the arm flexed 1 mm the lid turns 0 to 60 deg and lifts clear; key clears the flexed lid and housing.
- Lid and key print flat, no supports. Fit of the arm, barb and key pins is unproven until printed.

## Fit numbers
- AirTag nominal dia 31.9 x 8.0. Seat dia 32.6 x 8.6: 0.35 radial and 0.6 axial gap, so it drops in without force. Change `SEAT_D`, `SEAT_H` in `passlib.py` after the coupon.
- M3 brass heat-set inserts OD 5 x 4 long, pilot dia 4.4 x 5.6 (provisional, coupon has 4.2 / 4.4 / 4.6). M3x8 90 deg countersunk screws, 4 mm thread engagement, tip stops 1.6 mm above the pilot floor (1.2 on Pebble).
- Inlay: white, flush, 0.6 deep (3 layers at 0.20), front prints face down. Typeface Inter ExtraBold, smallest stroke 0.95 mm.
- Tracker lids carry ITEM / TRACKER / FITTED, engraved 0.6 deep. Add paint fill for contrast.

## Build and check
```
pip install build123d trimesh manifold3d pillow
python3 build.py --out out                 # 40 configs: STEP, STL, multipart 3MF, manifest
python3 build.py --out out --csv example_batch.csv
python3 coupon.py out                      # 00_Fit: Grip housing + lid, tag dummy, insert coupon
python3 verify.py out --slice              # reopen files, mesh checks, interference, overhangs, slice
python3 tools/airtag.py out/_tag && python3 tools/guide.py out   # guide-style pages with AirTag
python3 tools/board.py out                 # renders (needs node, playwright, three in /tmp/three)
```
`verify.py` result on this revision: 0 of 66 failed (watertight, front on Z=0, inlay 0 to 0.6, no body/white overlap, no lid/body/tag/screw interference, no overhang beyond 45 deg, screws do not bottom out). Mechanism checks run in CAD: Arch lid rotates 0 to 60 deg and lifts only at the entry pose; Ticket door hinges in at 4 to 16 deg; Grip lid slides 60 mm clear and is blocked in +Z and past the stop; Cell and Pebble lids lift straight and are located sideways.

## Print shop notes (Bambu Lab, AMS)
- Dry PETG, 0.4 nozzle, 0.20 layers, 5 walls, 5 top/bottom, 30 % gyroid. Body colour + white only.
- Import `<name>.3mf`, keep `body` and `white` registered, front face on the plate. Print `lid` separately, inner face down. Do not print `tag_dummy` or `screws` (reference only, STEP/STL).
- Fits the A1 mini bed (180). No supports anywhere. Longest bridge 10.8 mm (Ticket hook pockets).
- First order: `00_Fit` coupon set, one Grip Hall plain, one Grip Hall tracker.

## Not done / uncertain
- No physical print, drop, wipe or 3 to 5 m reading test yet. Dovetail, twist-lock and hook fits are CAD clearances (0.18 to 0.4 mm) and need the coupon.
- AirTag speaker will be muffled by the closed 4 mm lid; check that alerts are still audible. No waterproof, childproof or tamper claims.
- Grams are from PrusaSlicer with generic PETG, not Bambu Studio. Times not quoted.
- Use a clip, hand carry or a school-approved breakaway lanyard.
