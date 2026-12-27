// Lights the lamps of machines in the hall and opens what opens on them, in a real browser:
//   node live-check.mjs <url of /museum> <out-prefix> <folder of hq models> <station> [station ...]
// Needs playwright in NODE_PATH or the current directory. The models come from the folder, so
// nothing has to be published. What a machine says of its lamps is made up here. Every step is
// photographed, and what went wrong is said with FAIL. SIZE=390x844 TOUCH=1 is a phone.
import { createRequire } from 'node:module';
import { existsSync, readFileSync } from 'node:fs';
import { gzipSync } from 'node:zlib';

const { chromium } = createRequire(`${process.env.NODE_PATH ?? process.cwd()}/`)('playwright');
const [,, url, out, models, ...stations] = process.argv;
const [width, height] = (process.env.SIZE ?? '1440x900').split('x').map(Number);
const touch = Boolean(process.env.TOUCH);
const browser = await chromium.launch({ channel: 'chrome', headless: !process.env.HEADED });
const context = await browser.newContext({ viewport: { width, height }, hasTouch: touch, isMobile: touch, ignoreHTTPSErrors: true, serviceWorkers: 'block' });
await context.route('**/hq/*.glb.gz', (route) => {
  const file = `${models}/${new URL(route.request().url()).pathname.split('/').pop().replace('.gz', '')}`;
  return existsSync(file) ? route.fulfill({ contentType: 'application/gzip', body: gzipSync(readFileSync(file)) }) : route.continue();
});
const page = await context.newPage();
// The real pointer lock would take the cursor of whoever sits at this computer.
await page.addInitScript(() => { Element.prototype.requestPointerLock = () => Promise.reject(new DOMException('no lock in tests')); });
page.on('pageerror', (error) => console.log('FAIL page error', error.message));
let shots = 0;
const shoot = async (name) => { await page.screenshot({ path: `${out}-${String(shots).padStart(2, '0')}-${name}.png` }); shots += 1; };
const check = (what, right) => console.log(right ? 'ok  ' : 'FAIL', what);
const wait = (ms) => page.waitForTimeout(ms);

await page.goto(url);
await page.waitForFunction(() => window.__museumHall?.places[0], null, { timeout: 60000 });
for (const station of stations) {
  const part = await page.evaluate((id) => {
    const hall = window.__museumHall;
    const stop = hall.tour.stops.find((one) => one.station === id);
    hall.go(stop);
    return stop.part;
  }, station);
  const named = () => page.evaluate(([at, id]) => {
    const hall = window.__museumHall;
    const model = hall.exact.model(hall.machine(at, id));
    const names = [];
    model.traverse(({ name }) => { if (/^lamp_/.test(name)) names.push(name); });
    // A part of many materials has children with names like its own: only the hall's own list counts.
    for (const { live } of hall.exact.parts.made.values()) if (live.model === model) names.push(...live.parts.map(({ id }) => id));
    return names;
  }, [part, station]);
  await page.waitForFunction(([at, id]) => {
    const hall = window.__museumHall;
    const machine = hall.places[at] && hall.machine(at, id);
    return machine && !hall.visitor.moving && hall.exact.model(machine) !== hall.exact.shape(machine);
  }, [part, station], { timeout: 90000 }).catch(() => {});
  await wait(1500);
  const names = await named();
  check(`${station}: ${names.join(', ') || 'nothing that lights or opens'}`, names.length > 0);
  await shoot(`${station}-idle`);
  const tell = (on, open = []) => page.evaluate(([at, id, words]) => window.__museumHall.touch.tell(at, id, words),
    [part, station, { by: 'check', has: on, on, open }]);
  await tell(names.filter((name) => name.startsWith('lamp_')).map((name) => name.slice(5)));
  await wait(400);
  await shoot(`${station}-lit`);
  await tell([]);
  /** Where on the page a part is, and what a click there would do. */
  const spot = (id) => page.evaluate(([at, key, name]) => {
    const hall = window.__museumHall;
    const { box, node } = [...hall.exact.parts.made.values()].flatMap(({ live }) => live.parts)
      .find((one) => one.id === name && hall.exact.model(hall.machine(at, key)).getObjectById(one.node.id));
    const { min, max } = box;
    const point = min.clone().add(max).multiplyScalar(0.5);
    // The side that looks at the visitor.
    const seen = [...Array(5)].flatMap((_, i) => [...Array(5)].flatMap((__, j) => [...Array(5)].map((___, k) => (
      point.clone().set(min.x + ((max.x - min.x) * i) / 4, min.y + ((max.y - min.y) * j) / 4, min.z + ((max.z - min.z) * k) / 4)))))
      .map((one) => { const { x, y } = node.localToWorld(one).project(hall.camera); return [((x + 1) / 2) * innerWidth, ((1 - y) / 2) * innerHeight]; })
      .filter(([x, y]) => x > 0 && y > 0 && x < innerWidth && y < innerHeight);
    const hits = (where) => { const thing = hall.thingAt(where); return thing?.kind === 'part' && thing.id === name; };
    // Well inside the part: a pixel beside its edge the click opens the machine's notes, over all that follows.
    const clear = ([x, y], by) => [[0, 0], [by, 0], [-by, 0], [0, by], [0, -by]].every(([dx, dy]) => hits([x + dx, y + dy]));
    return seen.find((where) => clear(where, 3)) ?? seen.find((where) => clear(where, 1)) ?? null;
  }, [part, station, id]);
  const share = (id) => page.evaluate(([at, key, name]) => {
    const hall = window.__museumHall;
    return [...hall.exact.parts.made.values()].flatMap(({ live }) => live.parts)
      .find((one) => one.id === name && hall.exact.model(hall.machine(at, key)).getObjectById(one.node.id)).share;
  }, [part, station, id]);
  const press = async ([x, y]) => { if (touch) await page.touchscreen.tap(x, y); else { await page.mouse.move(x, y); await wait(200); await page.mouse.click(x, y); } };
  for (const id of names.filter((name) => !name.startsWith('lamp_'))) {
    const where = await spot(id);
    check(`${station}: ${id} can be reached from its stop`, where !== null);
    if (!where) continue;
    await press(where);
    if (id.startsWith('button_')) {
      await wait(2500);
      await shoot(`${station}-${id}`);
      const again = await spot(id);
      if (again) await press(again);
      await wait(2500);
      // What stands open before the button now would hide the next part.
      await page.evaluate(([at, key]) => { const hall = window.__museumHall; hall.exact.parts.shut(hall.machine(at, key)); }, [part, station]);
      continue;
    }
    await wait(2500);
    check(`${station}: ${id} opens`, await share(id) === 1);
    await shoot(`${station}-${id}-open`);
    const again = await spot(id);
    if (again) await press(again);
    await wait(2500);
    check(`${station}: ${id} shuts`, await share(id) === 0);
  }
}
await browser.close();
