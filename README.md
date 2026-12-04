# Claude Video Editor

An AI video editing department for Claude Code: raw footage in, edited YouTube videos, Shorts and thumbnails out.
Based on the pipeline from Jason Cooperson's "How to Fully Automate Your Video Editing with Claude" course (notes in `docs/source-course-notes.md`), with Shorts, thumbnails and a CapCut handoff added.

## How to use
1. Open this folder as a project in Claude Code (desktop app: *Choose environment → New → pick this folder*; terminal: `cd` here and run `claude`).
2. First time: *"Run scripts/check_setup.sh and install anything missing."*
3. Then just talk to it:
   - *"Edit the newest video in my Downloads."* → runs the full pipeline, stops for your review
   - *"Make 5 Shorts from this video."*
   - *"Make 3 thumbnails for a video titled …"*
   - *"Copy the editing style of <link> into a new preset."*
   - After a video you like: *"Bake everything we learned into the preset and skills."*

## What's inside
| Path | What |
|------|------|
| `CLAUDE.md` | Main instructions: rules, pipeline, tools |
| `.claude/skills/` | One skill per step: `edit-video` (orchestrator), `intake`, `rough-cut`, `audio-polish`, `audio-enhance`, `color-grade`, `graphics-plan`, `graphics-build`, `captions`, `sfx`, `music`, `review`, `export`, `shorts`, `thumbnails`, `style-sampling`, `bake-in`, `capcut-handoff` |
| `presets/` | Your styles: the taste lives here (`default-youtube`, `shorts-punchy`) |
| `scripts/` | Tested tools: transcribe, cut, audio polish, grade, captions, SFX synth, mix, vertical reframe, export, thumbnail frames, HTML→PNG |
| `assets/` | SFX (starter pack included), music, LUTs, fonts, logos |
| `projects/` | One small folder of notes per video. **Video files are never committed** (see `.gitignore`) |

## Pipeline
intake → rough cut (WhisperX) → audio polish/enhance → color → graphics plan → graphics build (HyperFrames) → captions → SFX → music → **your review** → export → Shorts + thumbnails

## Dependencies
ffmpeg, Python 3 + numpy, WhisperX, yt-dlp, Node + Playwright (thumbnails), HyperFrames (graphics), optional rembg and ClearerVoice-Studio. Run `scripts/check_setup.sh` to see what's missing.

## The rule that makes it good
Every revision becomes a rule. When you fix something, have Claude write it into the preset or skill so the next video comes out right the first time.
