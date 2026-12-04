---
name: style-sampling
description: Copy an editing style from a reference video (YouTube, Instagram, TikTok link) into a new preset. Use when the creator says "copy this style" or shares a reference.
---
# Style sampling
1. Download: `yt-dlp -f "bv*[height<=1080]+ba/b" -o "projects/_refs/%(id)s.%(ext)s" <url>`. Install yt-dlp if missing.
2. Analyze:
   - Cut rhythm: `ffmpeg -i ref.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null - 2>&1 | grep pts_time` gives shot changes per minute.
   - Visuals: extract a frame every 2 s into a contact sheet, plus frames at every scene change, and study them. Note caption style (font, size, colors, position, words per line, animation), graphic types, backgrounds, textures (grain, scan lines, glow, halftone, blur vignette), zoom/punch-ins, B-roll frequency, color look, and how the first 5 s hook works.
   - Audio: SFX density and types, music style and level.
3. Write `presets/<name>/preset.md` using the same sections as `presets/default-youtube/preset.md`.
4. **For a really accurate copy:** don't copy everything at once. Recreate the reference's effects **one at a time**: pick one effect, rebuild it frame-accurately (compare side by side), get it right, add it to the preset, then do the next.
5. Copy the *style*, never the content: no reusing their footage, music or logos.
