#!/usr/bin/env bash
# Voice polish: rumble cut, gentle compression, loudness to target, hard limiter.
# Usage: scripts/audio_polish.sh <in.mp4> <out.mp4> [target_LUFS=-14] [limit_dB=-1]
# Video stream is copied untouched. Settings come from the preset (audio section).
set -euo pipefail
in="$1"; out="$2"; lufs="${3:--14}"; limit="${4:--1}"
lin=$(python3 -c "print(10**($limit/20))")
ffmpeg -y -loglevel error -i "$in" -c:v copy \
  -af "highpass=f=80,lowpass=f=16000,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,loudnorm=I=${lufs}:TP=${limit}:LRA=9,alimiter=limit=${lin}:level=false" \
  -ar 48000 -c:a aac -b:a 320k "$out"
echo "polished -> $out (target ${lufs} LUFS, ceiling ${limit} dB)"
