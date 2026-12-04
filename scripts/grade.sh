#!/usr/bin/env bash
# Color grade: optional .cube LUT blended at an intensity, then saturation/contrast.
# Usage: scripts/grade.sh <in.mp4> <out.mp4> [lut.cube|none] [lut_intensity=0.8] [saturation=1.2] [contrast=1.0]
set -euo pipefail
in="$1"; out="$2"; lut="${3:-none}"; mix="${4:-0.8}"; sat="${5:-1.2}"; con="${6:-1.0}"
if [ "$lut" != "none" ] && [ -f "$lut" ]; then
  vf="split[a][b];[b]lut3d=file='${lut}'[l];[a][l]blend=all_mode=normal:all_opacity=${mix},eq=saturation=${sat}:contrast=${con},format=yuv420p"
else
  vf="eq=saturation=${sat}:contrast=${con},format=yuv420p"
fi
ffmpeg -y -loglevel error -i "$in" -filter_complex "[0:v]${vf}[v]" -map "[v]" -map 0:a? \
  -c:v libx264 -preset fast -crf 16 -c:a copy "$out"
echo "graded -> $out"
