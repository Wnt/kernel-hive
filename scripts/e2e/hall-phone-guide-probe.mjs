// On a phone: opens the guide of a machine in use over it, leafs through it and puts it away again,
// with the page's keyboard up (spa/src/museum/guideAside.ts, ManualReader.tsx).
//   node hall-phone-guide-probe.mjs <origin/base/> <out-dir> [station ...]
// Needs what hall-board-probe.mjs needs; BROWSER=webkit tries Safari's engine. Sends the machines nothing.
import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';

const playwright = createRequire(`${process.env.NODE_PATH ?? process.cwd()}/`)('playwright');
const [,, base, out, ...chosen] = process.argv;
const engine = process.env.BROWSER ?? 'chromium';
const stations = chosen.length ? chosen : ['c64', 'star', 'win311', 'pdp1', 'crayconsole'];
mkdirSync(out, { recursive: true });
const browser = await playwright[engine].launch(engine === 'chromium' ? { channel: 'chrome', headless: !process.env.HEADED } : {});
const faults = [];
const SHAPES = { phone: [390, 844], side: [844, 390] };

async function visit(station, shape) {
  const name = `${station}-${shape}`;
  const fault = (what) => faults.push(`${name}: ${what}`);
  const [width, height] = SHAPES[shape];
  const context = await browser.newContext({ ignoreHTTPSErrors: true, viewport: { width, height }, deviceScaleFactor: 2, hasTouch: true, isMobile: true });
  const page = await context.newPage();
  const shot = (what) => page.screenshot({ path: `${out}/${name}-${what}.png` });
  page.on('pageerror', (error) => fault(error.message));
  await page.goto(`${base}museum?at=${station}&role=viewer`);
  await page.waitForFunction((id) => {
    const hall = window.__museumHall;
    if (!hall) return false;
    const away = ({ at }) => at.distanceTo(hall.camera.position);
    const [nearest] = hall.exact.all.filter(({ machine }) => machine.id === id).sort((a, b) => away(a) - away(b));
    window.__probed = nearest;
    return nearest?.near !== null && typeof nearest?.near === 'object';
  }, station, { timeout: 90000 });
  await page.waitForTimeout(1500);
  const place = await page.evaluate((id) => {
    const hall = window.__museumHall;
    for (let y = window.innerHeight / 2; y > 0; y -= 15) {
      for (let x = 0; x < window.innerWidth; x += 15) {
        const thing = hall.thingAt([x, y]);
        if (thing?.kind === 'machine' && thing.station === id) return [x, y];
      }
    }
    return null;
  }, station);
  if (!place) { fault('no way to sit down'); await context.close(); return; }
  await page.touchscreen.tap(...place);
  await page.waitForFunction(() => window.__museumHall.seat.settled, null, { timeout: 15000 });
  await page.waitForFunction(() => !document.querySelector('.museum-pill'), null, { timeout: 60000 }).catch(() => fault('the machine did not come up'));
  await page.waitForTimeout(1000);
  const keys = await page.evaluate(() => {
    const hall = window.__museumHall;
    if (!hall.seat.keys.length || document.querySelector('[aria-label="Turn the machine on its side"]')) return null;
    const point = window.__probed.at.clone().set(0, 0, 0);
    for (const key of hall.seat.keys) point.add(key);
    point.divideScalar(hall.seat.keys.length).project(hall.camera);
    return [((point.x + 1) / 2) * window.innerWidth, ((1 - point.y) / 2) * window.innerHeight];
  });
  if (keys) { await page.touchscreen.tap(...keys); await page.waitForTimeout(1500); }
  const board = () => page.locator('.museum-seat-keys').isVisible();
  const had = await board();
  await shot('1-in-use');

  const state = () => page.evaluate(() => {
    const { manuals: { open, held }, seat } = window.__museumHall;
    return { open, at: held.at, of: held.leaves.length, seated: seat.settled };
  });
  /** Where on the page the head and the foot of the sheet are: an A4 sheet, in millimetres from its middle. */
  const edges = () => page.evaluate(() => {
    const { manuals: { held }, camera } = window.__museumHall;
    return [148.5, -148.5].map((y) => ((1 - held.desk.localToWorld(window.__probed.at.clone().set(0, y, 0)).project(camera).y) / 2) * window.innerHeight);
  });
  await page.locator('[aria-label="Guide"]').tap();
  await page.waitForTimeout(2500);
  await shot('2-guide');
  let now = await state();
  console.log(name, 'keyboard', had, 'guide', JSON.stringify(now));
  if (!now.open) fault('the guide did not come');
  if (await board()) fault('the keyboard lies over the guide');
  if (shape === 'side' && engine === 'chromium') {
    // The page is read from its top down, with a finger that turns no page.
    const finger = await context.newCDPSession(page);
    const touch = (type, y) => finger.send('Input.dispatchTouchEvent', { type, touchPoints: y === undefined ? [] : [{ x: width / 2, y }] });
    const top = await page.evaluate(() => window.__museumHall.loupe.y);
    const [head] = await edges();
    if (head < 0 || head > height * 0.2) fault(`the head of the page is at ${Math.round(head)} of ${height}`);
    await touch('touchStart', height - 40);
    for (let y = height - 60; y > 40; y -= 20) await touch('touchMove', y);
    await touch('touchEnd');
    await page.waitForTimeout(500);
    await shot('2-further-down');
    if (!(await page.evaluate(() => window.__museumHall.loupe.y) > top)) fault('the page does not move up under a finger');
    if ((await state()).at !== 0) fault('a finger that moves the page turned it');
    for (let i = 0; i < 6; i += 1) {
      await touch('touchStart', height - 40);
      for (let y = height - 60; y > 40; y -= 40) await touch('touchMove', y);
      await touch('touchEnd');
    }
    await page.waitForTimeout(500);
    await shot('2-foot');
    const foot = (await edges())[1];
    if (foot > height || foot < height * 0.8) fault(`the foot of the page is at ${Math.round(foot)} of ${height}`);
  }
  await page.touchscreen.tap(width / 2, height / 2);
  await page.waitForTimeout(1500);
  await shot('3-next-page');
  now = await state();
  if (now.at !== 1 % now.of) fault(`a tap went to page ${now.at + 1}`);
  if (!now.seated) fault('a tap on the paper left the machine');
  await page.locator('[aria-label="Close the guide"]').tap();
  await page.waitForTimeout(1500);
  await shot('4-put-away');
  now = await state();
  if (now.open || !now.seated) fault(`after closing: ${JSON.stringify(now)}`);
  if (await board() !== had) fault('the keyboard is not as it was');
  // A tap beside the paper puts it away too, and no more than that.
  await page.locator('[aria-label="Guide"]').tap();
  await page.waitForTimeout(2000);
  await page.touchscreen.tap(...(shape === 'phone' ? [width / 2, height - 20] : [30, height / 2]));
  await page.waitForTimeout(1500);
  now = await state();
  if (now.open || !now.seated) fault(`after a tap beside: ${JSON.stringify(now)}`);
  if (await page.locator('.museum-pill').count()) fault('the line to the machine is not as it was');
  await context.close();
}

for (const station of stations) for (const shape of Object.keys(SHAPES)) await visit(station, shape).catch((error) => faults.push(`${station}-${shape}: ${error.message.slice(0, 300)}`));
await browser.close();
console.log(faults.length ? `FAULTS\n${faults.join('\n')}` : 'OK');
process.exit(faults.length ? 1 : 0);
