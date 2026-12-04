---
name: shorts
description: Turn a long-form video (or any footage) into vertical Shorts/Reels/TikToks. Finds the best standalone moments, cuts, reframes to 9:16, adds captions, hook text and SFX, and exports.
---
# Shorts / clips

## 1. Find clips (use the transcript, not guesses)
From `rough_cut.words.json` / `transcript.txt`, find 3–8 candidates of **20–60 s**. Score each 1–10 on:
- **Hook**: do the first 2 s make you stop scrolling? (bold claim, question, number, conflict)
- **Standalone**: does it make sense without the rest of the video?
- **Payoff**: does it deliver an insight, punchline or result before the end?
- **Loop/CTA**: does the ending land cleanly, ideally looping back to the start?
Write `projects/<p>/shorts_plan.md`: rank, word range, hook line, score, title idea. Pick the top ones (or the creator's picks).

## 2. Build each clip
**Remote interviews, default = speaker mode:** give each EDL item `"speaker": "left"|"right"` and run `python3 scripts/podcast_vertical.py cut.mp4 base.mp4 --mode speaker --edl clip_edl.json --words cut.words.json --w 608 --h 1080 --sharpen 0` (native res for the Topaz upscale; see `higgsfield`). It shows whoever is talking, full-height, with one zoom per person for the whole clip (no jumping), switches layout on the exact frame, and never merges across a layout change. The creator rejected the stacked split ("bad editing when he is moving all around the screen").
**QA every clip before sending (creator's first rule):** a frame every 0.25 s contact sheet, plus every layout/speaker cut frame-by-frame (±2 frames). Reject any frame with an empty background crop, a cut-off face, a zoom jump, text over the face, or a half-cropped source callout. Then check loudness (-14 LUFS, -1 dBTP) and one full-size frame per graphic.
**Assemble:** `python3 scripts/assemble_short.py spec.json` (graphics, static captions, SFX, polish, export in one go). Add `"handoff": "../../handoff/cNN"` to also write `clip_noSFX.mp4`, `sfx.wav` (all SFX on one track, drop at 0:00) and `cues.txt` so the creator can place SFX in CapCut.
**Stacked mode (legacy):** `python3 scripts/podcast_vertical.py cut.mp4 vert.mp4`. It auto-detects side-by-side vs single-speaker shots and stacks or face-crops each section, writing `vert.layout.json`. Pass that to `captions.py --layout` so captions sit on the seam in split shots.
**If the source is an already-edited video:** it may contain its own chapter cards (blurred background + title) and text callouts. Find chapter cards with a sharpness check (Laplacian variance drops sharply), and look at a frame every 2 s of the clip. Cover them with the preset's own full-screen cards (question card, big number). A crop that cuts a callout in half looks broken.

1. Write an EDL for the clip's word range (you can tighten it: drop weaker sentences inside), then:
   `python3 scripts/cut.py <source> clip_edl.json words.json renders/short01_cut.mp4 --max-gap 0.2`. Shorts are snappier than long-form.
2. Reframe: `scripts/reframe_vertical.sh short01_cut.mp4 short01_v.mp4 crop <x_center>`. Find x_center by looking at a frame (where's the face?). Use `blur` mode for screen shares or two-person shots.
3. Captions *after* reframing, at 1080×1920: `python3 scripts/captions.py short01_cut.words.json short01.ass --w 1080 --h 1920 --size 100 --y 0.66 --words-per-line 2 --upper`, then burn in.
4. Hook: follow the preset. IG presets never open on text: the hook is the first spoken line (cold open), with a name tag at ~1.5 s.
5. SFX/music per the `shorts-punchy` preset, then `scripts/export.sh ... shorts`.

## 3. Deliver
Clips go to `~/Downloads/<slug>_short01.mp4` etc., plus for each one a title, a description with 3 hashtags, and the hook line.
