# AGENTS.md — video studio rules

Read this file first in every session. Then, before any editing work, read:

1. `style-and-rules/style-description/design-code.md` — how videos look.
2. `style-and-rules/editing-rules/editing-rules.md` — how videos move and are timed.
3. `style-and-rules/pitfalls.md` — mistakes already fixed; never repeat them.
4. `style-and-rules/naming-convention.md` — how every file and folder is named.
5. The current project's `PROJECT.md`.

Language: every folder name, file name, doc, comment and code identifier is in **English**. Spoken narration may be in any language; the files that hold it are still named in English.

## Folder layout

| Path | Purpose |
|---|---|
| `projects/` | One isolated folder per video. Never share files between projects except through `style-and-rules/`. |
| `projects/_template/` | Blueprint copied by `tools/scripts/new-project.sh`. Do not edit it for a single video. |
| `style-and-rules/` | Everything reused across videos: design code, editing rules, pitfalls, references, fonts, shared graphics library, voice settings. |
| `final-videos/` | Only versions the owner has watched and approved. Nothing else goes here. |
| `tools/` | Setup, check, render, transcription and helper scripts. |

Inside each project (`projects/YYYY-MM-DD_topic-slug/`):

| Folder | Contents |
|---|---|
| `PROJECT.md` | Brief, specs, status checklist, decisions. |
| `01-script/` | `script_vNN.md` (narration + on-screen description per time range), `fact-check.md` (primary sources). |
| `02-audio/` | `voiceover/`, `music/`, `sfx/`. |
| `03-images/` | Images for this video (generated, coded, found). Reusable ones are also copied to `style-and-rules/shared-graphics/`. |
| `04-edit-project/` | This video's own Remotion project (code, compositions). Assets reach it through `public/` symlinks. |
| `05-draft-videos/` | Test fragments and draft renders, versioned `_vNN`. |
| `06-subtitles-and-transcripts/` | Whisper transcripts (`.srt`, `.json`), captions, extracted frames. |
| `feedback.md` | Every round of owner feedback, with timestamps. |

## Pipeline (work order) — never skip a gate

1. **Brief.** Clarify the topic, main idea, platform, format (9x16 / 16x9 / 1x1), target length, and voice source (own recording or generated). If earlier projects already settled these, reuse them. Record in `PROJECT.md`.
2. **Script.** Check primary sources first and log them in `01-script/fact-check.md`. Propose `01-script/script_v01.md`: for each time range give the narration and a short "On screen" description. The owner reads, edits and approves. **Gate: owner approves script.**
3. **Assets.** List every object the story needs. Reuse `style-and-rules/shared-graphics/` first; create only what is missing (code-drawn or generated). Show new images plus a short voice sample. **Gate: owner approves images and voice.**
4. **Voice.** Generate with `tools/scripts/tts-elevenlabs.mjs` (or use the owner's recording). Transcribe with `tools/scripts/transcribe.sh` to get word/phrase timings for sync.
5. **Test fragment.** Build a 10–15 s fragment with voice, graphics and a transition — pick the hardest part of the video (several objects, arrows, a transition to the next idea). Render with `tools/scripts/render.sh <project> --test`. Check: direction of motion is clear, captions are readable in time, objects appear exactly when the voice names them. **Gate: owner approves fragment.**
6. **Full video.** Build the whole video in the same style. Render drafts with `tools/scripts/render.sh <project>`; every change bumps `_vNN`. Check on a phone-size frame: nothing important under platform UI (see safe zones in `editing-rules.md`).
7. **Feedback loop.** Log each round in `feedback.md` (timestamp, exact phrase, screenshot if given). Apply, re-render, repeat.
8. **Pitfalls.** After fixes, add only *general* lessons to `style-and-rules/pitfalls.md` (not one-off choices like "this video's background is red").
9. **Approve.** When the owner accepts a draft, run `tools/scripts/approve.sh <project> <draft>` to copy it into `final-videos/`. Sources and the edit project stay in the project folder so the video can be changed later.

## Feedback the agent should ask for

Specific, not general: the exact timestamp, the exact phrase being spoken, and a screenshot if possible.

## Model routing (save limits)

- Strongest model: story, script, structure, final review ("is everything clear?").
- Cheaper/faster model: Remotion code, placing objects, timing tweaks, applying listed edits.

## Saving limits

- Keep one consistent style; reuse fonts, transitions and the graphics library so each video only creates what is missing.
- The first videos cost the most time and limits; later ones get cheaper as rules accumulate.

## Hard rules

- Never put anything in `final-videos/` without explicit owner approval.
- Never overwrite a version; create `_vNN+1`.
- Never commit API keys; keys live in `.env` (see `.env.example`).
- Remove small side-notes, margin remarks and decorative micro-labels from frames; nothing distracting.
- Any rule the owner states that applies to all videos goes into the rules files immediately.
