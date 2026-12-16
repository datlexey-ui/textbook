# Naming convention

All names: English, lowercase, ASCII, words joined by `-`, fields joined by `_`.

| Item | Pattern | Example |
|---|---|---|
| Project folder | `YYYY-MM-DD_topic-slug` | `2026-12-15_ai-income-split` |
| Script | `script_vNN.md` | `script_v02.md` |
| Voiceover | `YYYY-MM-DD_topic-slug_voiceover_vNN.mp3` | `2026-12-15_ai-income-split_voiceover_v01.mp3` |
| Image | `object-name_vNN.png` | `money-fund_v01.png` |
| Test fragment | `YYYY-MM-DD_topic-slug_FORMAT_test_vNN.mp4` | `2026-12-15_ai-income-split_9x16_test_v01.mp4` |
| Draft / final video | `YYYY-MM-DD_topic-slug_FORMAT_vNN.mp4` | `2026-12-15_ai-income-split_9x16_v03.mp4` |
| Shared rules docs | `topic_general_vNN.md` (bump on big rewrites) | `design-code.md` is the live copy |

- `FORMAT` is `9x16`, `16x9` or `1x1`.
- After each round of edits save `v02`, `v03`, ... Never overwrite; earlier versions stay so you can go back.
- Dates are the project start date, not the render date.
