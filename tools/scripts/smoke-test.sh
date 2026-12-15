#!/usr/bin/env bash
# End-to-end check: create a throwaway project, render the 2 s "Editing works" video with a test tone,
# verify it with ffprobe, then delete the project. Exit 0 = studio works.
. "$(dirname "$0")/lib.sh"
SLUG="smoke-test-$$"; NAME="$(date +%F)_$SLUG"; P="$ROOT/projects/$NAME"
cleanup() { rm -rf "$P"; (cd "$ROOT" && npm install --no-fund --no-audit >/dev/null 2>&1 || true); }
trap cleanup EXIT
bash "$ROOT/tools/scripts/new-project.sh" "$SLUG" --title "Smoke test" >/dev/null
ffmpeg -v error -y -f lavfi -i "sine=frequency=440:duration=2" -c:a libmp3lame "$P/02-audio/sfx/test-tone_v01.mp3"
perl -pi -e 's#^export const MUSIC:.*#export const MUSIC: string | null = "audio/sfx/test-tone_v01.mp3";#' "$P/04-edit-project/src/storyboard.ts"
bash "$ROOT/tools/scripts/render.sh" "$NAME" --composition SmokeTest
bash "$ROOT/tools/scripts/render.sh" "$NAME" --test
F=$(ls "$P"/05-draft-videos/*_test_v01.mp4)
streams=$(ffprobe -v error -show_entries stream=codec_type -of csv=p=0 "$F" | sort -u | tr '\n' ' ')
case "$streams" in *audio*video*|*video*audio*) ok "test fragment has video + audio";; *) die "missing streams: $streams";; esac
say "Smoke test passed. Studio works."
