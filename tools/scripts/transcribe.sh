#!/usr/bin/env bash
# Speech-to-text with timecodes (whisper.cpp). Writes .srt + .json next to the project transcripts.
# Usage: tools/scripts/transcribe.sh <audio-or-video> [out-dir] [--lang ru|en|auto]
. "$(dirname "$0")/lib.sh"
IN="${1:-}"; [ -f "$IN" ] || die "input file required"; shift
OUTDIR=""; LANG_="${WHISPER_LANG:-auto}"
while [ $# -gt 0 ]; do case "$1" in --lang) LANG_="$2"; shift;; *) OUTDIR="$1";; esac; shift; done
[ -n "$OUTDIR" ] || OUTDIR="$(dirname "$IN")"
mkdir -p "$OUTDIR"
WC=$(command -v whisper-cli || echo "$ROOT/tools/bin/whisper-cli"); [ -x "$WC" ] || die "whisper-cli missing; run setup.sh"
M="${WHISPER_MODEL:-tools/models/ggml-large-v3-turbo-q5_0.bin}"; case "$M" in /*) ;; *) M="$ROOT/$M";; esac
[ -f "$M" ] || die "whisper model missing: $M"
BASE="$OUTDIR/$(basename "${IN%.*}")_transcript"
TMP="$(mktemp -t wav16k.XXXXXX).wav"
ffmpeg -v error -y -i "$IN" -ar 16000 -ac 1 -c:a pcm_s16le "$TMP"
"$WC" -m "$M" -l "$LANG_" -f "$TMP" -osrt -ojf -of "$BASE" >/dev/null 2>&1 || "$WC" -m "$M" -l "$LANG_" -f "$TMP" -osrt -oj -of "$BASE"
rm -f "$TMP"
ok "${BASE#$ROOT/}.srt"; ok "${BASE#$ROOT/}.json"
