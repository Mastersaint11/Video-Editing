# Claude Video Editor: blueprint

Source: "How to Fully Automate Your Video Editing with Claude (Full Course)" by Jason Cooperson (80 min, YouTube damQlMUf3Y8). I read the full transcript. These are my notes, adapted to your goals: **thumbnails, Shorts/clips and long-form YT edits.**

## What his system is
A project folder (one "agent") that contains:
- `CLAUDE.md`: the master instructions for the "video department"
- `.claude/skills/`: one skill per step (he has 21), plus an **orchestrator** skill that runs them in order
- `presets/`: one folder per editing style. This holds his taste: fonts, colors, graphic types, SFX rules and export settings. **He says the presets are the part that matters most.**
- `assets/`: SFX library, LUTs, music, logos

## The pipeline (one skill each)
| # | Step | Tooling | Key details |
|---|------|---------|-------------|
| 1 | Intake | file paths | Point to raw footage by file path; don't upload it |
| 2 | Rough cut | **WhisperX** (local, free) | Needs word-level timestamps. Keep the *last best take*, drop retakes, ums and silences. Fix cuts by hand, then have Claude update the skill |
| 3 | Audio polish | ffmpeg | Amplify, then a hard limiter at -6 dB |
| 3b | Audio enhance (optional) | **ClearerVoice-Studio** | Removes mic buzz and background noise |
| 4 | Color grade | LUT + saturation | His settings: "autumn" LUT at 80% intensity, saturation 120 |
| 5 | Graphics + captions | **HyperFrames** (HeyGen, open source) | HTML animations rendered to transparent .mov, one layer per graphic. Plan, then build, then check, as separate skills |
| 6 | SFX | own library or synthesized | Placement rules per graphic type, e.g. a faint click on each caption word |
| 7 | Background music | yt-dlp (copyright-free) / Epidemic Sound MCP | Mixed well under the voice |
| 8 | Human review | you | Voice notes with fixes. Usually 1–2 rounds |
| 9 | Export | presets | YouTube 4K preset; keep the sequence frame rate (e.g. 23.976); encode once, no re-encoding |

Editor app is optional: Premiere (MCP bridge), DaVinci 21.1 (built-in MCP), Final Cut (SpliceKit), CapCut (unofficial), Instagram Edits, **or no app at all (ffmpeg only)**.

## His top tips
1. **Copy a style:** download a reference video with yt-dlp, analyze it, and save the result as a preset. For good results, rebuild its effects **one at a time**, frame by frame.
2. **His look for full-screen graphics:** film grain, scan lines, glow, slight lens distortion (about -5), light chromatic aberration. Alternate dark and light backgrounds.
3. **After every video you like:** "Go over this entire conversation, reverse-engineer what's on the timeline, and bake it into the preset and skills so the next video comes out like this on the first try."
4. Ask for thoroughness ("take as much time as you need"). A higher model and effort level gives better graphics.
5. The tools can now do the technical work. What still sets a video apart is creative direction and taste.

## Not covered in the video (we add these)
- **Thumbnails:** pick candidate frames (faces/expressions via ffmpeg scene detection), cut out the subject, add bold 3–5 word text and high contrast, and make 3 A/B variants at 1280×720. Learn your style from your best-performing thumbnails, like a preset.
- **Shorts/clips:** from the WhisperX transcript, score segments for hook, payoff and standalone sense. Cut 20–60 s, reframe to 9:16 (face tracking or center crop), burn in word-by-word captions, put the hook in the first 2 s, end on a loop or CTA. Export at 1080×1920.

## What works in this cloud session vs. your computer
- **Works here:** yt-dlp, ffmpeg, WhisperX (CPU, slower), HyperFrames (headless Chromium is installed), thumbnails, Shorts, ffmpeg-only full edits.
- **Needs your computer:** controlling Premiere, DaVinci or CapCut. Use the "no app" route here, or run Claude Code locally for app control.
- **This container is temporary.** Skills, presets and assets must be pushed to your GitHub repo or they're lost.
