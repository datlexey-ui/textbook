#!/usr/bin/env bash
# One-time setup: installs Node.js, FFmpeg, whisper.cpp (+ model), Remotion and agent skills.
# Usage: tools/scripts/setup.sh [--with-hyperframes] [--model NAME] [--skip-model]
. "$(dirname "$0")/lib.sh"
WITH_HF=0; SKIP_MODEL=0; MODEL="${WHISPER_MODEL_NAME:-ggml-large-v3-turbo-q5_0.bin}"
while [ $# -gt 0 ]; do case "$1" in
  --with-hyperframes) WITH_HF=1;; --skip-model) SKIP_MODEL=1;; --model) MODEL="$2"; shift;;
  *) die "unknown option $1";; esac; shift; done

OS="$(uname -s)"
say "Platform: $OS $(uname -m)"

if [ "$OS" = "Darwin" ]; then
  command -v brew >/dev/null || die "Homebrew missing. Install from https://brew.sh then re-run."
  for p in node ffmpeg whisper-cpp; do
    if brew list --formula "$p" >/dev/null 2>&1; then ok "$p already installed"; else say "brew install $p"; brew install "$p"; fi
  done
elif [ "$OS" = "Linux" ]; then
  SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"
  command -v ffmpeg >/dev/null || { say "apt install ffmpeg"; $SUDO apt-get update -y && $SUDO apt-get install -y ffmpeg; }
  command -v node >/dev/null || die "Install Node.js >= 20 (https://nodejs.org) then re-run."
  if ! command -v whisper-cli >/dev/null && [ ! -x "$ROOT/tools/bin/whisper-cli" ]; then
    say "Building whisper.cpp from source"
    command -v cmake >/dev/null || $SUDO apt-get install -y cmake build-essential git
    [ -d "$ROOT/tools/whisper.cpp" ] || git clone --depth 1 https://github.com/ggml-org/whisper.cpp "$ROOT/tools/whisper.cpp"
    cmake -S "$ROOT/tools/whisper.cpp" -B "$ROOT/tools/whisper.cpp/build" -DCMAKE_BUILD_TYPE=Release >/dev/null
    cmake --build "$ROOT/tools/whisper.cpp/build" -j --config Release --target whisper-cli >/dev/null
    mkdir -p "$ROOT/tools/bin"; ln -sf "$ROOT/tools/whisper.cpp/build/bin/whisper-cli" "$ROOT/tools/bin/whisper-cli"
  fi
else
  die "Unsupported OS $OS (use macOS or Linux/WSL)."
fi

if [ "$SKIP_MODEL" -eq 0 ]; then
  mkdir -p "$ROOT/tools/models"
  if [ -f "$ROOT/tools/models/$MODEL" ]; then ok "whisper model $MODEL"; else
    say "Downloading whisper model $MODEL (multilingual, incl. Russian/English)"
    curl -fL --retry 3 -o "$ROOT/tools/models/$MODEL.part" "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/$MODEL"
    mv "$ROOT/tools/models/$MODEL.part" "$ROOT/tools/models/$MODEL"
  fi
fi

say "npm install (Remotion + all project workspaces)"
(cd "$ROOT" && npm install --no-fund --no-audit)

say "Agent skills: Remotion (Claude Code + Codex)"
(cd "$ROOT" && npx -y skills add remotion-dev/skills -p -a claude-code -a codex -s '*' -y >/dev/null) && ok "remotion skills"

if [ "$WITH_HF" -eq 1 ]; then
  say "Agent skills: HyperFrames (optional helper)"
  (cd "$ROOT" && npx -y skills add heygen-com/hyperframes -p -a claude-code -a codex -s '*' -y >/dev/null) && ok "hyperframes skills"
fi

[ -f "$ROOT/.env" ] || { cp "$ROOT/.env.example" "$ROOT/.env"; ok "created .env from .env.example (add API keys later)"; }

# macOS: Remotion's headless Chrome hangs when it runs from inside ~/Documents (seen on macOS arm64).
# Keep one shared copy outside the repo and point .env at it. New projects then download nothing.
set_env() { if grep -q "^$1=" "$ROOT/.env"; then sed -i.bak "s|^$1=.*|$1=$2|" "$ROOT/.env" && rm -f "$ROOT/.env.bak"; else echo "$1=$2" >> "$ROOT/.env"; fi; }
if [ "$OS" = "Darwin" ]; then
  cur=$(grep -E '^REMOTION_BROWSER_EXECUTABLE=' "$ROOT/.env" | cut -d= -f2- || true)
  if [ -n "$cur" ] && [ -x "$cur" ]; then ok "shared headless Chrome: $cur"; else
    say "Installing shared headless Chrome outside the repo"
    SHARED="$HOME/Library/Caches/video-studio/chrome-headless-shell"
    (cd "$ROOT" && npx remotion browser ensure >/dev/null)
    bin=$(find "$ROOT/node_modules/.remotion" -type f -name chrome-headless-shell -perm -u+x 2>/dev/null | head -1)
    [ -n "$bin" ] || die "could not find Remotion's chrome-headless-shell under node_modules/.remotion"
    rel="${bin#$ROOT/node_modules/.remotion/}"
    mkdir -p "$SHARED"; ditto "$ROOT/node_modules/.remotion" "$SHARED"
    rm -rf "$ROOT/node_modules/.remotion"
    set_env REMOTION_BROWSER_EXECUTABLE "$SHARED/$rel"
    ok "REMOTION_BROWSER_EXECUTABLE=$SHARED/$rel (in .env)"
  fi
fi

say "Checking environment"
bash "$ROOT/tools/scripts/check-env.sh" || true
say "Running smoke test (renders a 2 s test video)"
bash "$ROOT/tools/scripts/smoke-test.sh"
