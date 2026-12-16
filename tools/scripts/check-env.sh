#!/usr/bin/env bash
# Checks every tool the studio needs. Exit code = number of missing required tools.
. "$(dirname "$0")/lib.sh"
miss=0
need() { if command -v "$1" >/dev/null 2>&1; then ok "$1 ($($2 2>&1 | head -1))"; else bad "$1 — $3"; miss=$((miss+1)); fi; }
opt() { if command -v "$1" >/dev/null 2>&1; then ok "$1 (optional)"; else printf '  \033[33mSKIP\033[0m %s (optional) — %s\n' "$1" "$2"; fi; }

say "Required tools"
need node "node -v" "install Node.js >= 20"
need npm "npm -v" "comes with Node.js"
need ffmpeg "ffmpeg -version" "video/audio processing"
need ffprobe "ffprobe -version" "comes with ffmpeg"
if command -v node >/dev/null; then
  v=$(node -p 'process.versions.node.split(".")[0]'); [ "$v" -ge 20 ] || { bad "Node $v < 20"; miss=$((miss+1)); }
fi

say "Speech-to-text (subtitles with timecodes)"
if command -v whisper-cli >/dev/null 2>&1; then ok "whisper-cli"; elif [ -x "$ROOT/tools/bin/whisper-cli" ]; then ok "tools/bin/whisper-cli"; else bad "whisper-cli — run tools/scripts/setup.sh"; miss=$((miss+1)); fi
m="${WHISPER_MODEL:-tools/models/ggml-large-v3-turbo-q5_0.bin}"; case "$m" in /*) ;; *) m="$ROOT/$m";; esac
if [ -f "$m" ]; then ok "whisper model $(basename "$m")"; else bad "whisper model $m — run tools/scripts/setup.sh"; miss=$((miss+1)); fi

say "Remotion"
if [ -d "$ROOT/node_modules/remotion" ]; then ok "remotion $(node -p "require('$ROOT/node_modules/remotion/package.json').version")"; else bad "remotion — create a project or run setup.sh"; miss=$((miss+1)); fi

say "Optional"
opt python3 "only for extra helpers"
opt npx "comes with npm"
[ -f "$ROOT/.env" ] && ok ".env present" || printf '  \033[33mSKIP\033[0m .env — copy .env.example when you add an API key\n'
[ -n "${ELEVENLABS_API_KEY:-}" ] && ok "ELEVENLABS_API_KEY set" || printf '  \033[33mSKIP\033[0m ELEVENLABS_API_KEY not set (needed only for generated voice)\n'
for d in .claude/skills .agents/skills; do
  [ -d "$ROOT/$d" ] && ok "agent skills in $d: $(ls "$ROOT/$d" | wc -l | tr -d ' ')"
done

echo; [ "$miss" -eq 0 ] && say "All required tools present." || say "$miss required item(s) missing."
exit "$miss"
