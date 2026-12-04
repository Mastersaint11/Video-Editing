#!/usr/bin/env python3
"""Turn a 16:9 remote-interview clip (Zoom/Riverside style) into a 9:16 vertical, automatically.

Usage:
  python3 scripts/podcast_vertical.py <in.mp4> <out.mp4> [--w 1080 --h 1920] [--top left|right]

Detects the layout every 0.5 s:
  split  (two speakers side by side)  -> speakers stacked: one on top, one on the bottom
  full   (one speaker fills the frame) -> 9:16 crop centered on the detected face
Faces are found with OpenCV, so crops follow whoever is on screen.

--mode speaker (recommended, needs --edl + --words): ONE consistent 9:16 shot of whoever is talking.
  EDL items carry "speaker": "left" | "right" (which side of the split screen that person is on).
  The face is kept at the same size (--face 0.20 of frame height) and height (--eye-y 0.36) in every
  shot, so cuts between split-screen and full-screen sources don't jump around.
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
    fs = CASCADE.detectMultiScale(sub, 1.1, 6, minSize=(sub.shape[0] // 7, sub.shape[0] // 7))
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


def is_split(frame):
    g = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32); W = g.shape[1]; mid = W // 2
    seam = np.abs(g[:, mid - 1] - g[:, mid + 1]).mean()
    base = np.median([np.abs(g[:, x - 1] - g[:, x + 1]).mean() for x in range(W // 8, W - W // 8, W // 16)])
    return seam > max(12, 3 * base)


def refine(path, segs, fps):
    """move each layout boundary to the exact frame where the layout switches"""
    cap = cv2.VideoCapture(path)
    for a, b in zip(segs, segs[1:]):
        lo, hi = int((b["start"] - 0.5) * fps), int(b["start"] * fps)
        want = b["layout"] == "split"; t = b["start"]
        cap.set(cv2.CAP_PROP_POS_FRAMES, max(0, lo)); flags = []
        for fi in range(max(0, lo), hi + 3):
            ok, fr = cap.read()
            flags.append((fi, ok and is_split(fr) == want))
        for (f1, m1), (_, m2) in zip(flags, flags[1:]):   # two matching frames in a row: skips blended transition frames
            if m1 and m2:
                t = (f1 - 0.5) / fps; break       # half a frame early: trim never puts the switch frame on the wrong side
        a["end"] = b["start"] = t
    cap.release()
    return segs


def dense_layout(path, step=3, min_len=0.3):
    """layout segments from a seam check every `step` frames (the 0.5 s face samples are too coarse
    and miss short full-frame shots); runs shorter than min_len are absorbed"""
    cap = cv2.VideoCapture(path); fps = cap.get(cv2.CAP_PROP_FPS); n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    marks, fi = [], 0
    while fi < n:
        cap.set(cv2.CAP_PROP_POS_FRAMES, fi); ok, fr = cap.read()
        if not ok:
            break
        marks.append((fi / fps, "split" if is_split(fr) else "full")); fi += step
    cap.release()
    runs = []
    for t, lay in marks:
        if runs and runs[-1]["layout"] == lay:
            runs[-1]["end"] = t
        else:
            runs.append({"start": t, "end": t, "layout": lay})
    for r in runs[1:-1]:                                  # absorb flickers
        if r["end"] - r["start"] < min_len:
            r["layout"] = None
    out = []
    for r in runs:
        lay = r["layout"] or (out[-1]["layout"] if out else "full")
        if out and out[-1]["layout"] == lay:
            out[-1]["end"] = r["end"]
        else:
            out.append({"start": r["start"], "end": r["end"], "layout": lay})
    for a, b in zip(out, out[1:]):
        a["end"] = b["start"]
    out[0]["start"] = 0.0; out[-1]["end"] = n / fps
    return out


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
    if not vals:
        return default
    m = float(np.median(vals)); dev = np.median([abs(v - m) for v in vals]) or 1.0
    keep = [v for v in vals if abs(v - m) <= 3 * dev]
    return float(np.median(keep)) if keep else m


def q25(vals, default):
    vals = [v for v in vals if v is not None]
    return float(np.percentile(vals, 25)) if vals else default


def speaker_timeline(edl, words):
    """[(start, end, speaker)] on the cut timeline, from EDL items with a "speaker" field"""
    by_i = {w["i"]: w for w in words}; out = []
    for it in edl:
        ws = [by_i[i] for i in range(it["from_word"], it["to_word"] + 1) if i in by_i]
        if ws:
            out.append([ws[0]["s"], ws[-1]["e"], it.get("speaker", "right")])
    for a, b in zip(out, out[1:]):  # close the gaps: switch speaker halfway through the pause
        m = (a[1] + b[0]) / 2; a[1] = m; b[0] = m
    if out:
        out[0][0] = 0.0
    return out


def speaker_segments(samples, layout_segs, spk, dur, min_len=0.5):
    cuts = sorted({0.0, dur} | {s["start"] for s in layout_segs} | {x[0] for x in spk})
    segs = []
    for a, b in zip(cuts, cuts[1:]):
        if b - a < 1e-3:
            continue
        mid = (a + b) / 2
        lay = next(s["layout"] for s in layout_segs if s["start"] <= mid < s["end"] + 1e-6)
        who = next((x[2] for x in spk if x[0] <= mid < x[1] + 1e-6), "right")
        sm = [x for x in samples if a - 0.25 <= x["t"] < b + 0.25 and x["layout"] == lay]
        # never merge across a layout change (a split crop on a full frame shows an empty background)
        if segs and segs[-1]["layout"] == lay and (b - a < min_len or segs[-1]["who"] == who):
            segs[-1]["end"] = b; segs[-1]["samples"] += sm
        else:
            segs.append({"start": a, "end": b, "layout": lay, "who": who, "samples": sm})
    return segs


def borrow_faces(segs):
    """segments with no face detections take the samples of the nearest segment with the same layout/speaker"""
    def key(sg):
        return ("L" if sg["who"] == "left" else "R") if sg["layout"] == "split" else "F"
    for i, sg in enumerate(segs):
        if any(p.get(key(sg)) for p in sg["samples"]):
            continue
        for j in sorted(range(len(segs)), key=lambda j: abs(j - i)):
            o = segs[j]
            if o["layout"] == sg["layout"] and key(o) == key(sg) and any(p.get(key(o)) for p in o["samples"]):
                sg["samples"] = o["samples"]; break
    return segs


def global_sizes(segs):
    """one face height per (layout, person) for the whole clip, so the zoom never jumps between shots"""
    out = {}
    for sg in segs:
        key = (sg["layout"], sg["who"]) if sg["layout"] == "split" else ("full", "")
        k = ("L" if sg["who"] == "left" else "R") if sg["layout"] == "split" else "F"
        out.setdefault(key, []).extend(p[k][2] for p in sg["samples"] if p.get(k))
    return {key: (float(np.percentile(v, 25)) if v else None) for key, v in out.items()}


def speaker_filter(sg, k, W, H, ow, oh, face_frac, eye_y, sizes=None):
    s, e = sg["start"], sg["end"]
    if sg["layout"] == "split":
        key = "L" if sg["who"] == "left" else "R"
        x0, x1 = (0, W // 2) if key == "L" else (W // 2, W)
        fx = med([p[key][0] for p in sg["samples"] if p.get(key)], (x0 + x1) / 2)
        fy = med([p[key][1] for p in sg["samples"] if p.get(key)], H * 0.4)
        fh = q25([p[key][2] for p in sg["samples"] if p.get(key)], H * 0.2)
    else:
        x0, x1 = 0, W
        fx = med([p["F"][0] for p in sg["samples"] if p.get("F")], W / 2)
        fy = med([p["F"][1] for p in sg["samples"] if p.get("F")], H * 0.4)
        fh = q25([p["F"][2] for p in sg["samples"] if p.get("F")], H * 0.25)
    if sizes:
        g = sizes.get((sg["layout"], sg["who"]) if sg["layout"] == "split" else ("full", ""))
        fh = g or fh
    ch = min(H, fh / face_frac)                     # crop height that gives the target face size
    cw = ch * ow / oh
    if cw > x1 - x0:                                # panel too narrow: shrink crop to fit it
        cw = x1 - x0; ch = cw * oh / ow
    cw, ch = int(cw) // 2 * 2, int(ch) // 2 * 2
    x = int(min(max(fx - cw / 2, x0), x1 - cw))
    y = int(min(max(fy - ch * eye_y, 0), H - ch))
    return (f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS,crop={cw}:{ch}:{x}:{y},"
            f"scale={ow}:{oh}:flags=lanczos,setsar=1[v{k}]")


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
    ap.add_argument("--mode", choices=["stack", "speaker"], default="stack")
    ap.add_argument("--edl"); ap.add_argument("--words", help="cut.words.json (cut timeline)")
    ap.add_argument("--face", type=float, default=0.26, help="face height as a fraction of output height")
    ap.add_argument("--eye-y", type=float, default=0.58, help="face center height in the frame (0=top)")
    ap.add_argument("--sharpen", type=float, default=0.6, help="unsharp amount after upscaling (0 = off)")
    a = ap.parse_args()
    samples, W, H, fps, dur = analyze(a.inp)
    segs = refine(a.inp, dense_layout(a.inp), fps)
    if a.mode == "speaker":
        spk = speaker_timeline(json.load(open(a.edl)), json.load(open(a.words)))
        segs = borrow_faces(speaker_segments(samples, segs, spk, dur))
        sizes = global_sizes(segs)
        fc = [speaker_filter(sg, k, W, H, a.w, a.h, a.face, a.eye_y, sizes) for k, sg in enumerate(segs)]
    else:
        fc = [seg_filter(sg, k, W, H, a.w, a.h, a.top) for k, sg in enumerate(segs)]
    post = f",unsharp=5:5:{a.sharpen}:5:5:0" if a.sharpen > 0 else ""
    fc.append("".join(f"[v{k}]" for k in range(len(segs))) + f"concat=n={len(segs)}:v=1:a=0{post},format=yuv420p[v]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.inp, "-filter_complex", ";".join(fc),
                    "-map", "[v]", "-map", "0:a?", "-c:v", "libx264", "-preset", "fast", "-crf", "16",
                    "-c:a", "copy", a.out], check=True)
    lay = [{"start": round(s["start"], 3), "end": round(s["end"], 3), "layout": s["layout"] if a.mode == "stack" else "single",
            **({"who": s["who"]} if "who" in s else {})} for s in segs]
    json.dump(lay, open(a.out.rsplit(".", 1)[0] + ".layout.json", "w"), indent=1)
    print(f"{len(segs)} segments ({', '.join(s['layout'] + ('/' + s['who'] if 'who' in s else '') for s in lay)}) -> {a.out}")


if __name__ == "__main__":
    main()
