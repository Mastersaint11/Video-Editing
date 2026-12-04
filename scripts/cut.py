#!/usr/bin/env python3
"""Render a rough cut from an EDL and remap word timestamps onto the new timeline.

Usage:
  python3 scripts/cut.py <video> <edl.json> <words.json> <out.mp4> [--pad 0.06] [--max-gap 0.35]

edl.json is a list of kept ranges, by word index (preferred) or by seconds:
  [{"from_word": 0, "to_word": 41, "note": "intro, take 3"},
   {"start": 63.2, "end": 80.5}]

Inside each kept range, silences longer than --max-gap between words are removed
automatically (this kills pauses, ums are removed by leaving them out of the EDL).
Writes <out>.words.json: the words that survived, with timestamps on the cut timeline
(use it for captions, graphics timing, SFX placement and shorts).
"""
import argparse, json, subprocess


def build_segments(edl, words, pad, max_gap, keep_order=False):
    segs = []
    for item in edl:
        if "from_word" in item:
            ws = words[item["from_word"]: item["to_word"] + 1]
            # split on long internal silences
            start = ws[0]["s"]
            for a, b in zip(ws, ws[1:]):
                if b["s"] - a["e"] > max_gap:
                    segs.append([start - pad, a["e"] + pad])
                    start = b["s"]
            segs.append([start - pad, ws[-1]["e"] + pad])
        else:
            segs.append([item["start"], item["end"]])
    segs = [[max(0.0, s), e] for s, e in segs]
    merged = []
    for s, e in (segs if keep_order else sorted(segs)):
        if merged and merged[-1][0] <= s <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], e)
        else:
            merged.append([s, e])
    return merged


def remap(words, segs):
    out, offset = [], 0.0
    for s, e in segs:
        for w in words:
            if w["s"] >= s - 1e-3 and w["e"] <= e + 1e-3 and not any(o["i"] == w["i"] for o in out[-40:]):
                out.append({**w, "s": round(w["s"] - s + offset, 3), "e": round(w["e"] - s + offset, 3)})
        offset += e - s
    return out, offset


def has_audio(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                        "stream=index", "-of", "csv=p=0", video], capture_output=True, text=True)
    return bool(r.stdout.strip())


def render(video, segs, out):
    audio = has_audio(video)
    parts, labels = [], []
    for k, (s, e) in enumerate(segs):
        parts.append(f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS[v{k}]")
        lbl = f"[v{k}]"
        if audio:
            fo = max(0.0, e - s - 0.012)
            # 12 ms fades at every cut so there are no clicks
            parts.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,"
                         f"afade=t=in:d=0.012,afade=t=out:st={fo:.3f}:d=0.012[a{k}]")
            lbl += f"[a{k}]"
        labels.append(lbl)
    parts.append("".join(labels) + f"concat=n={len(segs)}:v=1:a={1 if audio else 0}[v]" + ("[a]" if audio else ""))
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-filter_complex", ";".join(parts),
           "-map", "[v]"] + (["-map", "[a]", "-c:a", "aac", "-b:a", "320k"] if audio else []) + [
           "-c:v", "libx264", "-preset", "fast", "-crf", "16", "-pix_fmt", "yuv420p", out]
    subprocess.run(cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("edl"); ap.add_argument("words"); ap.add_argument("out")
    ap.add_argument("--pad", type=float, default=0.06)
    ap.add_argument("--max-gap", type=float, default=0.35)
    ap.add_argument("--keep-order", action="store_true", help="keep EDL order (e.g. a cold-open hook moved to the front)")
    a = ap.parse_args()
    edl, words = json.load(open(a.edl)), json.load(open(a.words))
    segs = build_segments(edl, words, a.pad, a.max_gap, a.keep_order)
    render(a.video, segs, a.out)
    new_words, dur = remap(words, segs)
    json.dump(new_words, open(a.out.rsplit(".", 1)[0] + ".words.json", "w"), indent=0)
    json.dump(segs, open(a.out.rsplit(".", 1)[0] + ".segments.json", "w"))
    print(f"{len(segs)} segments, {dur:.1f}s -> {a.out}")


if __name__ == "__main__":
    main()
