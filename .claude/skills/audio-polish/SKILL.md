---
name: audio-polish
description: Make the voice clear, loud and consistent (high-pass, compression, loudness normalization, hard limiter).
---
# Audio polish
`scripts/audio_polish.sh <in> <out> <LUFS> <limit_dB>`, with values from the preset's **audio** section.
- Defaults: -14 LUFS, -1 dB ceiling (YouTube/TikTok standard loudness).
- The video's source workflow: amplify, then a hard limiter at -6 dB. Use `-6` as the limit if the preset asks for that sound (denser, more saturated).
- Listen to a 10 s slice afterwards (`ffmpeg -ss 30 -t 10 ...`). If you hear hum, hiss or buzz, run **audio-enhance** *before* polish, then polish again.
