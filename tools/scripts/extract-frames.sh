#!/usr/bin/env bash
# Extract frames from a video (for reference analysis or draft review) + a timestamped contact sheet.
# Usage: tools/scripts/extract-frames.sh <video> [out-dir] [--every SECONDS] [--scenes]
. "$(dirname "$0")/lib.sh"
IN="${1:-}"; [ -f "$IN" ] || die "video required"; shift
OUT=""; EVERY=2; SCENES=0
while [ $# -gt 0 ]; do case "$1" in --every) EVERY="$2"; shift;; --scenes) SCENES=1;; *) OUT="$1";; esac; shift; done
[ -n "$OUT" ] || OUT="${IN%.*}_frames"
mkdir -p "$OUT"
if [ "$SCENES" -eq 1 ]; then
  ffmpeg -v error -y -i "$IN" -vf "select='gt(scene,0.3)',showinfo,scale=480:-2" -vsync vfr "$OUT/scene_%04d.jpg"
else
  ffmpeg -v error -y -i "$IN" -vf "fps=1/$EVERY,scale=480:-2" "$OUT/frame_%04d.jpg"
  # filename index -> timestamp map
  i=1; for f in "$OUT"/frame_*.jpg; do printf '%s\t%ss\n' "$(basename "$f")" "$(( (i-1)*EVERY ))"; i=$((i+1)); done > "$OUT/index.tsv"
fi
ffmpeg -v error -y -i "$IN" -vf "fps=1/$EVERY,scale=320:-2,drawtext=text='%{pts\:hms}':x=8:y=8:fontsize=20:fontcolor=white:box=1:boxcolor=black@0.6,tile=6x6" -frames:v 1 "$OUT/contact-sheet.jpg" 2>/dev/null \
  || ffmpeg -v error -y -i "$IN" -vf "fps=1/$EVERY,scale=320:-2,tile=6x6" -frames:v 1 "$OUT/contact-sheet.jpg"
ok "$(ls "$OUT" | wc -l | tr -d ' ') files in ${OUT#$ROOT/}"
