// Render an HTML file to a PNG (thumbnails, still graphics) with headless Chromium.
// Usage: node scripts/render_html.mjs <page.html> <out.png> [width=1280] [height=720]
// Needs: npm i -g playwright && npx playwright install chromium
import { createRequire } from "module";
import path from "path";
const require = createRequire(import.meta.url);
const { chromium } = require("playwright");

const [, , html, out, w = "1280", h = "720"] = process.argv;
if (!html || !out) { console.error("usage: node render_html.mjs <page.html> <out.png> [w] [h]"); process.exit(1); }
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
await page.goto("file://" + path.resolve(html));
await page.evaluate(() => document.fonts.ready);
await page.waitForTimeout(300);
await page.screenshot({ path: out, clip: { x: 0, y: 0, width: +w, height: +h } });
await browser.close();
console.log(`rendered -> ${out}`);
