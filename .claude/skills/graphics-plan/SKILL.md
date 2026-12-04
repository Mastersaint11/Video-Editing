---
name: graphics-plan
description: Plan every on-screen graphic for the cut, from the transcript and the preset. Run before graphics-build. Spend real time here; the plan decides the quality.
---
# Graphics plan
Input: `rough_cut.words.json` + the preset's **graphics** section.
Output: `projects/<p>/graphics_plan.md`, a table with one row per graphic:

| # | in (s) | out (s) | trigger words | type | content | sfx |
|---|--------|---------|---------------|------|---------|-----|

Rules:
- Read the whole script first. Find the moments that need a visual: numbers, lists, names of tools/brands, before/after, claims, the hook, chapter changes, punchlines.
- Use only graphic types the preset defines (e.g. full-screen dark grid, full-screen light, lower-third, keyword pop, number counter, screenshot/card, chapter title).
- Frequency: follow the preset (e.g. "a graphic every 8–15 s, a full-screen every 30–60 s"). Alternate dark and light full-screens.
- Timing: a graphic appears *on* its trigger word, not after it. Use word timestamps.
- Every graphic gets an SFX (see `sfx`).
- Where the creator talks about something on a screen, plan a screen recording or screenshot instead of a made-up graphic, and list what to capture.
