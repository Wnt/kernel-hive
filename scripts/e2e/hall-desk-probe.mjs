// At a computer: clicks keys on the models of machines in the museum hall, and has their
// paper guides beside them, in a real browser with a mouse (spa/src/museum/boardKeys.ts, guideAside.ts).
//   node hall-desk-probe.mjs <origin/base/> <out-dir> [station ...]
// Needs what hall-keys-probe.mjs needs. SIZE=1280x720 tries another window. It clicks only Shift, twice, and
// F7 on the Star, its OPEN: neither changes anything on a machine that is left alone.
import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';

const { chromium } = createRequire(`${process.env.NODE_PATH ?? process.cwd()}/`)('playwright');
const [,, base, out, ...chosen] = process.argv;
const stations = chosen.length ? chosen : ['star', 'c64', 'win311', 'zx81', 'atari800xl', 'crayconsole', 'g4cube', 'svi738'];
const [width, height] = (process.env.SIZE ?? '1440x900').split('x').map(Number);
mkdirSync(out, { recursive: true });
const browser = await chromium.launch({ channel: 'chrome', headless: !process.env.HEADED });
const faults = [];

async function visit(station) {
  const context = await browser.newContext({ ignoreHTTPSErrors: true, viewport: { width, height }, deviceScaleFactor: 2 });
  const page = await context.newPage();
  const fault = (what) => faults.push(`${station}: ${what}`);
  const shot = (what) => page.screenshot({ path: `${out}/${station}-${what}.png` });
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
  /** Where on the page the machine is, or a key of it. */
  const spot = (key) => page.evaluate((id) => {
    const hall = window.__museumHall;
    let point = window.__probed.at.clone().setY(0.75);
    if (id) {
      const { bed } = hall.keys;
      const cap = bed?.caps.find((one) => one.id === id);
      if (!cap) return null;
      point = cap.middle.clone();
      point.y = cap.box.max.y;
      point.applyMatrix4(bed.into.clone().invert()).applyMatrix4(bed.model.matrixWorld);
    }
    point.project(hall.camera);
    const box = document.querySelector('.museum canvas').getBoundingClientRect();
    return [box.left + ((point.x + 1) / 2) * box.width, box.top + ((1 - point.y) / 2) * box.height];
  }, key);
  const seated = () => page.evaluate(() => window.__museumHall.seat.settled);
  const down = () => page.evaluate(() => window.__museumHall.keys.bed.caps.filter(({ depth }) => depth > 0.2).map(({ id }) => id));
  // A lid or a button of a drive may be in the middle: a click there would not sit down.
  const [x, y] = await spot(null);
  const place = await page.evaluate(([left, top, id]) => {
    const hall = window.__museumHall;
    for (let far = 0; far < 260; far += 20) {
      for (const [dx, dy] of [[0, -far], [-far, 0], [far, 0], [0, far]]) {
        const thing = hall.thingAt([left + dx, top + dy]);
        if (thing?.kind === 'machine' && thing.station === id) return [left + dx, top + dy];
      }
    }
    return null;
  }, [x, y, station]);
  if (!place) { fault('no way to sit down'); await context.close(); return; }
  await page.mouse.click(...place);
  await page.waitForFunction(() => window.__museumHall.seat.settled, null, { timeout: 15000 });
  const live = await page.waitForFunction(() => !document.querySelector('.museum-pill'), null, { timeout: 60000 }).then(() => true, () => false);
  if (!live) fault('the machine did not come up');
  await page.waitForTimeout(1500);
  await shot('1-seated');

  const keys = await page.evaluate(() => window.__museumHall.keys.bed?.caps.map(({ id }) => id) ?? []);
  console.log(station, keys.length, 'keys');
  if (!keys.length) { fault('no keys on the model'); await context.close(); return; }
  /** Clicks every key's middle in thought: what is under the mouse there. */
  const wrong = [];
  for (const key of keys) {
    const at = await spot(key);
    const found = await page.evaluate((point) => { const hall = window.__museumHall; return hall.keys.at(hall.rayAt(point), 2.5); }, at);
    if (found !== key) wrong.push(`${key}>${found}`);
  }
  if (wrong.length) fault(`under the mouse: ${wrong}`);
  const click = async (key, what) => {
    await page.mouse.move(...await spot(key));
    await page.mouse.down();
    await page.waitForTimeout(300);
    if (!(await down()).includes(key)) fault(`${key} did not go down`);
    await shot(what);
    await page.mouse.up();
    await page.waitForTimeout(400);
  };
  const shift = keys.find((id) => /^shift/i.test(id));
  if (shift) {
    await click(shift, '2-shift-held');
    if (!(await down()).includes(shift)) fault('a clicked Shift does not wait');
    await click(shift, '3-shift-again');
  }
  if (station === 'star') await click('F7', '4-open-held');
  if ((await down()).length) fault(`still down: ${await down()}`);

  const guide = page.locator('.museum-corner button[aria-label="Guide"]');
  if (await guide.count()) {
    await guide.click();
    await page.waitForTimeout(2500);
    await shot('5-guide');
    const paper = await page.evaluate(() => ({ open: window.__museumHall.manuals.open, at: window.__museumHall.manuals.held.at, of: window.__museumHall.manuals.held.leaves.length }));
    console.log(station, 'guide', JSON.stringify(paper));
    if (!paper.open) fault('the guide did not come');
    if (shift) { await click(shift, '6-shift-with-guide'); await click(shift, '6-shift-over'); }
    const middle = await page.evaluate(() => {
      const { manuals: { held }, camera } = window.__museumHall;
      return ((held.desk.getWorldPosition(window.__probed.at.clone()).project(camera).x + 1) / 2) * window.innerWidth;
    });
    await page.mouse.click(middle, height / 2);
    await page.waitForTimeout(1500);
    await shot('7-next-page');
    const at = await page.evaluate(() => window.__museumHall.manuals.held.at);
    if (at !== 1 % paper.of) fault(`a click on the paper went to page ${at + 1}`);
    if (!await seated()) fault('a click on the paper left the machine');
    await guide.click();
    await page.waitForTimeout(1500);
    await shot('8-put-down');
    if (await page.evaluate(() => window.__museumHall.manuals.open)) fault('the guide was not put down');
  } else console.log(station, 'has no guide');
  if (!await seated()) fault('not at the machine any more');
  await context.close();
}

for (const station of stations) await visit(station).catch((error) => faults.push(`${station}: ${error.message.slice(0, 300)}`));
await browser.close();
console.log(faults.length ? `FAULTS\n${faults.join('\n')}` : 'OK');
process.exit(faults.length ? 1 : 0);
