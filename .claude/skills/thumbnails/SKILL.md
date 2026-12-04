---
name: thumbnails
description: Design YouTube thumbnails (1280×720), giving 3 A/B variants from video frames, using HTML rendered with headless Chromium. Use for any thumbnail request.
---
# Thumbnails

## Principles (non-negotiable)
- **Readable at phone size.** Test by viewing the PNG scaled to 320×180. If you can't read it, it fails.
- **One idea, three elements max:** a face with a strong emotion + 2–5 words of text + one object or visual.
- Text adds to the title; it doesn't repeat it. Title "I let AI edit my videos for 30 days" → thumbnail text "EDITOR FIRED?"
- High contrast: the subject is brighter and more saturated than the background. Use a thick outline or drop shadow on the cut-out subject.
- Leave the bottom-right corner clear (YouTube's timestamp sits there).
- Stay consistent with the channel: fonts, colors and layout from the preset's **thumbnail** section.

## Process
1. Frames: `python3 scripts/thumb_frames.py <video> projects/<p>/thumbs/`. Look at `contact_sheet.jpg` and pick 2–3 frames with the strongest expression. Or use a photo the creator shot for it (best results).
2. Cut out the subject (background removal): `rembg` (`uv tool install "rembg[cli]"`, then `rembg i frame.jpg subject.png`).
3. Write `thumbs/v1.html`, a 1280×720 page: background (blurred frame, gradient or solid brand color), subject PNG large (60–70% of the height), text in the preset font, very bold, 2 colors max, an optional arrow, circle or object. Make v2 and v3 vary **one** big thing each (different text, different layout, different emotion/frame).
4. Render: `node scripts/render_html.mjs thumbs/v1.html thumbs/v1.png 1280 720`
5. QA: look at each PNG full size and at 320×180. Fix text that's too small or off-center.
6. Deliver: the 3 PNGs, each with a one-line reason and the matching title. Under 2 MB each (YouTube's limit); convert to JPG at quality 90 if needed.

## Learn the style
When the creator shares thumbnails that performed well (theirs or competitors'), analyze them (layout, text size, colors, face position, emotion) and update the preset's thumbnail section.
