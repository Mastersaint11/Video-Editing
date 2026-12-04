---
name: graphics-build
description: Build the planned graphics as animated HTML with HyperFrames and render each one to a transparent .mov overlay. Then QA every graphic.
---
# Graphics build

## Setup (once)
HyperFrames, by HeyGen, is open source: github.com/heygen-com/hyperframes. Follow its README to install. **Install its skills into this project's `.claude/skills/`, not globally**; they only need to be loaded when editing. If they land in `~/.claude/skills`, move them here.

## Build
- **One file per graphic.** This beats one long render: faster, and you can redo a single graphic.
- Every graphic is HTML/CSS/JS animated to the preset's style (fonts, colors, motion), rendered at the project resolution and fps, **with a transparent background** (ProRes 4444 / `yuva444p10le` .mov), so it sits on one track above the A-roll.
- Full-screen graphics get the preset's texture stack. Default look: film grain, scan lines, glow, slight lens distortion at the edges, a touch of chromatic aberration.
- Name files `g01_<slug>.mov` in `projects/<p>/handoff/graphics/`, and record each file's start time in `graphics_plan.md`.

## QA (always)
For each graphic: extract 3 frames (in, middle, out) composited over the A-roll, and check text spelling, centering, safe margins (5% from edges), contrast, and that nothing is cut off. Fix and re-render before moving on.

## Without HyperFrames (works today)
`node scripts/render_html_video.mjs page.html out.mov W H FPS SECONDS` renders any animated HTML page frame-accurately (CSS animations are seeked per frame; pages can define `window.renderFrame(t)` for counters and charts). `.mov` gives a transparent ProRes 4444 overlay, `.mp4` an opaque card. Preset templates live in `presets/<name>/templates/`.

## Still images
For simple text graphics, `scripts/render_html.mjs` renders still PNG cards, and ffmpeg can animate those (fade/scale). Use this as a fallback only.
