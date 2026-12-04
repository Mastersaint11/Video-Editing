#!/usr/bin/env python3
"""Finish a vertical short in one go: graphics -> captions -> SFX -> audio polish -> export.

Usage: python3 scripts/assemble_short.py <spec.json>

spec.json:
{
  "base": "renders/c01/base_topaz.mp4",          # vertical video (picture); audio is taken from "audio"
  "audio": "renders/c01/cut.mp4",                # source of the voice track (the cut)
  "graphics": [{"file": "graphics/c01/g01.mp4", "start": 0, "end": 2.75}],   # full-screen or alpha .mov
  "captions": {"words": "renders/c01/captions.words.json", "layout": "renders/c01/vert.layout.json",
               "args": ["--mode", "reveal", "--font", "Inter", "--size", "70", ...]},
  "sfx": [{"t": 7.25, "sfx": "whoosh", "db": -20}],
  "music": null, "music_db": -24,
  "out": "renders/c01/clip01_v2.mp4"
}
  "handoff": "handoff/c01"   # optional: also writes clip_noSFX.mp4 + sfx.wav stem + cues.txt for CapCut
Paths are relative to the spec file's folder. Captions are automatically hidden while a graphic is up.
"""
import json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def run(cmd):
    subprocess.run(cmd, check=True)


def main():
    spec_path = os.path.abspath(sys.argv[1]); root = os.path.dirname(spec_path)
    s = json.load(open(spec_path))
    p = lambda x: x if os.path.isabs(x) else os.path.join(root, x)
    tmp = tempfile.mkdtemp(prefix="asm-")
    gfx = s.get("graphics", [])

    # 1. picture + voice + graphics (one encode)
    inputs = ["-i", p(s["base"]), "-i", p(s.get("audio", s["base"]))]
    fc, last = [], "[0:v]"
    fc.append("[0:v]scale=1080:1920:flags=lanczos,setsar=1,fps=30000/1001[b0]"); last = "[b0]"
    for k, g in enumerate(gfx):
        inputs += ["-i", p(g["file"])]
        fc.append(f"[{k + 2}:v]scale=1080:1920,setpts=PTS+{g['start']}/TB[g{k}]")
        fc.append(f"{last}[g{k}]overlay=enable='between(t,{g['start']},{g['end']})':eof_action=pass[o{k}]")
        last = f"[o{k}]"
    step1 = os.path.join(tmp, "gfx.mp4")
    run(["ffmpeg", "-y", "-loglevel", "error"] + inputs + ["-filter_complex", ";".join(fc), "-map", last,
         "-map", "1:a", "-shortest", "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-c:a", "aac", "-b:a", "320k", step1])

    # 2. captions (hidden under graphics)
    cur = step1
    if s.get("captions"):
        c = s["captions"]; hide = os.path.join(tmp, "hide.json"); ass = os.path.join(tmp, "cap.ass")
        json.dump([[g["start"], g["end"]] for g in gfx if g.get("hide_captions", True)], open(hide, "w"))  # lower-thirds keep captions
        cmd = ["python3", os.path.join(HERE, "captions.py"), p(c["words"]), ass, "--w", "1080", "--h", "1920", "--hide", hide] + c.get("args", [])
        if c.get("layout"):
            cmd += ["--layout", p(c["layout"])]
        run(cmd)
        fonts = os.path.join(HERE, "..", "assets", "fonts")
        cur = os.path.join(tmp, "cap.mp4")
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", step1, "-vf", f"ass={ass}:fontsdir={fonts}",
             "-c:v", "libx264", "-crf", "16", "-preset", "fast", "-c:a", "copy", cur])

    # 2b. CapCut handoff: the same clip without SFX, so the creator places/adjusts SFX in CapCut
    ho = p(s["handoff"]) if s.get("handoff") else None
    if ho:
        os.makedirs(ho, exist_ok=True)
        pol0 = os.path.join(tmp, "pol0.mp4")
        run([os.path.join(HERE, "audio_polish.sh"), cur, pol0, "-14", "-1"])
        run([os.path.join(HERE, "export.sh"), pol0, os.path.join(ho, "clip_noSFX.mp4"), "shorts"])
        with open(os.path.join(ho, "cues.txt"), "w") as f:
            f.write("SFX cue list (time in clip -> file in sfx/, level). sfx.wav = all cues on one track, drop at 0:00.\n")
            for c in s.get("sfx", []):
                f.write(f"{int(c['t'] // 60)}:{c['t'] % 60:05.2f}  {c['sfx']}.wav  {c.get('db', -18)} dB\n")

    # 3. SFX + music
    if s.get("sfx") or s.get("music"):
        cues = os.path.join(tmp, "cues.json"); json.dump(s.get("sfx", []), open(cues, "w"))
        mixed = os.path.join(tmp, "mix.mp4")
        cmd = ["python3", os.path.join(HERE, "mix_audio.py"), cur, mixed, "--sfx-dir", os.path.join(HERE, "..", "assets", "sfx")]
        if s.get("sfx"):
            cmd += ["--cues", cues]
        if ho:
            cmd += ["--stems-dir", ho]
        if s.get("music"):
            cmd += ["--music", p(s["music"]), "--music-db", str(s.get("music_db", -24)), "--duck"]
        run(cmd); cur = mixed

    # 4. polish + export (single final encode)
    pol = os.path.join(tmp, "pol.mp4")
    run([os.path.join(HERE, "audio_polish.sh"), cur, pol, "-14", "-1"])
    run([os.path.join(HERE, "export.sh"), pol, p(s["out"]), "shorts"])
    print("done ->", p(s["out"]))


if __name__ == "__main__":
    main()
