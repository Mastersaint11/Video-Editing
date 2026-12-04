#!/usr/bin/env python3
"""Turn a 16:9 remote-interview clip (Zoom/Riverside style) into a 9:16 vertical, automatically.

Usage:
  python3 scripts/podcast_vertical.py <in.mp4> <out.mp4> [--w 1080 --h 1920] [--top left|right]

Detects the layout every 0.5 s:
  split  (two speakers side by side)  -> speakers stacked: one on top, one on the bottom
  full   (one speaker fills the frame) -> 9:16 crop centered on the detected face
Faces are found with OpenCV, so crops follow whoever is on screen.
Writes <out>.layout.json: [{"start":0,"end":4.5,"layout":"split"}, ...] so captions and
graphics can be placed per layout (e.g. captions on the seam for split, lower third for full).
Needs: pip install opencv-python-headless numpy
"""
import argparse, json, subprocess

import cv2
import numpy as np

CASCADE = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")


def faces(gray, x0=0, x1=None):
    sub = gray[:, x0:x1]
    fs = CASCADE.detectMultiScale(sub, 1.15, 5, minSize=(sub.shape[0] // 8, sub.shape[0] // 8))
    if len(fs) == 0:
        return None
    x, y, w, h = max(fs, key=lambda f: f[2] * f[3])
    return (x0 + x + w / 2, y + h / 2, h)


def analyze(path, step=0.5):
    cap = cv2.VideoCapture(path)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    W = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); H = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    mid = W // 2; out = []
    for fi in range(0, n, max(1, int(fps * step))):
        cap.set(cv2.CAP_PROP_POS_FRAMES, fi)
        ok, frame = cap.read()
        if not ok:
            break
        g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32)
        # a hard vertical seam at the middle column = side-by-side layout
        seam = np.abs(g[:, mid - 1] - g[:, mid + 1]).mean()
        base = np.median([np.abs(g[:, x - 1] - g[:, x + 1]).mean() for x in range(W // 8, W - W // 8, W // 16)])
        split = seam > max(12, 3 * base)
        g8 = g.astype(np.uint8)
        if split:
            out.append({"t": fi / fps, "layout": "split", "L": faces(g8, 0, mid), "R": faces(g8, mid, W)})
        else:
            out.append({"t": fi / fps, "layout": "full", "F": faces(g8)})
    cap.release()
    return out, W, H, fps, n / fps


def smooth(samples, dur, min_len=1.0):
    labs = [s["layout"] for s in samples]
    # median filter over 3 samples kills single-frame flickers
    labs = [max(set(labs[max(0, i - 1):i + 2]), key=labs[max(0, i - 1):i + 2].count) for i in range(len(labs))]
    segs = []
    for s, l in zip(samples, labs):
        if segs and segs[-1]["layout"] == l:
            segs[-1]["samples"].append(s)
        else:
            segs.append({"layout": l, "start": s["t"], "samples": [s]})
    for a, b in zip(segs, segs[1:]):
        a["end"] = b["start"]
    segs[-1]["end"] = dur
    # merge segments that are too short into their neighbour
    merged = []
    for sg in segs:
        if merged and sg["end"] - sg["start"] < min_len:
            merged[-1]["end"] = sg["end"]; merged[-1]["samples"] += sg["samples"]
        else:
            merged.append(sg)
    return merged


def med(vals, default):
    vals = [v for v in vals if v is not None]
    return float(np.median(vals)) if vals else default


def seg_filter(sg, k, W, H, ow, oh, top):
    s, e = sg["start"], sg["end"]
    trim = f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS"
    if sg["layout"] == "split":
        half = W // 2
        ch = int(round(half * (oh / 2) / ow)) // 2 * 2          # crop height for the half-panel aspect
        parts = []
        for side, x0 in (("L", 0), ("R", half)):
            fy = med([p[side][1] for p in sg["samples"] if p.get(side)], H * 0.42)
            y = int(min(max(fy - ch * 0.45, 0), H - ch))
            parts.append(f"crop={half}:{ch}:{x0}:{y},scale={ow}:{oh // 2}:flags=lanczos")
        a, b = (parts[0], parts[1]) if top == "left" else (parts[1], parts[0])
        return (f"{trim},split[s{k}a][s{k}b];[s{k}a]{a}[t{k}];[s{k}b]{b}[b{k}];"
                f"[t{k}][b{k}]vstack,setsar=1[v{k}]")
    cw = int(round(H * ow / oh)) // 2 * 2
    fx = med([p["F"][0] for p in sg["samples"] if p.get("F")], W / 2)
    x = int(min(max(fx - cw / 2, 0), W - cw))
    return f"{trim},crop={cw}:{H}:{x}:0,scale={ow}:{oh}:flags=lanczos,setsar=1[v{k}]"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("inp"); ap.add_argument("out")
    ap.add_argument("--w", type=int, default=1080); ap.add_argument("--h", type=int, default=1920)
    ap.add_argument("--top", choices=["left", "right"], default="left", help="which split-screen speaker goes on top")
    ap.add_argument("--sharpen", type=float, default=0.6, help="unsharp amount after upscaling (0 = off)")
    a = ap.parse_args()
    samples, W, H, fps, dur = analyze(a.inp)
    segs = smooth(samples, dur)
    fc = [seg_filter(sg, k, W, H, a.w, a.h, a.top) for k, sg in enumerate(segs)]
    post = f",unsharp=5:5:{a.sharpen}:5:5:0" if a.sharpen > 0 else ""
    fc.append("".join(f"[v{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0{post},format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.inp, "-filter_complex", ";".join(fc),
                    "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "fast", "-crf", "16",
                    "-c:a", "copy", a.out], check=True)
    lay = [{"start": round(s["start"], 3), "end": round(s["end"], 3), "layout": s["layout"]} for s in segs]
    json.dump(lay, open(a.out.rsplit(".", 1)[0] + ".layout.json", "w"), indent=1)
    print(f"{len(segs)} layout segments ({', '.join(s['layout'] for s in lay)}) -> {a.out}")


if __name__ == "__main__":
    main()
