# Preset: default-youtube (long-form, 16:9)
Starting point. Refine this after every video with the `bake-in` skill, or replace it by sampling a reference with `style-sampling`.

## Pacing / rough cut
- max-gap 0.30 s, pad 0.06 s. Snappy but not breathless.
- Keep the last good take of each line. No ums, no restarts.

## Audio
- Voice: -14 LUFS, ceiling -1 dB.
- Music: -24 dB, ducked under speech, fade in 1.5 s, fade out 2.5 s.

## Color
- LUT: none yet (add one to `assets/luts/` and name it here). Intensity 0.8, saturation 1.15, contrast 1.03.

## Brand
- Primary: #00D1FF (electric blue). Secondary: #FFFFFF. Dark background: #0B0F1A. Light background: #F4F6FA.
- Font: Montserrat ExtraBold for headlines and captions, Inter for body. Put the .ttf files in `assets/fonts/`.

## Captions
- Word-by-word pop, 3 words per line, uppercase, white with the current word in #00D1FF.
- Size 86 at 1920×1080, y = 0.80, horizontally centered. Hidden during full-screen graphics.

## Graphics
- Frequency: something on screen every 8–15 s. A full-screen graphic every 30–60 s.
- Types:
  1. **Full-screen dark**: #0B0F1A with a subtle blue grid, big headline or diagram.
  2. **Full-screen light**: #F4F6FA, dark text. Alternate with dark.
  3. **Keyword pop**: one or two words, upper third, scale-in with overshoot.
  4. **Number counter**: counts up to the number on the trigger word.
  5. **Card/screenshot**: a rounded card with a soft shadow showing a website, tool or tweet. Real screenshots beat invented UI.
  6. **Chapter title**: full-screen, 1.5 s.
- Texture stack on all full-screen graphics: film grain (subtle), scan lines (5% opacity), glow, lens distortion around -5 at the edges, chromatic aberration ±3 px.
- Motion: 200–350 ms ease-out-back in, 150 ms ease-in out. Nothing static for more than 2 s.

## SFX
- Rules from the `sfx` skill. Caption-word clicks: OFF for long-form.

## Thumbnail
- 1280×720. Face on the right (60–70% of the height), 2–4 words on the left in Montserrat ExtraBold, white plus one word in #00D1FF, thick black stroke.
- Background: dark #0B0F1A with a blue glow behind the subject. Bottom-right clear.
- Template: `thumbnail-templates/face-right.html`

## Export
- youtube4k, source fps.

## Changelog
- 2026-12-04: initial preset.
