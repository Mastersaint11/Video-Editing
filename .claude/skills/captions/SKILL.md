---
name: captions
description: Word-by-word animated captions from the cut's word timestamps, styled by the preset. Outputs a transparent overlay (.mov) for CapCut or burns them in.
---
# Captions
`python3 scripts/captions.py rough_cut.words.json captions.ass [style args from preset] --overlay handoff/captions.mov --duration <cut duration>`
- Style args (font, size, colors, words-per-line, y position, uppercase) come from the preset's **captions** section. Fonts go in `assets/fonts/`.
- Long-form 1920×1080: size ~80–90, y 0.80, 3 words per line. Shorts 1080×1920: size ~95–110, y 0.62–0.70 (above the platform UI), 2–3 words.
- **Captions must be horizontally centered.** The script positions them at the frame center; check one frame.
- Hide captions while a full-screen graphic is showing: remove those words from the words list before rendering.
- To burn in instead: `ffmpeg -i video.mp4 -vf "ass=captions.ass:fontsdir=assets/fonts" -c:a copy out.mp4`
- Check spelling of names and brands in `words.json` first; WhisperX gets them wrong. Fix the `w` fields.
