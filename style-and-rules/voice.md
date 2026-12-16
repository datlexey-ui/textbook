# Voice settings

| Setting | Value |
|---|---|
| Provider | ElevenLabs (API) — alternative providers allowed |
| Voice name | _set after choosing in the provider UI_ |
| Voice ID | stored in `.env` as `ELEVENLABS_VOICE_ID` |
| Model | `ELEVENLABS_MODEL_ID` in `.env` |
| Language | _e.g. en / ru_ |

How to choose: listen to voices in the provider UI and tell the agent the name, or describe the feeling the audience should get and ask the agent for 2–3 options.

Own recording: record in a quiet room, clean with a noise-removal tool, drop into the project's `02-audio/voiceover/`.

Cost reference (verify current pricing): ElevenLabs API about $0.08 per 1,000 characters at the time the source guide was made.
