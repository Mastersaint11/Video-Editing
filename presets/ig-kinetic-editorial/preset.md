# Preset: ig-kinetic-editorial
Reference: Shaan Johari Reel (instagram.com/p/DgdqNYWxYX9), 9 s, 9:16 @ 30. Shown as a raw-vs-final comparison; the RIGHT side ("PROGRAM / claude_cut_v6") is the style.
Feel: cinematic, designed, magazine-like. Every few seconds something new happens.

## Format
- 1080×1920, 30 fps. Length 30–45 s.
- New visual idea every 1.5–3 s (the reference changes look roughly every 1.5 s).

## Color
- Warm amber/tungsten grade: shadows toward brown, highlights golden. Saturation 1.1, contrast 1.1, slight warm curve (lift reds/yellows). Soft vignette.

## Captions: mixed typography
- Base: bold sans (Inter Bold / Montserrat Bold), white, lowercase, 2–4 words, size ~70.
- Emphasis words: **serif italic** (Playfair Display Italic), 1.4–2× bigger, white (or deep red #8E1B1B for negative words like "never").
  Mark them with `"emph": true` in words.json: 1–2 per sentence, the word that carries the meaning.
- `--mode pop --font "Inter" --emph-font "Playfair Display" --emph-scale 1.6 --words-per-line 3 --size 70 --outline 0 --shadow 3`
- Position moves around the subject (left of the face, beside the shoulder), not fixed at the bottom.
- Text can sit **behind the head** (subject cut-out layered over the text). Needs a subject mask; see the `higgsfield` skill (remove_background, video).
- Kinetic moments: words flying in on a curved path, slight 3D perspective, motion blur.

## Signature moves (use 2–4 per clip)
1. **Text behind subject**: big serif word, the person's head/shoulders in front of it.
2. **Silhouette cut-away**: the person as a black silhouette on cream #F1EDE6, with a bronze ribbon #8A5A2B swooping behind, and big serif text. 1.5–2.5 s.
3. **Face-tracking HUD**: thin yellow #F2C230 corner brackets around the face, monospace (JetBrains Mono) readouts like "FACE 0.931  X 0693  Y 0792", crosshair marks.
4. **Big number**: yellow #F2C230 monospace/slab number ("10x") counting up, with a small word under it.
5. **Dashed callout bracket**: a white dashed box around a stacked caption ("end up / underneath / them.").
6. **Yellow highlight box** wiping over a word.

## Audio
- Voice -14 LUFS. Music: moody lo-fi/cinematic bed, -24 dB, ducked.
- SFX on every move: swoosh_short on fly-ins, click on HUD brackets, pop on numbers, whoosh on the silhouette cut.

## Production notes
- Moves 1 and 2 need a per-frame subject mask: Higgsfield `remove_background` (video). Everything else is HTML graphics (HyperFrames) plus ffmpeg.
- More expensive and slower than `ig-clean-authority`. Do one clip first and get approval before batching.

## Changelog
- 2026-12-04: created from the reference Reel.
