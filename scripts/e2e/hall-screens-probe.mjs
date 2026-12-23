// Sits down at machines of the museum hall in a real browser and photographs their screens, with the
// station's still picture on the glass, so that no station is woken.
//   node hall-screens-probe.mjs <origin/base/> <out-dir> [station,station…]
// PAN=<station> also uses that one for real, enlarges it and moves the mouse to the edges: the
// screen has to follow until its own edge is in sight, and the machine's pointer with it.
// PHONE=1 takes the pictures as a phone held upright shows them.
// The page has to be built with VITE_HALL_BASE=/hall/, which gives the window its
// __museumHall handle, and staged or run by vite, where ?role= is allowed.
// Needs playwright in NODE_PATH or the current directory, and Chrome.
import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';

const { chromium } = createRequire(`${process.env.NODE_PATH ?? process.cwd()}/`)('playwright');
const [,, base, out, asked] = process.argv;
mkdirSync(out, { recursive: true });
const PHONE = Boolean(process.env.PHONE);
const VIEW = PHONE ? { width: 390, height: 844 } : { width: 1150, height: 780 };
const browser = await chromium.launch({ channel: 'chrome', headless: !process.env.HEADED });
const faults = [];
const context = await browser.newContext({ ignoreHTTPSErrors: true, viewport: VIEW, ...(PHONE && { deviceScaleFactor: 2, hasTouch: true, isMobile: true }) });

async function open(at) {
  const page = await context.newPage();
  page.on('pageerror', (error) => faults.push(error.message));
  await page.goto(`${base}museum${at ? `?at=${at}` : ''}${at ? '&' : '?'}role=viewer`);
  await page.waitForFunction(() => window.__museumHall?.places[0], null, { timeout: 90000 });
  return page;
}

/** The machine's near model has come, or will not: one far from where the visitor stands has none until one sits down. */
const near = (page, station) => page.waitForFunction((id) => {
  const hall = window.__museumHall;
  const found = hall.exact.all.filter(({ machine }) => machine.id === id);
  return found.some((one) => one.near !== null && typeof one.near === 'object');
}, station, { timeout: 45000 }).catch(() => console.log(`${station}: its near model does not come from here, so this is the far one`));
const boxOf = (page) => page.evaluate(() => window.__museumHall.screenBox());

const page = await open('');
const stations = asked ? asked.split(',')
  : await page.evaluate(() => [...new Set(window.__museumHall.tour.stops.map(({ station }) => station).filter(Boolean))]);
for (const station of stations) {
  try {
    const found = await page.evaluate((id) => {
      const hall = window.__museumHall;
      const stop = hall.tour.stops.find((one) => one.station === id);
      if (stop) hall.go(stop);
      return stop?.part ?? null;
    }, station);
    if (found === null) { faults.push(`${station}: no stop`); continue; }
    await near(page, station);
    const sat = await page.evaluate(([part, id]) => {
      const hall = window.__museumHall;
      return hall.sit(part, id, hall.still(part, id));
    }, [found, station]);
    if (!sat) { console.log(`${station}: no screen to sit at`); continue; }
    await page.waitForFunction(() => window.__museumHall.seat.settled, null, { timeout: 15000 });
    await page.waitForTimeout(700);
    const { top, bottom, left, right } = await boxOf(page);
    console.log(`${station}: above ${Math.round(top)} px, ${Math.round(right - left)}x${Math.round(bottom - top)}`);
    if (top < 20) faults.push(`${station}: its screen is ${Math.round(top)} px from the top of the page`);
    await page.screenshot({ path: `${out}/${station}.jpg`, type: 'jpeg', quality: 80 });
    await page.evaluate(() => window.__museumHall.rise());
    await page.waitForFunction(() => !window.__museumHall.seat.active, null, { timeout: 15000 });
  } catch (error) {
    faults.push(`${station}: ${error.message.slice(0, 200)}`);
  }
}
await page.close();

const { PAN } = process.env;
if (PAN) {
  const used = await open(PAN);
  await near(used, PAN);
  await used.waitForTimeout(1500);
  await used.mouse.click(VIEW.width / 2, VIEW.height / 2);
  await used.waitForFunction(() => window.__museumHall.seat.settled, null, { timeout: 20000 });
  await used.waitForTimeout(1500);
  const whole = await boxOf(used);
  const middle = [(whole.left + whole.right) / 2, (whole.top + whole.bottom) / 2];
  await used.mouse.move(...middle);
  await used.keyboard.down('Control');
  for (let i = 0; i < 20; i += 1) await used.mouse.wheel(0, -10);
  await used.keyboard.up('Control');
  await used.waitForTimeout(300);
  const large = await boxOf(used);
  if (large.left > -20 || large.right < VIEW.width + 20) faults.push(`not enlarged past the page: ${JSON.stringify(large)}`);
  const ends = { left: [6, middle[1]], right: [VIEW.width - 6, middle[1]], top: [middle[0], 6], bottom: [middle[0], VIEW.height - 6] };
  for (const [side, at] of Object.entries(ends)) {
    await used.mouse.move(...middle, { steps: 3 });
    await used.mouse.move(...at, { steps: 8 });
    await used.waitForTimeout(2500);
    const now = await boxOf(used);
    const inside = { left: now.left, right: VIEW.width - now.right, top: now.top, bottom: VIEW.height - now.bottom }[side];
    console.log(`${PAN} ${side}: ${Math.round(inside)} px inside the page`);
    if (inside < 20) faults.push(`${PAN}: the ${side} edge of its screen did not come into sight (${Math.round(inside)} px)`);
    await used.screenshot({ path: `${out}/pan-${PAN}-${side}.jpg`, type: 'jpeg', quality: 80 });
  }
}
await browser.close();
console.log(faults.length ? `FAULTS\n${faults.join('\n')}` : 'OK');
process.exit(faults.length ? 1 : 0);
