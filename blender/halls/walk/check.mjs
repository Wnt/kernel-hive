// Takes the tour in a real browser: node check.mjs <url> <out-prefix> [stop ...]
// Needs playwright in NODE_PATH or the current directory. HEADED=1 shows the window.
// Every stop is walked to (part:key, as in window.museum.stops), timed and photographed.
import { createRequire } from 'node:module';

const { chromium } = createRequire(`${process.env.NODE_PATH ?? process.cwd()}/`)('playwright');
const [,, url, out, ...chosen] = process.argv;
const [width, height] = (process.env.SIZE ?? '1440x900').split('x').map(Number);
const browser = await chromium.launch({ channel: 'chrome', headless: !process.env.HEADED });
const page = await browser.newPage({ viewport: { width, height } });
page.on('pageerror', (error) => console.log('ERROR', error.message));
page.on('console', (message) => { if (['error', 'warning'].includes(message.type())) console.log(message.type(), message.text().slice(0, 300)); });
const started = Date.now();
await page.goto(url);
await page.waitForFunction(() => window.museum?.places[0]);
console.log('entrance hall open in', Date.now() - started, 'ms');
await page.waitForFunction(() => window.museum.places.every(Boolean), null, { timeout: 180000 });
console.log('all rooms in', Date.now() - started, 'ms');
const stops = chosen.length ? chosen : await page.evaluate(() => window.museum.stops);
for (const [i, stop] of stops.entries()) {
  const said = await page.evaluate(async (name) => {
    const { museum } = window;
    museum.go(museum.stops.indexOf(name));
    const frames = [];
    let before = performance.now();
    const start = before;
    do {
      await new Promise(requestAnimationFrame); // eslint-disable-line no-await-in-loop
      frames.push(performance.now() - before);
      before = performance.now();
    } while (museum.info().moving && before - start < 30000);
    frames.sort((a, b) => a - b);
    return { seconds: ((before - start) / 1000).toFixed(1), typical: frames[frames.length >> 1].toFixed(1),
      slow: frames[Math.floor(frames.length * 0.98)].toFixed(1), ...museum.info() };
  }, stop);
  await page.waitForTimeout(1200);
  await page.screenshot({ path: `${out}-${String(i).padStart(3, '0')}.png` });
  console.log(stop, JSON.stringify(said));
}
await browser.close();
