---
name: capcut-handoff
description: Package the edit for CapCut, with every layer as a separate file and an import guide, so the creator can finish, adjust and export in CapCut. Default delivery format for this channel.
---
# CapCut handoff
CapCut has no official MCP/API for Claude. Instead of remote-controlling it (fragile, takes over the screen), deliver a layer pack that drops straight onto the timeline.

## Folder: `projects/<p>/handoff/`
| File | CapCut track | Start |
|------|--------------|-------|
| `01_aroll.mp4` (cut + audio polish + grade) | Main track | 0:00 |
| `graphics/gNN_*.mov` (transparent) | Overlay tracks | time listed in `timeline.md` |
| `captions.mov` (transparent, full length) | Top overlay track | 0:00 |
| `audio/sfx.wav` (full length) | Audio track 1 | 0:00 |
| `audio/music.wav` (full length, already ducked) | Audio track 2 | 0:00 |
| `preview.mp4` (everything flattened) | for reference only | |

Full-length layers (captions, sfx, music) all start at 0:00, so they line up automatically. Only graphics need placing; `timeline.md` lists each one's start time (timecode, e.g. `00:01:23.12`).

## timeline.md must include
Footage fps, project resolution, and the list of graphics with start times. Then the import steps: New project → Import the handoff folder → drag `01_aroll.mp4` to the main track → drag the 0:00 layers on → place graphics at their times → Export (same fps, 1080p or 4K, Higher bitrate).

## Also always render `preview.mp4`
The fully flattened version (`mix_audio.py` + burned graphics/captions), so the creator can approve it without CapCut, and so a no-app workflow works too.

## Later: automating CapCut
Community projects exist that generate CapCut draft files (`draft_content.json`) directly. Search GitHub for "CapCut draft API" (they change often). Evaluate one only if the handoff pack becomes a bottleneck. DaVinci Resolve Studio 21.1+ has an official MCP, which is the better route for full app control.
