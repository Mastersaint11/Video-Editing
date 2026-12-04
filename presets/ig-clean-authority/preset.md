# Preset: ig-clean-authority
Reference: Jeremy Haynes Reel (instagram.com/p/DgfnhcuKMua), 1:59, 16:9 1920×1080 @ 30.
Feel: calm, expert, premium. Nothing flashy; the words and the data carry it.

## Format
- Output 1080×1920 (9:16) by default: `crop` mode, face centered, captions in the middle third.
- The reference itself is posted 16:9. Also offer a 1080×1350 (4:5) version if asked.
- Length 30–45 s. One continuous talking-head shot, no punch-in zooms, no jump-cut effects.

## Pacing
- max-gap 0.22 s, pad 0.05 s. Tight, but never chops a word.
- Start on the hook sentence. End on a complete thought.

## Captions (the main visual)
- `--mode reveal --font "Inter" --regular --size 62 --outline 0 --shadow 2 --words-per-line 6 --y 0.56` (1080×1920; use size 54 at 1920×1080).
- Sentence case, white, medium weight, no box, no outline, soft shadow only.
- Phrase chunks of 4–7 words on one line. The whole phrase shows at once; words not yet spoken are dimmed (about 40% opacity).
- Centered horizontally, just below the face / mid-chest.
- No emojis, no colored highlight words.

## Data graphics (full-screen, 1–2 per clip)
- Templates: `templates/big-number.html`, `templates/bar-limit.html` (edit DATA, render with `scripts/render_html_video.mjs`, about 3 s render time per second of video).
- Only where the speaker says a number, a limit, a comparison or "the biggest X".
- Background: near-black #0E0F10 with a soft radial vignette (lighter center #1A1B1C).
- Small label at the top: uppercase, letter-spaced 3px, #BDBDBD, about 22px: "THE BIGGEST RISK".
- Accent: green #4CC26B for the key line/label (e.g. a dotted limit line labeled "META'S API LIMIT").
- Chart style: flat grey bars #6B6B6B growing one by one; bars past the limit turn white. A thin baseline.
- Big-number card: number in green #4CC26B, Inter Bold, ~220px; caption below in white uppercase Inter Bold ~44px ("DIFFERENT SKILLS"); small label at top ("JEREMY AI").
- Bottom caption on charts: white uppercase, letter-spaced, ~22px ("TOO MANY REQUESTS IN TOO SHORT A TIME").
- Duration 5–9 s, elements animate in sequentially (0.15 s stagger), quick fade in/out. Captions hidden while a graphic is up.

## Color
- Natural, slightly warm, low saturation: saturation 1.0, contrast 1.05. No heavy LUT.

## Audio
- Voice -14 LUFS. **No music** (or very low, -30 dB). SFX: only a soft whoosh (-20 dB) on graphic in/out.

## Changelog
- 2026-12-04: created from the reference Reel.
