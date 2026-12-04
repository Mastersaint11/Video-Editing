---
name: sfx
description: Sound design. Place sound effects on graphics, transitions and caption pops, using the SFX library and the placement rules below.
---
# SFX
Library: `assets/sfx/` (each file is described in `assets/sfx/README.md`). No library yet? Run `python3 scripts/synth_sfx.py` for a starter pack synthesized from math, with no licensing issues.

## Placement rules (the preset can override)
| Event | SFX | Level |
|-------|-----|-------|
| caption word pop (only when the preset asks) | click | -24 dB (very faint) |
| keyword / text pop-in | pop | -14 dB |
| full-screen graphic in / transition | whoosh or swoosh_short | -12 dB, starts 0.15 s before the cut |
| number / big reveal | impact (+ riser 2 s before) | -10 dB |
| success / money / checkmark | ding | -14 dB |
| text typing on | typing | -18 dB |
| glitch transition | glitch | -14 dB |
| screenshot appears | camera_shutter | -16 dB |

- Don't stack more than 2 SFX within 0.3 s.
- Write `projects/<p>/sfx_cues.json` (`[{"t":3.42,"sfx":"pop","db":-14}]`), then mix:
  `python3 scripts/mix_audio.py in.mp4 out.mp4 --cues sfx_cues.json --stems-dir handoff/audio`
- The first SFX pass in the source video was too quiet; lean louder, and check by ear against the voice.
