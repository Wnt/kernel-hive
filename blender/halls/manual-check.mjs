// Picks up the paper guides of the hall in a real browser:
//     node manual-check.mjs <url of the museum> <out-prefix> [station ...]
// Without stations every guide's desk is photographed, and the first is read too. Needs playwright in
// NODE_PATH or the current directory. SIZE=390x844 TOUCH=1 is a phone. What went wrong is said with FAIL.
import { createRequire } from 'node:module';

const { chromium } = createRequire(`${process.env.NODE_PATH ?? process.cwd()}/`)('playwright');
const [,, url, out, ...chosen] = process.argv;
const [width, height] = (process.env.SIZE ?? '1440x900').split('x').map(Number);
const touch = Boolean(process.env.TOUCH);
const browser = await chromium.launch({ channel: 'chrome', headless: !process.env.HEADED });
const context = await browser.newContext({ viewport: { width, height }, hasTouch: touch, isMobile: touch, ignoreHTTPSErrors: true, serviceWorkers: 'block' });
const page = await context.newPage();
page.on('pageerror', (error) => console.log('FAIL', error.message));
page.on('console', (message) => { if (['error', 'warning'].includes(message.type())) console.log(message.type(), message.text().slice(0, 300)); });
await page.goto(url);
await page.waitForFunction(() => window.__museumHall?.places[0], null, { timeout: 120000 });

const shoot = async (name) => { await page.waitForTimeout(700); await page.screenshot({ path: `${out}-${name}.png` }); };
const check = (ok, words) => console.log(ok ? 'ok  ' : 'FAIL', words);
const open = () => page.evaluate(() => window.__museumHall.manuals.open);
const leaf = () => page.evaluate(() => window.__museumHall.manuals.held.at);
/** Where on the page a guide lies. */
const guideAt = (station) => page.evaluate((id) => {
  const hall = window.__museumHall;
  const guide = hall.places.flatMap((place) => place?.machines ?? []).filter((one) => one.id === id).map((one) => one.guide)
    .sort((a, b) => hall.camera.position.distanceTo(a.root.getWorldPosition(a.root.position.clone()))
      - hall.camera.position.distanceTo(b.root.getWorldPosition(b.root.position.clone())))[0];
  if (!guide) return null;
  const at = guide.root.getWorldPosition(guide.root.position.clone()).project(hall.camera);
  return [((at.x + 1) / 2) * hall.canvas.clientWidth, ((1 - at.y) / 2) * hall.canvas.clientHeight];
}, station);
const press = ([x, y]) => (touch ? page.touchscreen.tap(x, y) : page.mouse.click(x, y));

const all = await page.evaluate(() => window.__museumHall.tour.stops.filter(({ station, part }) => station && part).map(({ station }) => station));
const guides = await page.evaluate(async (ids) => {
  const found = await Promise.all(ids.map(async (id) => ((await fetch(`/manuals/${id}.json`)).headers.get('content-type')?.includes('json') ? id : null)));
  return found.filter(Boolean);
}, all);
check(guides.length > 0, `${guides.length} guides`);
for (const [i, station] of (chosen.length ? chosen : guides).entries()) {
  await page.evaluate((id) => {
    const hall = window.__museumHall;
    hall.go(hall.tour.stops.find((one) => one.station === id && one.part));
  }, station);
  await page.waitForFunction(() => !window.__museumHall.visitor.moving, null, { timeout: 120000 });
  // Its cover has been printed, and the near model has come.
  await page.waitForTimeout(2500);
  const at = await guideAt(station);
  check(at && at[0] > 0 && at[0] < width && at[1] > 0 && at[1] < height, `${station}: the guide is in view at ${at?.map(Math.round)}`);
  await shoot(`${station}-desk`);
  if (!at || (!chosen.length && i)) continue;
  await press(at);
  await page.waitForFunction(() => window.__museumHall.manuals.open, null, { timeout: 8000 }).catch(() => {});
  check(await open(), `${station}: a press takes it in hand`);
  if (!await open()) continue;
  await page.waitForTimeout(900);
  await shoot(`${station}-page1`);
  await press([width / 2, height / 2]);
  check(await leaf() === 1, `${station}: a press leafs on`);
  await shoot(`${station}-page2`);
  if (!touch) {
    await page.mouse.move(width / 2, height / 2);
    await page.mouse.down();
    await page.mouse.move(width / 2 + 60, height / 2, { steps: 6 });
    await page.mouse.move(width / 2 + 200, height / 2, { steps: 12 });
    await page.mouse.up();
    check(await leaf() === 0, `${station}: the sheet put aside is drawn back`);
  }
  await press([width - 6, height / 2]);
  await page.waitForTimeout(250);
  await shoot(`${station}-falls`);
  check(!await open(), `${station}: a press beside puts it down`);
  await page.waitForTimeout(3000);
  await shoot(`${station}-back`);
}
await browser.close();
