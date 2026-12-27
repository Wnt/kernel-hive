// Opens the on-screen keyboards of the museum hall in a real browser, types on them
// and photographs them (spa/src/museum/board/).
//   node hall-board-probe.mjs <origin/base/> <out-dir> [station ...]
// The page has to be built with VITE_HALL_BASE=/hall/, as for hall-keys-probe.mjs, whose
// needs are the same. BROWSER=webkit tries Safari's engine; its touches are made by script.
// SHAPES=phone,side tries only those pages. It types only where a line of text does no harm: vic20, freedos and linux012.
import { mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';

const playwright = createRequire(`${process.env.NODE_PATH ?? process.cwd()}/`)('playwright');
const [,, base, out, ...chosen] = process.argv;
const engine = process.env.BROWSER ?? 'chromium';
const stations = chosen.length ? chosen : ['vic20', 'win311', 'win95', 'win2000', 'winxp'];
mkdirSync(out, { recursive: true });
const browser = await playwright[engine].launch(engine === 'chromium' ? { channel: 'chrome', headless: !process.env.HEADED } : {});
const faults = [];
const TOUCH = { deviceScaleFactor: 2, hasTouch: true, isMobile: true };
const PAGES = {
  phone: { ...TOUCH, viewport: { width: 390, height: 844 } },
  side: { ...TOUCH, viewport: { width: 844, height: 390 } },
  // Safari's bars leave a phone on its side no more than this.
  low: { ...TOUCH, viewport: { width: 812, height: 311 } },
  tablet: { ...TOUCH, viewport: { width: 820, height: 1180 } },
  tabletside: { ...TOUCH, viewport: { width: 1180, height: 820 } },
};
const TYPED = {
  vic20: ['Q', 'W', 'Shift', '2', 'H', 'I'],
  freedos: ['V', 'E', 'R', 'Enter'],
  linux012: ['L', 'S', 'Enter'],
  // Letters, and a sign behind Shift: at a BASIC prompt, or in a command line.
  ...Object.fromEntries(['c64', 'c128', 'plus4', 'pet2001', 'cbm8032', 'cbm2', 'oricatmos', 'dragon32', 'bbcmicro', 'armeval', 'amstradcpc', 'msx2', 'svi728', 'svi738', 'svi328', 'msxturbor', 'cpm22', 'mpf2',
    'apple2', 'apple2e', 'atari800xl', 'its', 'multics', 'mvs38', 'pdp11', 'decos', 'vax43bsd', 'perq', 'medley'].map((id) => [id, ['H', 'I', 'Shift', '2', 'Shift', '8']])),
  kc854: ['Q', 'Z', 'Y', 'Shift', '2'], sinclairql: ['H', 'I', 'Shift', '2'], samcoupe: ['H', 'I', 'Shift', '2'],
  crayconsole: ['H', 'I', 'Shift', '2'], craystation: ['H', 'I', 'Shift', '2'], cdc6600: ['A', 'B', '.'], besm6: ['H', 'I'], pdp1: ['3', 'H', 'I', 'Shift', '4'], pdp7: ['D', 'A', 'T', 'E', 'Return'], trs80m3: ['H', 'I', 'Shift', '2'],
  // The first letter is a word of BASIC on these: PRINT "HI.
  zx81: ['P', 'Shift', 'P', 'H', 'I'], zxspectrum: ['P', 'Symbol Shift', 'P', 'H', 'I'],
};

const shapes = process.env.SHAPES?.split(',') ?? Object.keys(PAGES);

async function visit(station, shape) {
  const name = `${station}-${shape}`;
  const context = await browser.newContext({ ignoreHTTPSErrors: true, ...PAGES[shape] });
  const page = await context.newPage();
  const shot = (what) => page.screenshot({ path: `${out}/${name}-${what}.png` });
  page.on('pageerror', (error) => faults.push(`${name}: ${error.message}`));
  await page.goto(`${base}museum?at=${station}&role=viewer`);
  // A machine may stand in the entrance as well as in its own room: the one before the visitor is meant.
  await page.waitForFunction((id) => {
    const hall = window.__museumHall;
    if (!hall) return false;
    const away = ({ at }) => at.distanceTo(hall.camera.position);
    const [nearest] = hall.exact.all.filter(({ machine }) => machine.id === id).sort((a, b) => away(a) - away(b));
    window.__probed = nearest;
    return nearest?.near !== null && typeof nearest?.near === 'object';
  }, station, { timeout: 90000 });
  await page.waitForTimeout(1500);
  /** Where the machine is on the page, or once one sits at it the middle of its keyboard. */
  const spot = (seated) => page.evaluate((keys) => {
    const hall = window.__museumHall;
    const point = window.__probed.at.clone().setY(0.75);
    if (keys) {
      point.set(0, 0, 0);
      for (const key of hall.seat.keys) point.add(key);
      point.divideScalar(hall.seat.keys.length);
    }
    point.project(hall.camera);
    const box = document.querySelector('.museum canvas').getBoundingClientRect();
    return [box.left + ((point.x + 1) / 2) * box.width, box.top + ((1 - point.y) / 2) * box.height];
  }, seated);
  await page.touchscreen.tap(...await spot(false));
  await page.waitForFunction(() => window.__museumHall.seat.settled, null, { timeout: 15000 });
  const live = await page.waitForFunction(() => !document.querySelector('.museum-pill'), null, { timeout: 60000 }).then(() => true, () => false);
  if (!live) faults.push(`${name}: the machine did not come up`);
  await page.waitForTimeout(1500);
  await page.touchscreen.tap(...await spot(true));
  await page.waitForSelector('.machine-keys .key-board', { timeout: 5000 });
  await page.waitForTimeout(1200);
  await shot('1-open');
  const size = await page.evaluate(() => {
    const keys = [...document.querySelectorAll('.key-board g[role=button]')].map((key) => key.getBoundingClientRect());
    const whole = document.querySelector('.machine-keys').getBoundingClientRect();
    return {
      keys: keys.length, narrowest: Math.min(...keys.map(({ width }) => width)), lowest: Math.min(...keys.map(({ height }) => height)),
      share: whole.height / window.innerHeight, beside: keys.filter(({ left, right }) => left < 0 || right > window.innerWidth).length,
      ticks: Boolean(document.querySelector('.machine-keys input[switch]')),
    };
  });
  console.log(name, JSON.stringify(size));
  if (size.beside || size.narrowest < 30 || size.share > 0.65) faults.push(`${name}: the keys do not fit`);
  const tap = async (label) => {
    const box = await page.locator(`.key-board g[role=button][aria-label="${label}"]`).first().boundingBox();
    await page.touchscreen.tap(box.x + box.width / 2, box.y + box.height / 2);
    await page.waitForTimeout(150);
  };
  if (shape === 'phone' && TYPED[station]) {
    for (const label of TYPED[station]) {
      await tap(label);
      if (/shift$/i.test(label)) await shot('2-shift-waits');
    }
    await page.waitForTimeout(1500);
    await shot('3-typed');
  }
  const pages = page.locator('.machine-keys-strip button[aria-pressed]');
  for (let i = 1; i < await pages.count(); i += 1) {
    await pages.nth(i).tap();
    await page.waitForTimeout(250);
    await shot(`4-page-${i}`);
  }
  await page.locator('.machine-keys-close').tap();
  await page.waitForTimeout(1000);
  await shot('5-closed');
  await context.close();
}

for (const station of stations) {
  for (const shape of shapes) {
    await visit(station, shape).catch((error) => faults.push(`${station}-${shape}: ${error.message.slice(0, 300)}`));
  }
}
await browser.close();
console.log(faults.length ? `FAULTS\n${faults.join('\n')}` : 'OK');
process.exit(faults.length ? 1 : 0);
