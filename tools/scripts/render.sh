#!/usr/bin/env bash
# Render a project into 05-draft-videos with automatic versioning.
# Usage: tools/scripts/render.sh <project> [--test] [--composition ID] [-- extra remotion args]
. "$(dirname "$0")/lib.sh"
P="$(resolve_project "${1:-}")"; shift || true
COMP="Main"; KIND=""
while [ $# -gt 0 ]; do case "$1" in
  --test) COMP="TestFragment"; KIND="_test";; --composition) COMP="$2"; shift;; --) shift; break;;
  *) die "unknown option $1";; esac; shift; done
CFG="$P/04-edit-project/project.config.json"
SLUG=$(node -p "require('$CFG').slug"); DATE=$(node -p "require('$CFG').date"); FMT=$(node -p "require('$CFG').format")
PREFIX="${DATE}_${SLUG}_${FMT}${KIND}"; OUTDIR="$P/05-draft-videos"
[ "$COMP" = "SmokeTest" ] && PREFIX="${DATE}_${SLUG}_${FMT}_smoke"
V=$(next_version "$OUTDIR" "$PREFIX"); OUT="$OUTDIR/${PREFIX}_${V}.mp4"
say "Rendering $COMP -> ${OUT#$ROOT/}"
(cd "$P/04-edit-project" && npx remotion render src/index.ts "$COMP" "$OUT" "$@")
ffprobe -v error -show_entries format=duration:stream=width,height,codec_name -of compact "$OUT" | head -3
ok "${OUT#$ROOT/}"
