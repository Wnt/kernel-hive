// hpm477-keys-probe.mjs — the HP M477 page in the REAL SPA (signed in on the
// public origin): the three panel keys drawn on the front view's panel are
// visible, a tap on Copy on the drawn screen opens Copy (stream pointer), and a
// tap on the drawn Home key brings the home screen back (hardware plane
// POST /mfp/hpm477/api/key). Once per viewport: a 1930x1930 desktop at DPR 2
// and a phone (390x844, DPR 3, touch). Screenshots per step; pass/fail is the
// panel picture itself, sampled from the page's own <video>.
//
// Usage (CT950, playwright resolved from ~/e2e/node_modules; the invite code on stdin):
//   ssh lab 'cat /data/vms/streamhost/serve/pki/sim-invite.code' |
//     GALLERY_URL=https://kernelhive.madekivi.fi node hpm477-keys-probe.mjs <out-prefix>
import { chromium } from 'playwright';
import fs from 'node:fs';
import { signIn } from './station-open.mjs';

const [out] = process.argv.slice(2);
if (!out) {
  console.error('usage: hpm477-keys-probe.mjs <out-prefix>   (invite code on stdin, GALLERY_URL set)');
  process.exit(2);
}
const code = fs.readFileSync(0, 'utf8').trim();
const base = process.env.GALLERY_URL;
const log = (o) => console.log(JSON.stringify(o));
const browser = await chromium.launch({
  headless: true, channel: 'chrome', args: ['--no-sandbox', '--ignore-certificate-errors'],
});
const state = `${process.env.HOME}/e2e/.hpm477-keys-state.json`;
await signIn(browser, code, state);
const VIEWPORTS = [
  { name: 'desktop1930', viewport: { width: 1930, height: 1930 }, deviceScaleFactor: 2 },
  { name: 'phone', viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true },
];
let failed = 0;
for (const vp of VIEWPORTS) {
  const { name, ...opts } = vp;
  const ctx = await browser.newContext({ ignoreHTTPSErrors: true, storageState: state, ...opts });
  const page = await ctx.newPage();
  const mfp = [];
  page.on('response', (r) => {
    if (r.url().includes('/mfp/') && r.request().method() === 'POST') {
      mfp.push(`${new URL(r.url()).pathname} ${r.status()} ${r.request().postData() || ''}`);
    }
  });
  await page.goto(`${base}/os/hpm477`, { waitUntil: 'domcontentloaded', timeout: 30000 });
  const sample = () => page.evaluate(() => {
    const v = [...document.querySelectorAll('.dev-screen video')].find((e) => e.videoWidth > 0 && e.readyState >= 2);
    if (!v) return null;
    const c = document.createElement('canvas'); c.width = 240; c.height = 136;
    const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(v, 0, 0, 240, 136);
    const d = g.getImageData(0, 0, 240, 136).data; const s = [];
    for (let i = 0; i < d.length; i += 16) s.push((d[i] + d[i + 1] + d[i + 2]) / 3);
    return s;
  });
  const differs = (a, b) => a.reduce((n, x, k) => n + (Math.abs(x - b[k]) > 15 ? 1 : 0), 0);
  let s0 = null;
  for (let i = 0; i < 240 && !s0; i++) { s0 = await sample(); if (!s0) await page.waitForTimeout(250); }
  for (let i = 0; i < 240; i++) {
    if (!(await page.locator('[data-testid=dev-screen-wait]').count())) break;
    await page.waitForTimeout(500);
  }
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `${out}-${name}-open.png` });
  const keys = await page.evaluate(() => ['back', 'home', 'help'].map((k) => {
    const g = document.querySelector(`[data-part="mini-key-${k}"]`);
    const r = g?.getBoundingClientRect();
    return { key: k, present: !!g, box: r && [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)] };
  }));
  const glyphs = await page.evaluate(() => {
    const u = document.querySelector('[data-testid=m477-front-keys]');
    const r = u?.getBoundingClientRect();
    return r ? [Math.round(r.x), Math.round(r.y), Math.round(r.width), Math.round(r.height)] : null;
  });
  const touch = await page.locator('[data-testid=dev-touch]').boundingBox();
  log({ viewport: name, video: !!s0, touch, keys, glyphs });
  // the screen and its keys, cropped from a fresh screenshot, for an eye to judge
  const all = [touch, ...keys.map((k) => k.box && { x: k.box[0], y: k.box[1], width: k.box[2], height: k.box[3] })]
    .filter(Boolean);
  const x0 = Math.max(0, Math.min(...all.map((b) => b.x)) - 20);
  const y0 = Math.max(0, Math.min(...all.map((b) => b.y)) - 20);
  const x1 = Math.max(...all.map((b) => b.x + b.width)) + 20;
  const y1 = Math.max(...all.map((b) => b.y + b.height)) + 20;
  await page.screenshot({ path: `${out}-${name}-panel.png`, clip: { x: x0, y: y0, width: x1 - x0, height: y1 - y0 } });
  const press = async (x, y) => (opts.hasTouch ? page.touchscreen.tap(x, y) : page.mouse.click(x, y));
  const waitChange = async (ref) => {
    const t0 = Date.now();
    for (let i = 0; i < 400; i++) {
      const s = await sample();
      if (s && differs(s, ref) > 200) return Date.now() - t0;
      await page.waitForTimeout(30);
    }
    return null;
  };
  const home = await sample();
  // Copy on the drawn screen (panel pixel ~95,125): through the stream's pointer
  await press(touch.x + (95 / 480) * touch.width, touch.y + (125 / 272) * touch.height);
  const copyMs = await waitChange(home);
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `${out}-${name}-copy.png` });
  const copyScreen = await sample();
  // Home: the drawn key on the front view's panel (hardware plane)
  const hk = keys.find((k) => k.key === 'home').box;
  const n0 = mfp.length;
  await press(hk[0] + hk[2] / 2, hk[1] + hk[3] / 2);
  const homeMs = await waitChange(copyScreen);
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `${out}-${name}-home.png` });
  const back = await sample();
  const res = {
    viewport: name, copyChangedAfterMs: copyMs, homeChangedAfterMs: homeMs,
    homeAgainDiff: back && home ? differs(back, home) : null, keyPosts: mfp.slice(n0),
  };
  const ok = keys.every((k) => k.present && k.box[2] > 4 && k.box[3] > 4) && glyphs && copyMs !== null &&
    homeMs !== null && res.homeAgainDiff !== null && res.homeAgainDiff < 200 &&
    res.keyPosts.some((p) => p.includes('/api/key') && p.includes('home'));
  if (!ok) failed++;
  log({ ...res, ok });
  await ctx.close();
}
fs.rmSync(state, { force: true });
await browser.close();
process.exit(failed ? 1 : 0);
