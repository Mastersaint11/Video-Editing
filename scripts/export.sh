#!/usr/bin/env bash
# Final export, one encode, platform-ready. Keeps the source frame rate (e.g. 23.976).
# Usage: scripts/export.sh <in> <out.mp4> [youtube|youtube4k|shorts]
#   youtube    1920x1080  H.264 High, CRF 17, AAC 320k 48kHz, +faststart
#   youtube4k  3840x2160  same settings (upload 4K even from 1080p footage for better YT bitrate)
#   shorts     1080x1920  for YouTube Shorts / TikTok / Reels
set -euo pipefail
in="$1"; out="$2"; target="${3:-youtube}"
case "$target" in
  youtube)   size="1920:1080" ;;
  youtube4k) size="3840:2160" ;;
  shorts)    size="1080:1920" ;;
  *) echo "unknown target $target"; exit 1 ;;
esac
ffmpeg -y -loglevel error -i "$in" \
  -vf "scale=${size}:force_original_aspect_ratio=decrease:flags=lanczos,pad=${size}:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p" \
  -c:v libx264 -profile:v high -preset slow -crf 17 -g 60 -bf 2 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 320k -ar 48000 -movflags +faststart "$out"
echo "exported ($target) -> $out"
