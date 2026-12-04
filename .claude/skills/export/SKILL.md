---
name: export
description: Final export with platform-correct settings, encoded once. Copies the result to ~/Downloads.
---
# Export
`scripts/export.sh <final_timeline.mp4> ~/Downloads/<slug>.mp4 youtube|youtube4k|shorts`
- Keep the source frame rate (e.g. 23.976, 30, 60); never convert.
- H.264 High, CRF 17, AAC 320k 48 kHz, BT.709, faststart. Upload `youtube4k` for long-form when quality matters; YouTube gives 4K uploads a better codec and bitrate.
- **Encode once.** Don't export and then re-encode again. If exporting from CapCut, the creator uses: 4K (or 1080p), same fps as the footage, "Higher" bitrate, H.264/HEVC, MP4.
- Always put a copy in `~/Downloads`.
