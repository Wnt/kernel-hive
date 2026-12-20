// hpm477-keys-probe.mjs — the HP M477 page in the REAL SPA (signed in on the
// public origin): the three panel keys drawn on the front view's panel are
// visible, a tap on Copy on the drawn screen opens Copy (stream pointer), and a
// tap on the drawn Home key brings the home screen back (hardware plane
// POST /mfp/hpm477/api/key), and a SWIPE across the home screen pages it. Once
// per viewport: a 1930x1930 desktop at DPR 2 (mouse), a phone (390x844, DPR 3)
// and a tablet (820x1180, DPR 2), both touch through CDP Input.dispatchTouchEvent.
// Screenshots per step, and the panel's own /api/screen.png (through the gated
// /mfp/hpm477/ route) saved beside them; pass/fail is the panel picture itself,
// sampled from the page's own <video>.
//
// Usage (CT950, playwright resolved from ~/e2e/node_modules; the invite code on stdin):
//   ssh lab 'cat /data/vms/streamhost/serve/pki/sim-invite.code' |
//     GALLERY_URL=https://kernelhive.madekivi.fi node hpm477-keys-probe.mjs <out-prefix>
import { chromium } from 'playwright';
import fs from 'node:fs';
import { createHash } from 'node:crypto';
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
  { name: 'tablet', viewport: { width: 820, height: 1180 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true },
];
const only = process.env.VIEWPORTS?.split(',');
let failed = 0;
for (const vp of VIEWPORTS) {
  const { name, ...opts } = vp;
  if (only && !only.includes(name)) continue;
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
  const touch = await page.locator('[data-testid=dev-screen-px]').boundingBox();
  log({ viewport: name, video: !!s0, touch, keys, glyphs });
  // the screen and its keys, cropped from a fresh screenshot, for an eye to judge
  const all = [touch, ...keys.map((k) => k.box && { x: k.box[0], y: k.box[1], width: k.box[2], height: k.box[3] })]
    .filter(Boolean);
  const x0 = Math.max(0, Math.min(...all.map((b) => b.x)) - 20);
  const y0 = Math.max(0, Math.min(...all.map((b) => b.y)) - 20);
  const x1 = Math.max(...all.map((b) => b.x + b.width)) + 20;
  const y1 = Math.max(...all.map((b) => b.y + b.height)) + 20;
  await page.screenshot({ path: `${out}-${name}-panel.png`, clip: { x: x0, y: y0, width: x1 - x0, height: y1 - y0 } });
  // A finger is down for a while (a zero-length synthetic tap is not what a
  // phone sends): touchStart, 150 ms, touchEnd through CDP.
  const cdp = opts.hasTouch ? await ctx.newCDPSession(page) : null;
  const press = async (x, y) => {
    if (!cdp) return page.mouse.click(x, y);
    const pt = [{ x, y, id: 1, radiusX: 4, radiusY: 4, force: 1 }];
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: pt });
    await page.waitForTimeout(150);
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  };
  // A finger swipe (a mouse drag on the desktop): 12 steps over ~240 ms.
  const swipe = async (x0, y0, x1, y1) => {
    const at = (k) => ({ x: x0 + ((x1 - x0) * k) / 12, y: y0 + ((y1 - y0) * k) / 12 });
    if (!cdp) {
      await page.mouse.move(x0, y0); await page.mouse.down();
      for (let k = 1; k <= 12; k++) { await page.mouse.move(at(k).x, at(k).y); await page.waitForTimeout(20); }
      return page.mouse.up();
    }
    const pt = (p) => [{ ...p, id: 1, radiusX: 4, radiusY: 4, force: 1 }];
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: pt(at(0)) });
    for (let k = 1; k <= 12; k++) {
      await page.waitForTimeout(20);
      await cdp.send('Input.dispatchTouchEvent', { type: 'touchMove', touchPoints: pt(at(k)) });
    }
    await page.waitForTimeout(60);
    await cdp.send('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] });
  };
  // The panel's own framebuffer from the front end, saved per step.
  const panelPng = async (step) => {
    const r = await page.request.get(`${base}/mfp/hpm477/api/screen.png`);
    const b = await r.body();
    fs.writeFileSync(`${out}-${name}-${step}.screen.png`, b);
    return createHash('sha256').update(b).digest('hex').slice(0, 12);
  };
  const waitChange = async (ref) => {
    const t0 = Date.now();
    for (let i = 0; i < 400; i++) {
      const s = await sample();
      if (s && differs(s, ref) > 200) return Date.now() - t0;
      await page.waitForTimeout(30);
    }
    return null;
  };
  // The panel may be asleep ("Sleep mode is on."): a first tap only wakes it.
  // So the Home key first, and the home screen held still is the reference.
  const hk = keys.find((k) => k.key === 'home').box;
  await press(hk[0] + hk[2] / 2, hk[1] + hk[3] / 2);
  const wokeMs = await waitChange(await sample());
  await page.waitForTimeout(2500);
  const home = await sample();
  const pngHome = await panelPng('home0');
  // Copy on the drawn screen (panel pixel ~95,125): through the stream's pointer
  await press(touch.x + (95 / 480) * touch.width, touch.y + (125 / 272) * touch.height);
  const copyMs = await waitChange(home);
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `${out}-${name}-copy.png` });
  const copyScreen = await sample();
  const pngCopy = await panelPng('copy');
  // Home: the drawn key on the front view's panel (hardware plane)
  const n0 = mfp.length;
  await press(hk[0] + hk[2] / 2, hk[1] + hk[3] / 2);
  const homeMs = await waitChange(copyScreen);
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `${out}-${name}-home.png` });
  const back = await sample();
  const pngBack = await panelPng('home1');
  // A swipe right-to-left across the home screen's middle pages it.
  await swipe(touch.x + touch.width * 0.85, touch.y + touch.height * 0.5,
    touch.x + touch.width * 0.15, touch.y + touch.height * 0.5);
  const swipeMs = await waitChange(back);
  await page.waitForTimeout(1500);
  await page.screenshot({ path: `${out}-${name}-swiped.png` });
  const pngSwiped = await panelPng('swiped');
  // ...and Home brings the first page back, for the next run.
  await press(hk[0] + hk[2] / 2, hk[1] + hk[3] / 2);
  await page.waitForTimeout(1500);
  const res = {
    viewport: name, wokeAfterMs: wokeMs, copyChangedAfterMs: copyMs, homeChangedAfterMs: homeMs,
    homeAgainDiff: back && home ? differs(back, home) : null, keyPosts: mfp.slice(n0),
    swipeChangedAfterMs: swipeMs, screenPng: { home: pngHome, copy: pngCopy, homeAgain: pngBack, swiped: pngSwiped },
  };
  const ok = keys.every((k) => k.present && k.box[2] > 4 && k.box[3] > 4) && glyphs && copyMs !== null &&
    homeMs !== null && res.homeAgainDiff !== null && res.homeAgainDiff < 200 &&
    res.keyPosts.some((p) => p.includes('/api/key') && p.includes('home')) &&
    swipeMs !== null && pngCopy !== pngHome && pngSwiped !== pngBack;
  if (!ok) failed++;
  log({ ...res, ok });
  await ctx.close();
}
fs.rmSync(state, { force: true });
await browser.close();
process.exit(failed ? 1 : 0);
