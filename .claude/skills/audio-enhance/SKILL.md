---
name: audio-enhance
description: Optional. Remove buzz, hum, hiss, room echo or background noise from speech (like Adobe Podcast Enhance). Run BEFORE audio-polish.
---
# Audio enhance
1. **Quick fix (try first):** ffmpeg denoise: `ffmpeg -i in.mp4 -c:v copy -af "afftdn=nf=-25,highpass=f=80,bandreject=f=60:w=4,bandreject=f=120:w=4" out.mp4`. The bandreject filters kill 60 Hz mains hum and its harmonic; use 50/100 in Europe.
2. **Heavy cleanup:** ClearerVoice-Studio (open source, github.com/modelscope/ClearerVoice-Studio). Install it in a project venv (`uv venv .venv && uv pip install clearvoice`). Use the `MossFormer2_SE_48K` speech-enhancement model on the extracted 48 kHz WAV, then remux onto the video. It's slow on CPU (about real time), so run it in the background.
3. Compare before/after on the same 10 s slice. Keep the enhanced version only if the voice still sounds natural (no robotic, underwater artifacts).
