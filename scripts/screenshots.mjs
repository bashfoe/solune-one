// Run `npm run build` first. Serves dist/ and writes to docs/screenshots/:
//   <view>-NN-<name>.png   desktop (1440) and phone (390): every chapter and every transition
//   <view>-reduced-motion.png
// With --video it also records a slow scroll through the page: docs/preview-scroll.mp4 (needs ffmpeg).
import { execFileSync } from 'node:child_process';
import { mkdirSync, readdirSync, rmSync } from 'node:fs';
import puppeteer from 'puppeteer-core';
import { preview } from 'vite';

const CHROME = process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const OUT = 'docs/screenshots';
// [name, chapter of the pinned journey, progress within that chapter]  or  [name, selector, progress]
const SHOTS = [
  ['hero', 'hero', 0],
  ['hero-to-solo-a', 'hero', 0.85],
  ['hero-to-solo-b', 'solo', 0.04],
  ['solo', 'solo', 0.5],
  ['solo-to-turn-a', 'solo', 0.97],
  ['solo-to-turn-b', 'turn', 0.04],
  ['turn-turn', 'turn', 0.2],
  ['turn-fold', 'turn', 0.5],
  ['turn-set-down', 'turn', 0.9],
  ['turn-ring-pulse', 'turn', 0.944],
  ['turn-to-room-a', 'turn', 0.98],
  ['turn-to-room-b', 'room', 0.04],
  ['room', 'room', 0.75],
  ['joint', '#joint', 0],
  ['room-to-inside-cut', '#inside', -0.12],
  ['inside-start', '#inside', 0.08],
  ['inside-opening', '#inside', 0.45],
  ['inside-apart', '#inside', 0.9],
  ['colours', '.colours', 0.5],
  ['specs-bento', '#specs', 0.75],
  ['sheet', '.sheet', 0.6],
  ['specs', '#specs', 0.35],
  ['footer', 'footer', 1],
];
const VIEWS = [
  ['desktop', { width: 1440, height: 900, deviceScaleFactor: 1 }],
  ['phone', { width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true }],
];
const wait = (ms) => new Promise((r) => setTimeout(r, ms));

// Runs in the page: scroll position for a chapter of the journey or for a plain section.
const goTo = (target, progress) => {
  const chapter = document.querySelector(`.chapter[data-ch="${target}"]`);
  if (chapter) {
    const journey = chapter.closest('.scene');
    const all = [...journey.querySelectorAll('.chapter')];
    const w = all.map((c) => Number(c.dataset.scroll));
    const before = w.slice(0, all.indexOf(chapter)).reduce((a, b) => a + b, 0);
    const share = (before + progress * w[all.indexOf(chapter)]) / w.reduce((a, b) => a + b, 0);
    scrollTo(0, journey.getBoundingClientRect().top + scrollY + share * (journey.offsetHeight - innerHeight));
  } else {
    const el = document.querySelector(target);
    scrollTo(0, el.getBoundingClientRect().top + scrollY + progress * Math.max(innerHeight, el.offsetHeight - innerHeight));
  }
};

mkdirSync(OUT, { recursive: true });
// only this script's own shots: the folder also holds the render test images (final_*.png)
for (const f of readdirSync(OUT)) if (/^(desktop|phone)-/.test(f)) rmSync(`${OUT}/${f}`);
const server = await preview({ preview: { port: 4179, strictPort: true } });
const url = server.resolvedUrls.local[0];
const browser = await puppeteer.launch({ executablePath: CHROME });
const problems = [];
try {
  for (const [view, viewport] of VIEWS) {
    const page = await browser.newPage();
    page.on('console', (m) => m.type() === 'error' && problems.push(`${view}: ${m.text()}`));
    page.on('pageerror', (e) => problems.push(`${view}: ${e.message}`));
    await page.setViewport(viewport);
    await page.goto(url, { waitUntil: 'networkidle0' });
    let n = 0;
    for (const [name, target, progress] of SHOTS) {
      await page.evaluate(goTo, target, progress);
      await wait(1800); // damped scroll settles, frames load
      await page.screenshot({ path: `${OUT}/${view}-${String(++n).padStart(2, '0')}-${name}.png` });
    }

    if (view === 'desktop' && process.argv.includes('--video')) {
      const dir = '.render/scroll';
      rmSync(dir, { recursive: true, force: true });
      mkdirSync(dir, { recursive: true });
      await page.setViewport({ width: 1280, height: 720, deviceScaleFactor: 1 });
      await page.evaluate(() => scrollTo(0, 0));
      await wait(1500);
      const end = await page.evaluate(() => document.querySelector('#specs').getBoundingClientRect().top + scrollY);
      const frames = 30 * 24; // 30 s at 24 fps, constant scroll speed
      for (let i = 0; i < frames; i++) {
        await page.evaluate((y) => scrollTo(0, y), (end * i) / (frames - 1));
        await wait(60);
        await page.screenshot({ path: `${dir}/${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 90 });
      }
      execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '24', '-i', `${dir}/%04d.jpg`,
        '-c:v', 'libx264', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', 'docs/preview-scroll.mp4']);
      await page.setViewport(viewport);
    }

    await page.emulateMediaFeatures([{ name: 'prefers-reduced-motion', value: 'reduce' }]);
    await page.reload({ waitUntil: 'networkidle0' });
    await page.evaluate(async () => {
      for (let y = 0; y < document.body.scrollHeight; y += innerHeight) {
        scrollTo(0, y); // trigger lazy images
        await new Promise((r) => setTimeout(r, 120));
      }
      scrollTo(0, 0);
    });
    await wait(500);
    await page.screenshot({ path: `${OUT}/${view}-reduced-motion.png`, fullPage: true });
    await page.close();
  }
} finally {
  await browser.close();
  await server.close();
}
console.log(problems.length ? `Console problems:\n${problems.join('\n')}` : 'No console errors.');
