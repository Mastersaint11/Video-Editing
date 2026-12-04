#!/usr/bin/env bash
# Turn a 16:9 clip into 9:16 (1080x1920).
# Usage: scripts/reframe_vertical.sh <in.mp4> <out.mp4> [mode=crop|blur] [x_center=0.5]
#   crop: fills the frame, crops around x_center (0=left edge, 1=right edge of the source).
#         Find x_center by looking at a frame: where is the speaker's face?
#   blur: whole 16:9 frame in the middle over a blurred, zoomed copy (good for screen shares).
set -euo pipefail
in="$1"; out="$2"; mode="${3:-crop}"; xc="${4:-0.5}"
if [ "$mode" = "blur" ]; then
  vf="split[bg][fg];[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40,eq=brightness=-0.08[b];[fg]scale=1080:-2[f];[b][f]overlay=(W-w)/2:(H-h)/2,setsar=1"
else
  vf="scale=-2:1920,crop=1080:1920:'min(max(iw*${xc}-540,0),iw-1080)':0,setsar=1"
fi
ffmpeg -y -loglevel error -i "$in" -filter_complex "[0:v]${vf}[v]" -map "[v]" -map 0:a? \
  -c:v libx264 -preset fast -crf 17 -pix_fmt yuv420p -c:a copy "$out"
echo "vertical ($mode) -> $out"
