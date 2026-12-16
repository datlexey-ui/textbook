# Video studio

Agent-driven video production (Claude Code or Codex + Remotion). Each video is its own isolated project folder; shared style and rules live in one place; only approved videos reach `final-videos/`.

Agents: read [`AGENTS.md`](AGENTS.md) (Claude Code loads it through `CLAUDE.md`).

> The repo also holds `textbook.pdf` / `book.html` (source material). They are not part of the studio tooling.

## Layout

```
.
├── AGENTS.md                  # pipeline + rules the agent follows (read first)
├── CLAUDE.md                  # imports AGENTS.md for Claude Code
├── open-preview.command       # macOS double-click: Remotion Studio for latest project
├── .agents/skills, .claude/skills   # 14 official Remotion agent skills
├── style-and-rules/           # shared across ALL videos
│   ├── style-description/design-code.md
│   ├── editing-rules/editing-rules.md
│   ├── pitfalls.md            # lessons learned, read before every edit
│   ├── naming-convention.md
│   ├── voice.md  model-routing.md
│   ├── references/  fonts/  shared-graphics/
├── projects/
│   ├── _template/             # blueprint for new projects
│   └── YYYY-MM-DD_topic-slug/ # one per video (created by new-project.sh)
│       ├── PROJECT.md  feedback.md
│       ├── 01-script/  02-audio/{voiceover,music,sfx}/  03-images/
│       ├── 04-edit-project/   # this video's own Remotion project
│       ├── 05-draft-videos/   # test fragments + drafts, _vNN
│       └── 06-subtitles-and-transcripts/
├── final-videos/              # approved only
├── tools/scripts/             # setup, check, new, render, preview, approve, transcribe, frames, tts
└── docs/source-video-analysis.md
```

## Setup (once per computer)

macOS (Homebrew) or Linux/WSL, Node.js ≥ 20:

```bash
git clone https://github.com/datlexey-ui/textbook.git && cd textbook
bash tools/scripts/setup.sh              # node, ffmpeg, whisper.cpp + model, npm install, Remotion skills, smoke test
bash tools/scripts/setup.sh --with-hyperframes   # optional: HyperFrames skills too
bash tools/scripts/check-env.sh          # re-check anytime (exit 0 = ready)
```

Add API keys later in `.env` (copied from `.env.example`): `ELEVENLABS_API_KEY`, `ELEVENLABS_VOICE_ID`.

## Daily use

| Step | Command |
|---|---|
| New project | `bash tools/scripts/new-project.sh ai-income-split --format 9x16 --title "Who gets AI money"` |
| Live preview | `bash tools/scripts/preview.sh ai-income-split` (or double-click `open-preview.command`) |
| Voiceover | `node tools/scripts/tts-elevenlabs.mjs ai-income-split 01-script/narration.txt` |
| Transcribe (timecodes) | `bash tools/scripts/transcribe.sh <audio-or-video> [out-dir] --lang ru` |
| SRT → captions JSON | `node tools/scripts/srt-to-captions.mjs <file.srt>` |
| Frames from a reference/draft | `bash tools/scripts/extract-frames.sh <video> [out-dir] --every 2` |
| Test fragment | `bash tools/scripts/render.sh ai-income-split --test` |
| Draft (auto `_vNN`) | `bash tools/scripts/render.sh ai-income-split` |
| Approve → final | `bash tools/scripts/approve.sh ai-income-split <draft>.mp4` |
| Verify studio | `bash tools/scripts/smoke-test.sh` |

Or just tell the agent in chat: "New video about X, 2 minutes, vertical" — it follows `AGENTS.md`.

## Isolation

- Each project has its own Remotion code (`04-edit-project/`), assets, drafts and transcripts. Deleting a project folder removes only that video.
- Dependencies are installed once at the root (npm workspaces `projects/2*/04-edit-project`), so new projects cost no extra disk.
- `04-edit-project/public/` holds symlinks to the project's `02-audio`, `03-images` and the shared `fonts`/`shared-graphics`; use `staticFile("images/x.png")`.
- Media files (`*.mp4`, `*.mp3`, `*.wav`, ...) and `final-videos/` content are git-ignored; keep them on disk or in cloud storage.

## Troubleshooting

- Render hangs with `delayRender() "Waiting for root component to load"` on macOS: headless Chrome fails when run from inside `~/Documents`. `setup.sh` installs one shared copy in `~/Library/Caches/video-studio/` and sets `REMOTION_BROWSER_EXECUTABLE` in `.env`. If a cleanup app empties Caches, re-run `setup.sh`.
- Remotion cannot download its headless Chrome: set `REMOTION_BROWSER_EXECUTABLE` in `.env` to a local Chrome/Chromium.
- `whisper-cli` missing on macOS: `brew install whisper-cpp`.
