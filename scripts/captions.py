#!/usr/bin/env python3
"""Word-by-word "pop" captions from a words.json (cut timeline).

Usage:
  python3 scripts/captions.py <words.json> <out.ass> [--w 1920 --h 1080] [--words-per-line 3]
         [--font "Montserrat ExtraBold"] [--size 90] [--color FFFFFF] [--highlight 00D1FF]
         [--y 0.78] [--upper]
Then either burn in:      ffmpeg -i cut.mp4 -vf "ass=out.ass" ...
or render an overlay:     python3 scripts/captions.py ... --overlay out.mov --duration 123.4
(transparent ProRes 4444 .mov for CapCut: drop it on a track above the video)
Colors are RGB hex. The current word is shown in the highlight color, slightly bigger.

Modes:
  --mode pop     (default) current word highlighted + scaled, group pops in
  --mode reveal  whole phrase visible; words already spoken are full white, upcoming words dimmed
  --mode static  whole phrase on screen for its duration, no animation at all (creator's default for clips)
                 (clean "authority" look: --outline 0 --shadow 2, sentence case)
Emphasis: set "emph": true on words in words.json -> drawn in --emph-font (e.g. a serif italic),
  --emph-scale bigger, in --emph-color. That gives the mixed sans + serif editorial look.
"""
import argparse, json, subprocess


def ass_color(rgb):  # RRGGBB -> &H00BBGGRR
    return f"&H00{rgb[4:6]}{rgb[2:4]}{rgb[0:2]}".upper()


def ts(t):
    h, r = divmod(max(t, 0), 3600); m, s = divmod(r, 60)
    return f"{int(h)}:{int(m):02d}:{s:05.2f}"


def groups(words, n, max_gap=0.6):
    cur = []
    for w in words:
        if cur and (len(cur) >= n or w["s"] - cur[-1]["e"] > max_gap
                    or cur[-1]["w"].endswith((".", "?", "!"))):
            yield cur; cur = []
        cur.append(w)
    if cur:
        yield cur


def layout_y(a, t):
    """vertical caption position for time t, from a podcast_vertical layout.json if given"""
    for seg in a.layouts:
        if seg["start"] - 1e-3 <= t < seg["end"]:
            return a.y_split if seg["layout"] == "split" else a.y
    return a.y


def build(words, a):
    a.layouts = json.load(open(a.layout)) if a.layout else []
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {a.w}
PlayResY: {a.h}
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,{a.font},{a.size},{ass_color(a.color)},{ass_color(a.color)},&H00000000,&H80000000,{0 if a.regular else 1},0,0,0,100,100,0,0,1,{a.size // 16 if a.outline is None else a.outline},{max(1, a.size // 30) if a.shadow is None else a.shadow},5,40,40,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []
    hi = ass_color(a.highlight); base = ass_color(a.color)
    gs = list(groups(words, a.words_per_line))
    if a.mode == "static":
        for i, g in enumerate(gs):
            end = g[-1]["e"] + 0.15
            if i + 1 < len(gs):
                nxt = gs[i + 1][0]["s"]
                end = nxt if nxt - g[-1]["e"] < 0.4 else min(end, nxt)   # no flicker between close phrases
            t = " ".join((x["w"].upper() if a.upper else x["w"]) for x in g)
            y = int(a.h * layout_y(a, (g[0]["s"] + g[-1]["e"]) / 2))
            lines.append(f"Dialogue: 0,{ts(g[0]['s'])},{ts(end)},Cap,,0,0,0,,{{\\pos({a.w // 2},{y})}}{t}")
        return head + "\n".join(lines) + "\n"
    for g in gs:
        for k, w in enumerate(g):
            start = w["s"]
            end = g[k + 1]["s"] if k + 1 < len(g) else g[-1]["e"] + 0.15
            parts = []
            for j, x in enumerate(g):
                t = x["w"].upper() if a.upper else x["w"]
                if x.get("emph"):
                    sc = int(a.emph_scale * 100)
                    t = (r"{\fn" + a.emph_font + r"\i1\c" + ass_color(a.emph_color) + rf"\fscx{sc}\fscy{sc}}}" + t
                         + r"{\fn" + a.font + r"\i0\c" + base + r"\fscx100\fscy100}")
                if a.mode == "reveal":
                    if j > k:
                        t = r"{\alpha&H99&}" + t + r"{\alpha&H00&}"
                    parts.append(t)
                elif j == k and not x.get("emph"):
                    parts.append(r"{\c" + hi + r"\fscx112\fscy112}" + t + r"{\c" + base + r"\fscx100\fscy100}")
                else:
                    parts.append(t)
            y = int(a.h * layout_y(a, (g[0]["s"] + g[-1]["e"]) / 2))  # layout at the middle of the phrase
            pop = r"{\pos(" + f"{a.w // 2},{y}" + r")}"
            if k == 0 and a.mode == "pop":  # the group pops in
                pop += r"{\fscx80\fscy80\t(0,90,\fscx100\fscy100)}"
            lines.append(f"Dialogue: 0,{ts(start)},{ts(end)},Cap,,0,0,0,,{pop}{' '.join(parts)}")
    return head + "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("words"); ap.add_argument("out")
    ap.add_argument("--w", type=int, default=1920); ap.add_argument("--h", type=int, default=1080)
    ap.add_argument("--words-per-line", type=int, default=3)
    ap.add_argument("--font", default="Montserrat ExtraBold"); ap.add_argument("--size", type=int, default=90)
    ap.add_argument("--color", default="FFFFFF"); ap.add_argument("--highlight", default="00D1FF")
    ap.add_argument("--y", type=float, default=0.78, help="vertical center, 0=top 1=bottom")
    ap.add_argument("--upper", action="store_true")
    ap.add_argument("--layout", help="layout.json from podcast_vertical.py: captions sit on the seam in split shots")
    ap.add_argument("--y-split", type=float, default=0.5, help="caption y during split (stacked) shots")
    ap.add_argument("--hide", help="JSON list of [start,end] ranges with no captions (full-screen graphics)")
    ap.add_argument("--mode", choices=["pop", "reveal", "static"], default="pop")
    ap.add_argument("--regular", action="store_true", help="non-bold base weight")
    ap.add_argument("--outline", type=int); ap.add_argument("--shadow", type=int)
    ap.add_argument("--emph-font", default="Playfair Display"); ap.add_argument("--emph-color", default="FFFFFF")
    ap.add_argument("--emph-scale", type=float, default=1.35)
    ap.add_argument("--fontsdir", default="assets/fonts")
    ap.add_argument("--overlay", help="also render a transparent .mov overlay to this path")
    ap.add_argument("--duration", type=float); ap.add_argument("--fps", default="30")
    a = ap.parse_args()
    words = json.load(open(a.words))
    if a.hide:
        rng = json.load(open(a.hide))
        words = [w for w in words if not any(s - 0.05 <= w["s"] < e for s, e in rng)]
    open(a.out, "w").write(build(words, a))
    print(f"captions -> {a.out}")
    if a.overlay:
        dur = a.duration or (words[-1]["e"] + 0.5)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
                        f"color=c=black@0.0:s={a.w}x{a.h}:r={a.fps}:d={dur:.3f},format=rgba",
                        "-vf", f"ass={a.out}:fontsdir={a.fontsdir}:alpha=1",
                        "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le",
                        a.overlay], check=True)
        print(f"overlay -> {a.overlay}")


if __name__ == "__main__":
    main()
