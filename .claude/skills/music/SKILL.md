---
name: music
description: Find and add background music under the voice (copyright-free from YouTube, or a file the creator provides), ducked under speech.
---
# Music
1. Source: the creator's file in `assets/music/`, or search YouTube for copyright-free / no-copyright music matching the preset's music vibe. Download audio with `yt-dlp -x --audio-format mp3 -o "assets/music/%(title)s.%(ext)s" <url>`. Note the source URL and license in `assets/music/README.md`. Prefer tracks that explicitly say free to use with attribution, and put any required credit in the video description. Offer 3 options when the creator hasn't chosen.
2. Mix: `python3 scripts/mix_audio.py in.mp4 out.mp4 --music <file> --music-db <preset, default -24> --duck --stems-dir handoff/audio`
3. The music must never compete with the voice. If you can't follow the words easily, lower it by 3 dB.
