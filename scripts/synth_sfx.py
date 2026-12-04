#!/usr/bin/env python3
"""Synthesize a starter SFX pack (no downloads, no licensing issues).

Usage: python3 scripts/synth_sfx.py [out_dir=assets/sfx]
Makes: click, pop, whoosh, swoosh_short, riser, impact, ding, typing, glitch, camera_shutter
Replace or extend with your own library; list every file in assets/sfx/README.md.
"""
import os, sys, wave
import numpy as np

SR = 48000


def env(n, a=0.002, d=None):
    t = np.arange(n) / SR
    e = np.minimum(1, t / max(a, 1e-4))
    if d:
        e *= np.exp(-t / d)
    return e


def save(path, x, gain=0.9):
    x = x / (np.max(np.abs(x)) + 1e-9) * gain
    pcm = (np.clip(x, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())


def noise(n, seed=0):
    return np.random.default_rng(seed).standard_normal(n)


def bandsweep(x, f0, f1):
    """crude moving band-pass: one-pole lowpass with sweeping cutoff minus a slower one"""
    n = len(x); fc = np.geomspace(f0, f1, n); y = np.zeros(n); z1 = z2 = 0.0
    for i in range(n):
        a = 1 - np.exp(-2 * np.pi * fc[i] / SR); b = 1 - np.exp(-2 * np.pi * fc[i] * 0.3 / SR)
        z1 += a * (x[i] - z1); z2 += b * (x[i] - z2); y[i] = z1 - z2
    return y


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "assets/sfx"
    os.makedirs(out, exist_ok=True)
    t = lambda s: np.arange(int(SR * s)) / SR
    # click: tiny filtered tick (caption words, UI)
    n = int(SR * 0.03); save(f"{out}/click.wav", bandsweep(noise(n, 1), 4000, 2500) * env(n, 0.0005, 0.004), 0.6)
    # pop: pitch-dropping sine blip (text/graphic appear)
    tt = t(0.09); f = 900 * np.exp(-tt * 25) + 300
    save(f"{out}/pop.wav", np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(tt), 0.001, 0.025))
    # whoosh: swept noise with swell (transitions, full-screen graphic in)
    n = int(SR * 0.6); sh = np.sin(np.linspace(0, np.pi, n)) ** 2
    save(f"{out}/whoosh.wav", bandsweep(noise(n, 2), 300, 6000) * sh, 0.8)
    n = int(SR * 0.25); sh = np.sin(np.linspace(0, np.pi, n)) ** 1.5
    save(f"{out}/swoosh_short.wav", bandsweep(noise(n, 3), 1500, 9000) * sh, 0.7)
    # riser: rising tone + noise (build-up before a reveal)
    tt = t(2.0); f = np.geomspace(200, 1600, len(tt))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bandsweep(noise(len(tt), 4), 500, 8000) * 0.5
    save(f"{out}/riser.wav", x * np.linspace(0, 1, len(tt)) ** 2, 0.8)
    # impact: sub thump + noise burst (big reveal, number)
    tt = t(0.8); f = 120 * np.exp(-tt * 6) + 40
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(tt), 0.001, 0.25) + noise(len(tt), 5) * env(len(tt), 0.0005, 0.03) * 0.6
    save(f"{out}/impact.wav", x)
    # ding: bell (success, checkmark, money)
    tt = t(1.2); x = sum(np.sin(2 * np.pi * fr * tt) * am for fr, am in [(1320, 1), (2640, .4), (3960, .2), (1760, .3)])
    save(f"{out}/ding.wav", x * env(len(tt), 0.001, 0.35), 0.7)
    # typing: random key ticks (text typing on)
    n = int(SR * 1.0); x = np.zeros(n); rng = np.random.default_rng(6)
    for p in np.cumsum(rng.integers(int(SR * .05), int(SR * .12), 12)):
        if p + 600 < n:
            x[p:p + 600] += bandsweep(noise(600, int(p)), 3000, 1800) * env(600, 0.0003, 0.004)
    save(f"{out}/typing.wav", x, 0.6)
    # glitch: stuttered bitcrushed noise
    n = int(SR * 0.35); x = noise(n, 7) * (np.sin(2 * np.pi * 37 * t(0.35)) > 0)
    save(f"{out}/glitch.wav", np.round(x * 4) / 4 * env(n, 0.001, 0.15), 0.6)
    # camera shutter: two clicks
    n = int(SR * 0.15); x = np.zeros(n); c = bandsweep(noise(900, 8), 6000, 2000) * env(900, 0.0002, 0.006)
    x[:900] += c; x[int(SR * .07):int(SR * .07) + 900] += c * .8
    save(f"{out}/camera_shutter.wav", x, 0.7)
    print("SFX pack ->", out, sorted(os.listdir(out)))


if __name__ == "__main__":
    main()
