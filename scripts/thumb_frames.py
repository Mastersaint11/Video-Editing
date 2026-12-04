#!/usr/bin/env python3
"""Pick candidate thumbnail frames: sharp frames spread across the video, plus a contact sheet.

Usage: python3 scripts/thumb_frames.py <video> <out_dir> [--n 24] [--keep 12]
Writes out_dir/frame_XX_<sec>.jpg (sharpest frames) and out_dir/contact_sheet.jpg.
Look at the contact sheet, pick frames with a strong expression / clear subject.
"""
import argparse, glob, os, subprocess

import numpy as np


def dur(v):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", v],
                                capture_output=True, text=True, check=True).stdout)


def sharpness(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-vf", "scale=320:-2,format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    img = np.frombuffer(raw, np.uint8)
    w = 320; img = img[: len(img) // w * w].reshape(-1, w).astype(float)
    lap = img[1:-1, 1:-1] * 4 - img[:-2, 1:-1] - img[2:, 1:-1] - img[1:-1, :-2] - img[1:-1, 2:]
    return lap.var()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out_dir")
    ap.add_argument("--n", type=int, default=24); ap.add_argument("--keep", type=int, default=12)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    d = dur(a.video); cands = []
    for k in range(a.n):
        t = d * (k + 0.5) / a.n
        p = os.path.join(a.out_dir, f"cand_{k:02d}.jpg")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", f"{t:.2f}", "-i", a.video,
                        "-frames:v", "1", "-q:v", "2", p], check=True)
        cands.append((sharpness(p), t, p))
    best = sorted(cands, reverse=True)[: a.keep]
    for _, _, p in cands:
        if p not in [b[2] for b in best]:
            os.remove(p)
    for i, (_, t, p) in enumerate(sorted(best, key=lambda x: x[1])):
        os.rename(p, os.path.join(a.out_dir, f"frame_{i:02d}_{t:07.2f}s.jpg"))
    frames = sorted(glob.glob(os.path.join(a.out_dir, "frame_*.jpg")))
    cols = 4; rows = (len(frames) + cols - 1) // cols
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-pattern_type", "glob", "-i",
                    os.path.join(a.out_dir, "frame_*.jpg"), "-vf",
                    f"scale=480:-2,drawtext=text='%{{eif\\:n\\:d}}':x=10:y=10:fontsize=36:fontcolor=yellow:box=1:boxcolor=black@0.6,tile={cols}x{rows}",
                    "-frames:v", "1", os.path.join(a.out_dir, "contact_sheet.jpg")], check=True)
    print(f"{len(frames)} frames + contact_sheet.jpg -> {a.out_dir}")


if __name__ == "__main__":
    main()
