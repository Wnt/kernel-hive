// Presses keys on a model in the museum hall in a real browser and photographs them.
//   node hall-keys-probe.mjs <origin/base/> <out-dir> [station]
// The page has to be built with VITE_HALL_BASE=/hall/, which gives the window its
// __museumHall handle, and staged or run by vite, where ?role= is allowed.
// MODEL=<file.near.glb> tries a model that has not been published yet.
// Needs playwright in NODE_PATH or the current directory, and Chrome.
import { mkdirSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { gzipSync } from 'node:zlib';

const { chromium } = createRequire(`${process.env.NODE_PATH ?? process.cwd()}/`)('playwright');
const [,, base, out, station = 'nokia9300'] = process.argv;
mkdirSync(out, { recursive: true });
const packed = process.env.MODEL && gzipSync(readFileSync(process.env.MODEL));
const browser = await chromium.launch({ channel: 'chrome', headless: !process.env.HEADED });
const faults = [];

/** Where a key is on the page, or the machine itself. */
const spotOf = (page, id) => page.evaluate(([key, machine]) => {
  const hall = window.__museumHall;
  let point;
  if (key) {
    const [name, way] = key.startsWith('joy.') ? ['joy', key.slice(4)] : [key, 'c'];
    const cap = hall.keys.bed?.caps.find((one) => one.id === name);
    if (!cap) return null;
    point = cap.middle.clone();
    point.x += { l: -3.5, r: 3.5 }[way] ?? 0;
    point.z += { u: -3.5, d: 3.5 }[way] ?? 0;
    point.applyMatrix4(hall.keys.bed.home.matrixWorld);
  } else point = hall.exact.all.find((one) => one.machine.id === machine).at.clone().setY(0.75);
  point.project(hall.camera);
  const box = document.querySelector('.museum canvas').getBoundingClientRect();
  return [box.left + ((point.x + 1) / 2) * box.width, box.top + ((1 - point.y) / 2) * box.height];
}, [id, station]);

async function visit(name, options, keys) {
  const context = await browser.newContext({ ignoreHTTPSErrors: true, ...options });
  const page = await context.newPage();
  const shot = async (what) => { await page.screenshot({ path: `${out}/${name}-${what}.png` }); };
  page.on('pageerror', (error) => faults.push(`${name}: ${error.message}`));
  page.on('console', (said) => { if (said.type() === 'error') console.log(name, said.text().slice(0, 200)); });
  if (packed) await page.route(`**/hq/${station}.near.glb.gz`, (route) => route.fulfill({ body: packed, contentType: 'application/gzip' }));
  await page.goto(`${base}museum?at=${station}&role=viewer`);
  await page.waitForFunction((id) => {
    const near = window.__museumHall?.exact.all.find((one) => one.machine.id === id)?.near;
    return near !== null && typeof near === 'object';
  }, station, { timeout: 90000 });
  await page.waitForTimeout(1500);
  await shot('0-standing');
  const press = async (at) => (options.hasTouch ? page.touchscreen.tap(...at) : page.mouse.click(...at));
  await press(await spotOf(page, null));
  await page.waitForFunction(() => window.__museumHall.seat.settled, null, { timeout: 15000 });
  const live = await page.waitForFunction(() => !document.querySelector('.museum-pill'), null, { timeout: 60000 }).then(() => true, () => false);
  await page.waitForTimeout(1500);
  await shot(`1-seated${live ? '' : '-NOT-LIVE'}`);
  let n = 2;
  for (const key of keys) {
    const at = await spotOf(page, key);
    if (!at) { faults.push(`${name}: no key ${key}`); continue; }
    if (options.hasTouch) await page.touchscreen.tap(...at);
    else {
      await page.mouse.move(...at);
      await page.mouse.down();
      await page.waitForTimeout(250);
      await shot(`${n}-${key}-down`);
      await page.mouse.up();
    }
    await page.waitForTimeout(1500);
    await shot(`${n}-${key}-after`);
    n += 1;
  }
  if (!options.hasTouch) {
    await page.keyboard.down('ArrowDown');
    await page.keyboard.down('q');
    await page.waitForTimeout(250);
    await shot(`${n}-typed-q-and-down`);
    await page.keyboard.up('q');
    await page.keyboard.up('ArrowDown');
    await page.waitForTimeout(400);
    const left = await page.evaluate(() => window.__museumHall.keys.bed.caps.filter(({ depth }) => depth).map(({ id }) => id));
    if (left.length) faults.push(`${name}: still down: ${left}`);
    await page.keyboard.down('Escape');
    await page.waitForTimeout(900);
    await page.keyboard.up('Escape');
    await page.waitForTimeout(1500);
    if (await page.evaluate(() => window.__museumHall.seat.active)) faults.push(`${name}: a long Escape did not step back`);
    await shot(`${n + 1}-left`);
  }
  await context.close();
}

const PHONE = { viewport: { width: 390, height: 844 }, deviceScaleFactor: 3, hasTouch: true, isMobile: true };
const tries = [
  ['wide', { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 }, ['app.tel', 'menu', 'esc', 'joy.r', 'shift.l', 'hash', 'cba4', 'app.desk']],
  ['tall', PHONE, ['app.tel', 'app.desk', 'joy.r', 'k7', 'bksp']],
  ['flat', { ...PHONE, viewport: { width: 844, height: 390 } }, ['menu', 'esc']],
];
for (const [name, options, keys] of tries) {
  await visit(name, options, keys).catch((error) => faults.push(`${name}: ${error.message.slice(0, 300)}`));
}
await browser.close();
console.log(faults.length ? `FAULTS\n${faults.join('\n')}` : 'OK');
process.exit(faults.length ? 1 : 0);
