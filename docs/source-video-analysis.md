# Source video analysis

Source: "How to make AI videos in Codex and Claude Code / step-by-step guide" (YouTube `Dqrm5Cdbg58`, Russian, 31:50, channel Web3nity). Analyzed from the auto-transcript and screen-recording frames. Everything below is an English summary; this studio implements it.

## Chapters

| Time | Topic |
|---|---|
| 00:54 | How agent-driven production works |
| 02:47 | Environment setup |
| 05:22 | Project folders and naming convention |
| 07:32 | Pipeline and agent instructions (`AGENTS.md`) |
| 08:49 | Choosing a visual style, finding references |
| 12:20 | Turning references into rules (design code + editing rules) |
| 15:20 | Writing and approving the script |
| 16:43 | Preparing graphics |
| 18:34 | Voiceover (ElevenLabs) |
| 21:46 | Test fragment |
| 23:08 | Full assembly and edits |
| 24:34 | "Pitfalls" file (literally "rakes") |
| 26:02 | Saving limits |
| 27:55 | Costs |

## Mechanics

Agent gets a recording → transcript with timecodes + frames → picks segments, removes bad takes → writes code for graphics (Remotion / HyperFrames) → voice recorded or generated (ElevenLabs) → music/sfx as separate tracks → render → owner gives timed feedback → agent re-renders → fixes are saved as rules so later videos avoid them.

## Setup prompt (translated, from frame at 03:37)

> I want to make vertical videos with Remotion in this folder. Prepare everything so I can ask you to edit through chat. Check which programs are already on the computer and install what is missing: Node.js, Remotion, HyperFrames (as a helper program), FFmpeg for video and audio, and the official Remotion skills for my agent. For subtitles I need a way to get a speech transcript with timecodes — pick a suitable option for my computer. Use the official documentation. If any step must be done by me, explain exactly what to do.

Agent result shown: Node.js, FFmpeg, HyperFrames, `whisper-cli` (whisper.cpp, local, runs on Apple GPU), Remotion project with 13 official skills, test video "Editing works" with a moving circle and a short tone, checked in Remotion Studio.

## Folder prompt (translated, from frames at 07:15–07:45)

> I want to make videos in this folder regularly. Set up file storage and work order so we can return to old episodes and reuse finished graphics. First ask what content I'm making, for which platform, and whether I record my own voice or generate it. Create three main folders: "Sources" — a folder per video with script, audio, images, the editable edit project and draft videos; "Style and rules" — references, fonts, shared graphics, style description and editing rules; "Final videos" — versions I have watched and accepted. If files already exist here, look at how they are organized first and agree moves with me. In file names use the date, short topic, format and version number, e.g. `2026-11-17_money-from-ai_9x16_v01.mp4`. After edits save v02, v03 so we can return to previous versions.
>
> Work order: 1) We discuss the topic and main idea; you propose a script and briefly describe what will be on screen; I read and approve. 2) After the text is approved, prepare images and voice: use existing graphics from our library first, create what is missing; show me new images and a short voice sample before editing. 3) Build a 10–15 s test fragment with voice, graphics and a transition; I watch it and give edits; when it works, build the whole video. 4) Check the finished video, apply edits and save the accepted version to "Final videos". Sources and the edit project stay in the episode folder. Save this work order in `AGENTS.md` at the project root. State where to find the style description and editing rules, and read those files before each edit.

## Folder tree shown on screen (translated)

```
My videos/
├── Final videos/
├── Sources/                         -> projects/
│   ├── _Episode template/           -> projects/_template/
│   │   ├── 01_Script/
│   │   ├── 02_Audio/
│   │   ├── 03_Images/
│   │   ├── 04_Edit project/         (full Remotion project per episode)
│   │   ├── 05_Draft videos/
│   │   ├── 06_Subtitles and transcripts/
│   │   └── 2026-11-17_episode-template_general_v01.md
│   └── 2026-11-17_editing-test/
├── Style and rules/
│   ├── Shared graphics/
│   ├── Style description/
│   ├── Editing rules/
│   ├── References/
│   └── Fonts/
├── Open preview.command
├── AGENTS.md
├── README.md
└── remotion-project/
```

## Rules taught in the video

- Reference analysis prompt: "Watch this video. Break down background, fonts, illustration style, motion, captions and transitions. Explain what makes the story feel unified. Save it as design code and editing rules for our videos."
- Design code = look (background, headline size, colors, how people/buildings/money look, which graphics combine). Editing rules = motion (when objects appear, when arrows draw, caption hold time, when the camera moves on).
- Sequence per scene: subject → action → result; give time to read; then the next question.
- Design for phone: large readable captions; remove margin notes and micro-labels.
- Script: verify primary sources first; script has time ranges, narration and "On screen" description; spend real time on the script.
- Assets: agent lists objects needed; some drawn in code, some generated; all generated images go to a reusable library.
- Voice: ElevenLabs via API key (or another provider); choose voice in the provider UI or ask the agent for options; own voice: quiet room + cleanup tool; voice cloning possible.
- Test fragment: choose the hardest part; check motion direction, caption readability, sync of objects with voice.
- Feedback: always give exact timestamp + exact phrase + screenshot; check on a phone in Shorts/Reels UI (buttons, author name, description cover the frame).
- Pitfalls file: after edits, ask the agent to write general rules (e.g. finish a thought before a transition, arrows only after objects appear, split long captions into two lines); not one-off choices. `AGENTS.md` must say to read it before every edit.
- Final: MP4 to Final videos; the editable project stays for later changes.

## Costs and limits (as stated in the video; verify current prices)

- Save limits: keep one style; reuse fonts, transitions, graphics library; route story/review to the strongest model and code/timing to cheaper models.
- First videos consume far more limits; measure 1–2 videos before scaling.
- ElevenLabs API: about $0.08 per 1,000 characters (3,000 characters ≈ $0.24).
- Avatar video (HeyGen API): about $2.31 per minute.
- Closing advice: fewer, higher-quality videos beat mass AI-generated content.

## Not reproduced

Sponsored segment (an AI aggregator service and promo code) and the author's paid course/Telegram links are omitted.
