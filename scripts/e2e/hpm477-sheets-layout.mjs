// hpm477-sheets-layout.mjs — the HP M477 page's "Printed pages" dialog in the
// REAL SPA: at every window size, no row lies over the next one, Download and
// Newer/Older are inside the window (in a very low one: after scrolling the
// dialog to its end), the strip of sheets keeps its height, and the button that
// opens it stands still at the page's first press. It only looks:
// nothing is printed and no key of the printer is pressed, but it opens the
// station as a visitor does, so look first: ssh lab "kh-viewers hpm477".
//
// Run it on a machine with a browser, never on labhost:
//   node hpm477-sheets-layout.mjs <out-prefix> [deviceStage.css]
// With the second argument that stylesheet is laid over the live page's, so an
// edit can be tried before it is published. GALLERY_URL names another site.
import { chromium } from 'playwright';
import fs from 'node:fs';

const [out, css] = process.argv.slice(2);
if (!out) { console.error('usage: hpm477-sheets-layout.mjs <out-prefix> [deviceStage.css]'); process.exit(2); }
const base = process.env.GALLERY_URL || 'https://kernelhive.fi';
// name, width, height, touch, whether everything must fit without scrolling
const SIZES = [
  ['desktop', 1440, 900, false, true], ['found', 980, 820, false, true], ['low', 1280, 600, false, true],
  ['very-low', 1280, 420, false, false], ['phone', 390, 844, true, true], ['small-phone', 375, 667, true, true],
  ['phone-lying', 844, 390, true, false],
];
const browser = await chromium.launch({ headless: true, channel: 'chrome' });
let failed = 0;
for (const [name, width, height, touch, fits] of SIZES) {
  const ctx = await browser.newContext({ viewport: { width, height }, hasTouch: touch, isMobile: touch, ignoreHTTPSErrors: true });
  const page = await ctx.newPage();
  await page.goto(`${base}/os/hpm477`, { waitUntil: 'domcontentloaded', timeout: 60000 });
  const button = page.locator('[data-testid=m477-printed-pages]:not([disabled])');
  await button.waitFor({ timeout: 90000 });
  // The page's first press starts the printer's sound; the button must not move
  // under it, or the press opens nothing.
  const before = await button.boundingBox();
  await page.locator('[data-testid=dev-view-bar]').dispatchEvent('pointerdown', { bubbles: true });
  await page.waitForTimeout(500);
  const after = await button.boundingBox();
  const moved = Math.max(Math.abs(after.x - before.x), Math.abs(after.y - before.y));
  await button.click();
  if (css) await page.addStyleTag({ content: fs.readFileSync(css, 'utf8') });
  await page.locator('[data-testid=m477-sheet-image]').first().evaluate((i) => i.decode());
  await page.waitForTimeout(500);
  const look = () => page.evaluate(() => {
    const d = document.querySelector('[data-testid=m477-sheet-viewer]');
    const box = (e) => { const r = e.getBoundingClientRect(); return { top: r.top, bottom: r.bottom, height: r.height }; };
    const rows = [...d.children].map((e) => ({ row: e.className, ...box(e) }));
    const overlaps = rows.slice(1).filter((r, i) => r.top < rows[i].bottom - 0.5).map((r) => r.row);
    // what a row paints beyond its own box lies over the next one
    const spills = [...d.children].filter((e) => e.scrollHeight > e.clientHeight + 1).map((e) => e.className);
    const last = [...d.querySelectorAll('figcaption a, .sheet-nav button')].map((e) => box(e).bottom);
    return { overlaps, spills, strip: d.querySelector('.sheet-strip')?.clientHeight ?? null,
      picture: box(d.querySelector('[data-testid=m477-sheet-image]')).height,
      scrolls: d.scrollHeight - d.clientHeight, lastRow: Math.max(...last), window: innerHeight, dialog: box(d) };
  });
  const seen = await look();
  await page.screenshot({ path: `${out}-${name}.png` });
  await page.locator('[data-testid=m477-sheet-viewer]').evaluate((d) => { d.scrollTop = d.scrollHeight; });
  const end = await look();
  if (!fits) await page.screenshot({ path: `${out}-${name}-end.png` });
  const ok = moved < 1 && !seen.overlaps.length && !seen.spills.length && (seen.strip === null || seen.strip > 70)
    && end.lastRow <= Math.min(end.window, end.dialog.bottom) && (!fits || seen.scrolls <= 1);
  if (!ok) failed++;
  console.log(JSON.stringify({ name, ok, moved, ...seen, lastRowAtEnd: end.lastRow }));
  await ctx.close();
}
await browser.close();
process.exit(failed ? 1 : 0);
