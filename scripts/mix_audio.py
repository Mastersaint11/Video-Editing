#!/usr/bin/env python3
"""Mix SFX cues and a music bed under the voice of a video.

Usage:
  python3 scripts/mix_audio.py <video> <out.mp4> [--cues cues.json] [--music bed.mp3]
         [--music-db -24] [--duck] [--stems-dir DIR]

cues.json: [{"t": 3.42, "sfx": "pop", "db": -12}, {"t": 10.0, "sfx": "whoosh", "db": -8}]
  "sfx" is a file name in assets/sfx (without .wav) or a path.
--duck      lowers the music further while the voice is speaking (sidechain compression).
--stems-dir also writes sfx.wav and music.wav as separate full-length tracks
            (for the CapCut handoff: drop each on its own audio track at 0:00).
"""
import argparse, json, os, subprocess

FMT = "aformat=sample_rates=48000:channel_layouts=stereo"


def probe_dur(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", p],
                       capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def sfx_graph(cues, first_input, dur, sfx_dir):
    """returns (input args, filter list, output label) for all SFX cues"""
    args, fc, labels = [], [], []
    for k, c in enumerate(cues):
        path = c["sfx"] if os.path.exists(c["sfx"]) else os.path.join(sfx_dir, c["sfx"] + ".wav")
        args += ["-i", path]
        ms = int(round(c["t"] * 1000))
        fc.append(f"[{first_input + k}:a]{FMT},volume={c.get('db', -10)}dB,adelay={ms}|{ms}[s{k}]")
        labels.append(f"[s{k}]")
    fc.append("".join(labels) + f"amix=inputs={len(labels)}:normalize=0,apad,atrim=0:{dur:.3f}[sfx]")
    return args, fc, "[sfx]"


def music_graph(music, idx, db, dur):
    args = ["-stream_loop", "-1", "-i", music]
    fc = [f"[{idx}:a]{FMT},volume={db}dB,atrim=0:{dur:.3f},afade=t=in:d=1.5,"
          f"afade=t=out:st={max(0, dur - 2.5):.3f}:d=2.5[mus0]"]
    return args, fc, "[mus0]"


def run(cmd):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error"] + cmd, check=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--cues"); ap.add_argument("--music")
    ap.add_argument("--music-db", type=float, default=-24); ap.add_argument("--duck", action="store_true")
    ap.add_argument("--sfx-dir", default="assets/sfx"); ap.add_argument("--stems-dir")
    a = ap.parse_args()
    dur = probe_dur(a.video)
    cues = json.load(open(a.cues)) if a.cues else []

    inputs, fc, layers = ["-i", a.video], [], []
    if a.duck and a.music:
        fc.append(f"[0:a]{FMT},asplit[voice][key]")
    else:
        fc.append(f"[0:a]{FMT}[voice]")
    layers.append("[voice]")
    if cues:
        i, f, lbl = sfx_graph(cues, 1, dur, a.sfx_dir); inputs += i; fc += f; layers.append(lbl)
    if a.music:
        i, f, lbl = music_graph(a.music, len(cues) + 1, a.music_db, dur); inputs += i; fc += f
        if a.duck:
            fc.append(f"{lbl}[key]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[mus]")
            lbl = "[mus]"
        layers.append(lbl)
    fc.append("".join(layers) + f"amix=inputs={len(layers)}:normalize=0,alimiter=limit=0.89[out]")
    run(inputs + ["-filter_complex", ";".join(fc), "-map", "0:v?", "-map", "[out]",
                  "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", a.out])
    print(f"mixed {len(cues)} SFX{' + music' if a.music else ''} -> {a.out}")

    if a.stems_dir:
        os.makedirs(a.stems_dir, exist_ok=True)
        if cues:
            i, f, lbl = sfx_graph(cues, 0, dur, a.sfx_dir)
            run(i + ["-filter_complex", ";".join(f), "-map", lbl, os.path.join(a.stems_dir, "sfx.wav")])
        if a.music:
            i, f, lbl = music_graph(a.music, 0, a.music_db, dur)
            run(i + ["-filter_complex", ";".join(f), "-map", lbl, os.path.join(a.stems_dir, "music.wav")])
        print(f"stems -> {a.stems_dir}")


if __name__ == "__main__":
    main()
