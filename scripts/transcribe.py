#!/usr/bin/env python3
"""Transcribe footage with WhisperX and write word-level timestamps.

Usage:
  python3 scripts/transcribe.py <video> <out_dir> [--model large-v3] [--language en]

Writes:
  <out_dir>/words.json       [{"i": 0, "w": "This", "s": 0.12, "e": 0.30}, ...]
  <out_dir>/transcript.txt   one line per sentence: "[s-e] (#first-#last) text"
The word indices (#) are what the rough-cut EDL refers to.
"""
import argparse, json, os, subprocess, sys, tempfile


def run_whisperx(video, out_dir, model, language):
    try:
        import torch
        device = "cuda" if torch.cuda.is_available() else "cpu"
    except ImportError:
        device = "cpu"
    compute = "float16" if device == "cuda" else "int8"  # int8 is ~4x faster on CPU
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "audio.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", video, "-vn", "-ac", "1",
                    "-ar", "16000", wav], check=True)
    cmd = ["whisperx", wav, "--model", model, "--output_dir", tmp, "--output_format", "json",
           "--compute_type", compute, "--device", device, "--batch_size", "8"]
    if language:
        cmd += ["--language", language]
    subprocess.run(cmd, check=True)
    with open(os.path.join(tmp, "audio.json")) as f:
        return json.load(f)


def flatten(result):
    words, sentences = [], []
    for seg in result.get("segments", []):
        first = len(words)
        for w in seg.get("words", []):
            # words WhisperX couldn't align have no timestamps: interpolate later
            words.append({"i": len(words), "w": w.get("word", "").strip(),
                          "s": w.get("start"), "e": w.get("end")})
        if len(words) > first:
            sentences.append((first, len(words) - 1, seg.get("text", "").strip()))
    # fill missing timestamps from neighbours
    for k, w in enumerate(words):
        if w["s"] is None:
            w["s"] = words[k - 1]["e"] if k else 0.0
        if w["e"] is None:
            nxt = next((x["s"] for x in words[k + 1:] if x["s"] is not None), w["s"] + 0.3)
            w["e"] = max(w["s"] + 0.05, nxt)
        w["s"], w["e"] = round(w["s"], 3), round(w["e"], 3)
    return words, sentences


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out_dir")
    ap.add_argument("--model", default="large-v3", help="on CPU use small.en/medium.en for long videos"); ap.add_argument("--language", default="en")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    words, sentences = flatten(run_whisperx(a.video, a.out_dir, a.model, a.language))
    with open(os.path.join(a.out_dir, "words.json"), "w") as f:
        json.dump(words, f, indent=0)
    with open(os.path.join(a.out_dir, "transcript.txt"), "w") as f:
        for first, last, text in sentences:
            f.write(f"[{words[first]['s']:.2f}-{words[last]['e']:.2f}] (#{first}-#{last}) {text}\n")
    print(f"{len(words)} words, {len(sentences)} sentences -> {a.out_dir}")


if __name__ == "__main__":
    main()
