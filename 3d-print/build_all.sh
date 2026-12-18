#!/usr/bin/env bash
# Rebuild every model, validate, render. Usage: ./build_all.sh [printer.ini]
set -uo pipefail
cd "$(dirname "$0")"; INI=${1:-profiles/bambu_x1c_p1s_a1.ini}; mkdir -p out .cache
GF=.cache/gridfinity; V0=.cache/voron0
[ -d $GF ] || { git clone -q https://github.com/kennetek/gridfinity-rebuilt-openscad.git $GF && git -C $GF checkout -q 910e22d8607fd7f5f51ad5e5cbc5287a76810bfd; }
[ -f $V0/knob.stl ] || { mkdir -p $V0 && curl -sfL -o $V0/knob.stl https://raw.githubusercontent.com/VoronDesign/Voron-0/a0d5d1bc91d1b3bc0af6109384d8704f2bf97d10/STLs/Display/Display_Knob_x1.stl; }
python3 -W ignore designs/phone_stand.py out/phone_stand.stl
python3 remixes/voron_knob/remix.py $V0/knob.stl out/knob_indicator.stl
OPENSCADPATH=$GF openscad --backend=manifold -q -o out/sd_card_bin.stl remixes/gridfinity_sd/sd_card_bin.scad
rc=0
# per-model overrides: knob keeps upstream 0.4 mm knurl ribs + small bore bridges
declare -A ARGS=([out/knob_indicator.stl]="--min-wall 0.4 --max-overhang 0.10")
for f in out/*.stl; do
  python3 tools/render.py "$f" "${f%.stl}.png"
  python3 tools/validate.py "$f" --slice "$INI" ${ARGS[$f]:-} --json "${f%.stl}.json" >/dev/null && echo "PASS $f" || { echo "FAIL $f"; rc=1; }
done
exit $rc
