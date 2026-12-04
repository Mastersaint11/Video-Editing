// Render an animated HTML page to video, frame-accurately (local fallback for HyperFrames).
// Usage: node scripts/render_html_video.mjs <page.html> <out.mov|out.mp4> [width=1080] [height=1920] [fps=30] [seconds=5]
//   .mov -> ProRes 4444 with alpha (transparent page background = transparent video, for overlays)
//   .mp4 -> H.264 (opaque)
// How it works: every CSS animation/transition and Web Animation is paused and seeked to each
// frame's time, so the output is exact regardless of render speed. Pages can also define
// window.renderFrame(t) (t in seconds) for JS-driven animation (counters, charts).
import { createRequire } from "module";
import path from "path"; import fs from "fs"; import os from "os"; import { spawnSync } from "child_process";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const [, , html, out, W = "1080", H = "1920", FPS = "30", SECS = "5"] = process.argv;
if (!html || !out) { console.error("usage: node render_html_video.mjs <page.html> <out.mov|mp4> [w] [h] [fps] [seconds]"); process.exit(1); }
const w = +W, h = +H, fps = +FPS, n = Math.round(+SECS * fps);
const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "hrv-"));
const alpha = out.endsWith(".mov");

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
await page.goto("file://" + path.resolve(html));
await page.evaluate(() => document.fonts.ready);
await page.evaluate(() => document.getAnimations().forEach(a => a.pause()));
for (let i = 0; i < n; i++) {
  const t = i / fps;
  await page.evaluate((t) => {
    document.getAnimations().forEach(a => { a.pause(); a.currentTime = t * 1000; });
    if (window.renderFrame) window.renderFrame(t);
  }, t);
  await page.screenshot({ path: path.join(tmp, `f${String(i).padStart(5, "0")}.png`), omitBackground: alpha });
}
await browser.close();
const enc = alpha
  ? ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le"]
  : ["-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p"];
const r = spawnSync("ffmpeg", ["-y", "-loglevel", "error", "-framerate", String(fps), "-i", path.join(tmp, "f%05d.png"), ...enc, out], { stdio: "inherit" });
fs.rmSync(tmp, { recursive: true, force: true });
if (r.status !== 0) process.exit(r.status);
console.log(`rendered ${n} frames -> ${out}`);
