// Uses the office printer of the hall in a real browser, against a printer made up
// here: node printer-check.mjs <url of /museum> <out-prefix> [folder of hq models]
// Doors, trays and prints are answered by this script, so the real printer is left
// alone; only its picture is the real stream. Every step is photographed, and what
// went wrong is said with FAIL. SIZE=390x844 TOUCH=1 is a phone. ONLY=guest or ONLY=carry tries that part alone.
import { createRequire } from 'node:module';
import { existsSync, readFileSync, writeFileSync } from 'node:fs';
import { gzipSync, inflateSync } from 'node:zlib';

const { chromium } = createRequire(`${process.env.NODE_PATH ?? process.cwd()}/`)('playwright');
const [,, url, out, models] = process.argv;
const [width, height] = (process.env.SIZE ?? '1440x900').split('x').map(Number);
const touch = Boolean(process.env.TOUCH);
const FROM = process.env.FROM ?? 'win95';
const browser = await chromium.launch({ channel: 'chrome', headless: !process.env.HEADED });
const context = await browser.newContext({ viewport: { width, height }, hasTouch: touch, isMobile: touch, ignoreHTTPSErrors: true, serviceWorkers: 'block' });

// --- the made-up printer ---------------------------------------------------------------
const paint = await context.newPage();
await paint.setViewportSize({ width: 608, height: 856 });
const sheets = {};
for (const [name, words] of [['one', 'Quarterly letter'], ['two', 'Second page'], ['back', 'The other side']]) {
  await paint.setContent(`<body style="margin:60px;font:22px/1.5 Georgia"><h1>${words}</h1>${`<p>${'The quick brown fox jumps over the lazy dog. '.repeat(5)}</p>`.repeat(4)}`);
  sheets[name] = await paint.screenshot();
}
await paint.close();
const unit = {
  phase: 'ready', power: 'on', responsive: true,
  hw: { doors: { front: false, rear: false }, tray2_out: false, paper: { 1: 0, 2: 100 }, cord: true, feeder: 0 },
  engine: { doors: { front: false, rear: false }, tray2_out: false, stuck: [] },
  scanner: { models: true, originals: true, feeder: { sheets: 0, loaded: false, documents: [] }, glass: { original: null } },
};
const own = { source: 'network', station: FROM, job: 7, proto: 'raw', name: 'letter.doc' };
let tray = [
  { serial: 1, run: 1, sheet: 1, image: 'p000001-cmyk.png', source: 'local', job: 5 },
  { serial: 2, run: 1, sheet: 2, image: 'p000002-cmyk.png', duplex: true, face: 'front', source: 'copy', job: 6 },
  { serial: 3, run: 1, sheet: 2, image: 'p000003-cmyk.png', duplex: true, face: 'back', source: 'copy', job: 6 },
];
let jobs = [];
/** Pages whose sheet is not in the bin yet. */
let inside = [];
const calls = [];
const laid = [];
const pictures = [];
const laidOn = (on, name) => {
  if (on === 'glass') { unit.scanner.glass.original = name; return { original: name, glass: unit.scanner.glass }; }
  const documents = [...unit.scanner.feeder.documents, { front: name }];
  unit.scanner.feeder = { sheets: documents.length, loaded: true, documents };
  return { original: name, feeder: unit.scanner.feeder };
};
const act = {
  door: ({ name, open }) => { unit.engine.doors[name] = open; unit.hw.doors[name] = open; if (name === 'front' && open) unit.hw.paper[1] = 0; },
  tray: ({ out: is }) => { unit.engine.tray2_out = is; unit.hw.tray2_out = is; },
  paper: ({ tray: which, level }) => { unit.hw.paper[which] = level; },
  phone: ({ cord }) => { unit.hw.cord = cord; },
  power: ({ on }) => { unit.power = on ? 'on' : 'off'; },
  glass: ({ original }) => { unit.scanner.glass.original = original; },
  lay: ({ on, front, back }) => {
    laid.push({ on, front, back });
    return laidOn(on, `sheet-1735212345-${front.page.slice(0, 7)}`);
  },
  feeder: ({ documents = [] }) => {
    unit.scanner.feeder = { sheets: documents.length, loaded: documents.length > 0, documents: documents.map((one) => (typeof one === 'string' ? { front: one } : one)) };
  },
  take: () => { const taken = tray.filter((one) => !one.taken); tray = tray.map((one) => ({ ...one, taken: true })); return { taken }; },
};
const json = (route, body) => route.fulfill({ contentType: 'application/json', body: JSON.stringify(body) });
await context.route('**/mfp/hpm477/**', (route) => {
  const request = route.request();
  const path = new URL(request.url()).pathname.replace(/^.*\/mfp\/hpm477/, '');
  if (path.startsWith('/pages/')) return route.fulfill({ contentType: 'image/png', body: sheets[{ 2: 'two', 3: 'back' }[Number(path.slice(8, 14))] ?? 'one'] });
  if (path.startsWith('/originals/')) return route.fulfill({ contentType: 'image/png', body: sheets.two });
  if (path === '/api/originals') return json(route, { items: ['chart', 'letter', 'table'].map((name) => ({ name, title: name })) });
  if (path === '/api/pages') return json(route, { tray, in_printer: inside });
  if (path === '/api/state') return json(route, unit);
  if (request.method() === 'POST') {
    const name = path.replace('/api/', '');
    if (name.startsWith('paper/')) {
      calls.push(name);
      const rows = inflateSync(request.postDataBuffer());
      // The first line written goes through here, 35 mm left of the middle and 15 below it.
      const [x, y] = [Math.round((0.5 - 35 / 210) * 1240), Math.round((0.5 + 15 / 297) * 1754)];
      const inked = [-2, 0, 2].every((dx) => [-2, 0, 2].every((dy) => rows[((y + dy) * 1240 + x + dx) * 3] < 70));
      pictures.push({ on: name.slice(6), size: rows.length, inked });
      writeFileSync(`${out}-paper-${pictures.length}.ppm`, Buffer.concat([Buffer.from('P6\n1240 1754\n255\n'), rows.subarray(0, 1240 * 1754 * 3)]));
      return json(route, laidOn(name.slice(6), `sheet-17352${12345 + pictures.length}-paper`));
    }
    const body = request.postDataJSON() ?? {};
    calls.push(`${name} ${JSON.stringify(body)}`);
    return json(route, act[name]?.(body) ?? {});
  }
  return json(route, {});
});
await context.route('**/print-activity?**', (route) => json(route, { printer: 'hpm477', jobs, jammed: false }));
// What the BESM-6 printed: three forms, which are two sheets.
const LISTING = '1798283796165-LISTING';
await context.route('**/prints/besm6', (route) => json(route, { prints: [{ id: LISTING, size: 9000 }] }));
await context.route(`**/prints/besm6/${LISTING}`, (route) => route.fulfill({
  contentType: 'text/plain; charset=utf-8',
  body: [1, 2, 3].map((form) => Array.from({ length: 60 }, (_, i) => `FORM ${form} LINE ${i} ${'0123456789'.repeat(11)}`).join('\n')).join('\f'),
}));
if (models) {
  await context.route('**/hq/m477.*.glb.gz', (route) => {
    const file = `${models}/${new URL(route.request().url()).pathname.split('/').pop().replace('.gz', '')}`;
    return existsSync(file) ? route.fulfill({ contentType: 'application/gzip', body: gzipSync(readFileSync(file)) }) : route.continue();
  });
}

// --- the visit -----------------------------------------------------------------------------
const page = await context.newPage();
page.on('pageerror', (error) => console.log('FAIL page error', error.message));
page.on('console', (message) => { if (message.type() === 'error' || /\[museum\]/.test(message.text())) console.log(message.type(), message.text().slice(0, 300)); });
let shots = 0;
const shoot = async (name) => { await page.screenshot({ path: `${out}-${String(shots).padStart(2, '0')}-${name}.png` }); shots += 1; };
const check = (what, right) => console.log(right ? 'ok  ' : 'FAIL', what);
const wait = (ms) => page.waitForTimeout(ms);
/** Where on the page a point of the printer in use is, in its own millimetres. */
const at = (point, node) => page.evaluate(([[x, y, z], name]) => {
  const hall = window.__museumHall;
  const root = hall.printers.rig.scene.getObjectByName(name ?? 'machine');
  const spot = root.localToWorld(hall.camera.position.clone().set(x, y, z)).project(hall.camera);
  return [((spot.x + 1) / 2) * innerWidth, ((1 - spot.y) / 2) * innerHeight];
}, [point, node]);
const press = async ([x, y]) => { if (touch) await page.touchscreen.tap(x, y); else { await page.mouse.move(x, y); await wait(120); await page.mouse.click(x, y); } };
/** Draws with the mouse or a finger, photographed on the way. */
const cdp = await context.newCDPSession(page);
const drag = async ([x0, y0], [x1, y1], name) => {
  const point = (k) => ({ x: x0 + (x1 - x0) * k, y: y0 + (y1 - y0) * k });
  const send = (type, k) => cdp.send('Input.dispatchTouchEvent', { type, touchPoints: type === 'touchEnd' ? [] : [point(k)] });
  if (touch) await send('touchStart', 0);
  else { await page.mouse.move(x0, y0); await page.mouse.down(); }
  for (let i = 1; i <= 24; i += 1) {
    if (touch) await send('touchMove', i / 24);
    else { const { x, y } = point(i / 24); await page.mouse.move(x, y); }
    await wait(16);
    if (name && i % 12 === 0) await shoot(`${name}-${i / 12}`);
  }
  if (touch) await send('touchEnd', 1);
  else await page.mouse.up();
};
const use = async (name, point, asked, node) => {
  const before = calls.length;
  await press(await at(point, node));
  await wait(2600);
  if (asked) check(`${name}: ${calls.slice(before).join(', ') || 'nothing asked'}`, calls.slice(before).some((call) => call.startsWith(asked)));
  await shoot(name);
};
/** Where on the page a point of the sheet in hand is, in millimetres from its middle. */
const onSheet = (x, y) => page.evaluate(([mx, my]) => {
  const hall = window.__museumHall;
  const spot = hall.printers.rig.held.desk.localToWorld(hall.camera.position.clone().set(mx, my, 0)).project(hall.camera);
  return [((spot.x + 1) / 2) * innerWidth, ((1 - spot.y) / 2) * innerHeight];
}, [x, y]);
const lies = () => page.evaluate(() => { const { loose } = window.__museumHall.printers.rig; return ['bin', 'pile', 'glass'].map((pile) => loose.shapesOf(pile).length).join(); });
const penInHand = () => page.evaluate(() => window.__museumHall.printers.rig.writer.pen);
/** How far from the mouse the middle of the red point is that shows where a pen will write; null when there is none. */
const pointAt = async ([x, y]) => {
  await page.mouse.move(x - 9, y - 7);
  await page.mouse.move(x, y);
  await wait(900);
  const [left, top] = [Math.round(x) - 12, Math.round(y) - 12];
  const picture = (await page.screenshot({ clip: { x: left, y: top, width: 24, height: 24 } })).toString('base64');
  const middle = await page.evaluate(async (data) => {
    const bits = Object.assign(new Image(), { src: `data:image/png;base64,${data}` });
    await bits.decode();
    const canvas = Object.assign(document.createElement('canvas'), { width: bits.width, height: bits.height });
    const context = canvas.getContext('2d');
    context.drawImage(bits, 0, 0);
    const { data: seen } = context.getImageData(0, 0, bits.width, bits.height);
    let [sum, across, down] = [0, 0, 0];
    for (let i = 0; i < seen.length; i += 4) {
      if (seen[i] - Math.max(seen[i + 1], seen[i + 2]) < 90) continue;
      sum += 1;
      across += (i / 4) % bits.width + 0.5;
      down += Math.floor(i / 4 / bits.width) + 0.5;
    }
    return sum ? [(across / sum / bits.width) * 24, (down / sum / bits.height) * 24] : null;
  }, picture);
  return middle && Number(Math.hypot(left + middle[0] - x, top + middle[1] - y).toFixed(1));
};
/** Writes on the top sheet with both pens, carries it to the glass and off it, and another into the feeder. */
const writeAndScan = async () => {
  await press(await at([64, 5, 340]));
  await wait(1800);
  check(`the ballpoint is in hand: ${await penInHand()}`, await penInHand() === 'ball');
  await shoot('pen-in-hand');
  if (!touch) for (const spot of [[-60, 60], [40, 110], [0, 0], [80, -120]]) {
    const far = await pointAt(await onSheet(...spot));
    check(`the red point is where the pen will write, at ${spot}: ${far} pixels off`, far !== null && far < 1.5);
    if (spot[1] === 110) await shoot('pen-points');
  }
  const line = async (points, name) => {
    for (let i = 1; i < points.length; i += 1) await drag(await onSheet(...points[i - 1]), await onSheet(...points[i]), i === 1 ? name : undefined);
  };
  await line([[-60, 60], [-20, 20], [50, 90]], 'ballpoint');
  await shoot('ballpoint-wrote');
  const under = await page.evaluate(() => window.__museumHall.printers.rig.held.under);
  check(`the pens lie ${under ? 'under' : 'beside'} the sheet`, under === height > width);
  await press(await onSheet(...(under ? [0, -189] : [155, 0])));
  await wait(700);
  check(`the marker is in hand: ${await penInHand()}`, await penInHand() === 'marker');
  await line([[-70, -40], [70, -40]], 'marker');
  await wait(400);
  await shoot('marker-wrote');
  await press(await onSheet(...(under ? [0, -189] : [155, 0])));
  await wait(500);
  check('the marker is put back', await penInHand() === null);
  await page.keyboard.press('Escape');
  await wait(2200);
  await shoot('written-pile');
  await use('lid-up-again', [180, 380, 90]);
  const [from, glass] = [await at([-70, 4, 420]), await at([40, 354, -20])];
  await drag(from, glass, 'to-the-glass');
  await wait(2600);
  await shoot('on-the-glass');
  const { on, front } = laid.at(-1) ?? {};
  const pens = front?.marks.map(({ pen }) => pen).join();
  check(`laid on the glass with what was written: ${on} ${front?.page} ${pens}`, on === 'glass' && pens === 'ball,ball,marker');
  check(`one on the glass, one on the table: ${await lies()}`, await lies() === '0,1,1');
  await use('off-the-glass', [40, 354, -20], 'glass {"original":null}');
  await wait(600);
  check(`both on the table again: ${await lies()}`, await lies() === '0,2,0');
  await use('lid-down-again', [180, 380, 90], null, 'panel_scanner_lid');
  await drag(await at([-70, 4, 420]), await at([30, 412, -60]), 'to-the-feeder');
  await wait(2200);
  await shoot('in-the-feeder');
  check(`in the feeder: ${laid.at(-1)?.on}, ${await lies()}`, laid.at(-1)?.on === 'feeder' && await lies() === '0,1,0');
  await use('feeder-out', [30, 412, -100], 'feeder {"sheets":0}');
};
const seated = () => page.evaluate(() => window.__museumHall.seat.settled);
const view = () => page.evaluate(() => window.__museumHall.printers.rig?.view);
/** A press on the case below the panel's keys, or at the window's edge where that is out of sight, steps back from it and uses nothing. */
const leavePanel = async () => {
  check('at the panel', await view() === 'panel');
  const before = calls.length;
  const below = await at([-145, 345, 205]);
  await press(below[1] < height ? below : [8, height / 2]);
  await wait(1800);
  check('a press beside the panel steps back from it', await view() === 'whole' && await seated() && calls.length === before);
  await shoot('panel-left');
};
const go = async (key) => {
  await page.evaluate((stop) => { const hall = window.__museumHall; hall.go(hall.tour.stops.find((one) => one.key === stop)); }, key);
  await page.waitForFunction(() => !window.__museumHall.visitor.moving, null, { timeout: 40000 });
  await wait(1500);
};
const sit = async () => { await press([width / 2, height / 2]); await page.waitForFunction(() => window.__museumHall.seat.settled, null, { timeout: 8000 }).catch(() => {}); };

await page.goto(url);
await page.waitForFunction(() => window.__museumHall?.places[0], null, { timeout: 60000 });
if (!process.env.ONLY) {
  await go('hpm477');
  await page.waitForFunction(() => window.__museumHall.printers.rigs.size > 0, null, { timeout: 20000 }).catch(() => console.log('FAIL no moving parts'));
  await wait(1500);
  await shoot('standing');
  await sit();
  check('at the printer', await seated());
  await wait(4000);
  await shoot('whole');
  await use('door-open', [0, 200, 236], 'door {"name":"front","open":true');
  await use('door-shut', [0, 200, 225], 'door {"name":"front","open":false', 'panel_front_door');
  await use('tray1-down', [0, 100, 236], 'paper {"tray":1,"level":100');
  await use('tray1-up', [120, 200, 220], 'paper {"tray":1,"level":0', 'panel_front_door');
  await use('tray2-out', [0, 30, 236], 'tray {"tray":2,"out":true');
  await use('paper2', [0, 50, 170], 'paper {"tray":2,"level":0', 'panel_paper_tray');
  await use('tray2-in', [0, 30, 236], 'tray {"tray":2,"out":false', 'panel_paper_tray');
  await use('lid-up', [180, 380, 90]);
  await use('glass', [60, 354, -20]);
  // One's own sheet lies before the documents of the library.
  await page.keyboard.press('ArrowRight');
  await page.keyboard.press('ArrowRight');
  await wait(1500);
  await press([width / 2, height / 2]);
  await wait(2000);
  check(`document on the glass: ${unit.scanner.glass.original}`, ['chart', 'letter', 'table'].includes(unit.scanner.glass.original));
  await shoot('glass-has');
  await use('lid-down', [180, 380, 90], null, 'panel_scanner_lid');
  await use('panel', [-145, 372, 140]);
  await use('panel-home', [-144.7, 354.7, 166.5], 'key {"key":"home"');
  // The status line at the foot of the real screen: a touch there opens nothing.
  await press(await at([-112, 360, 158]));
  await wait(2500);
  await shoot('panel-touched');
  await press(await at([-161, 354.7, 166.5]));
  await wait(1500);
  check('between two keys one stays at the panel', await view() === 'panel');
  await leavePanel();
  // Sheet by sheet: the printer hears of it when the bin is empty.
  const papers = () => page.evaluate(() => { const { loose } = window.__museumHall.printers.rig; return ['bin', 'pile'].map((pile) => loose.shapesOf(pile).length); });
  const pull = async (name) => { const from = await at([-28, 266, 235]); await drag(from, [from[0] + 25, from[1] + height * 0.16], name); await wait(1800); await shoot(`${name}-lies`); };
  const asked = calls.length;
  await pull('first-sheet');
  check(`one sheet on the table, one in the bin: ${await papers()}`, String(await papers()) === '1,1' && calls.length === asked);
  await pull('second-sheet');
  check(`both on the table: ${await papers()}, ${calls.slice(asked).join()}`, String(await papers()) === '0,2' && calls.slice(asked).some((call) => call.startsWith('take')));
  await press(await at([-70, 4, 420]));
  await wait(1500);
  const held = () => page.evaluate(() => { const { held: { open, at: on, side } } = window.__museumHall.printers.rig; return `${open} ${on} ${side}`; });
  check(`the pile is in the hands: ${await held()}`, await held() === 'true 0 0');
  await shoot('in-hand');
  const swipe = (by, name) => drag([width / 2 - by * 60, height * 0.62], [width / 2 + by * 90, height * 0.58], name);
  await swipe(-1, 'leaf-aside');
  await wait(1200);
  check(`the next sheet: ${await held()}`, await held() === 'true 1 0');
  await shoot('leaf-next');
  await swipe(1, 'leaf-back');
  await wait(1200);
  check(`the first one again: ${await held()}`, await held() === 'true 0 0');
  await press([width / 2, height / 2]);
  await wait(300);
  await shoot('sheet-turning');
  await wait(1200);
  await shoot('sheet-turned');
  await page.keyboard.press('ArrowRight');
  await wait(1200);
  await shoot('sheet-next');
  await page.keyboard.press('Escape');
  await wait(350);
  await shoot('falling-back');
  await wait(1800);
  await shoot('pile');
  check(`they lie on the table again: ${await papers()}`, String(await papers()) === '0,2');
  await writeAndScan();
  if (!touch) {
    await page.mouse.move(width * 0.5, height * 0.6);
    await page.mouse.down();
    await page.mouse.move(width * 0.5 + 340, height * 0.6, { steps: 12 });
    await page.mouse.up();
    await wait(1200);
    await shoot('back');
    await use('cord', [-168, 312, -230], 'phone');
    await use('rear-door', [0, 200, -236], 'door {"name":"rear","open":true');
  }
  if (touch) await press([12, height - 12]);
  else await page.keyboard.press('Escape');
  await wait(1800);
  check('got up', !(await seated()));
  await shoot('up-again');
}

const pocketed = () => page.evaluate(() => [...document.querySelectorAll('.museum-carried')].map((one) => (one.classList.contains('is-away') ? 'away' : 'here')).join());
const middleOf = async (selector) => { const { x, y, width: w, height: h } = await page.locator(selector).first().boundingBox(); return [x + w / 2, y + h / 2]; };
/** How many strokes the browser keeps for each sheet one carries. */
const keptStrokes = () => page.evaluate(() => new Promise((resolve) => {
  const request = indexedDB.open('museum-pocket', 1);
  request.onsuccess = () => {
    const all = request.result.transaction('states').objectStore('states').getAll();
    all.onsuccess = () => { request.result.close(); resolve(JSON.stringify(all.result.map(({ marks }) => marks.map(([front]) => front.length)))); };
  };
  request.onerror = () => resolve('no store');
}));
/** Writes a line on the first sheets of what one carries. */
const writeOnCarried = async (count, name) => {
  await press(await middleOf('.museum-carried'));
  await wait(1800);
  const under = await page.evaluate(() => window.__museumHall.printers.rig.held.under);
  const marker = under ? [0, -189] : [155, 0];
  for (let sheet = 0; sheet < count; sheet += 1) {
    if (sheet) { await page.keyboard.press('ArrowRight'); await wait(1200); }
    await press(await onSheet(...marker));
    await wait(600);
    await drag(await onSheet(-70, -40 + 20 * sheet), await onSheet(70, 60 + 20 * sheet));
    await wait(500);
    await shoot(`${name}-${sheet + 1}`);
    if (await penInHand()) await press(await onSheet(...marker));
    await wait(400);
  }
};
/** Takes another machine's printout along, writes on it, and has the office printer scan it. */
const carryAcross = async () => {
  await go('acpu128');
  await page.waitForFunction(() => window.__museumHall.places.some((place) => place?.machines.some(({ id, paper }) => id === 'acpu128' && paper)), null, { timeout: 20000 }).catch(() => console.log('FAIL no paper'));
  const paper = await page.evaluate(() => {
    const hall = window.__museumHall;
    const { paper: { target } } = hall.places.flatMap((place) => place?.machines ?? []).find(({ id }) => id === 'acpu128');
    const middle = target.getWorldPosition(hall.camera.position.clone());
    const { x, y, z } = hall.camera.position;
    hall.visitor.yaw = Math.atan2(x - middle.x, z - middle.z);
    hall.visitor.pitch = Math.atan2(middle.y - y, Math.hypot(middle.x - x, middle.z - z));
    hall.redraw();
    return true;
  });
  await wait(1200);
  check('the listing lies there', paper);
  await shoot('listing');
  await press([width / 2, height / 2]);
  await wait(1500);
  await shoot('listing-in-hand');
  await press(await middleOf('.museum-take'));
  await wait(1200);
  check(`it is taken along: ${await pocketed()}`, await pocketed() === 'here');
  await shoot('listing-along');
  await press(await middleOf('.museum-carried'));
  await wait(1500);
  await shoot('read-on-the-way');
  await page.keyboard.press('Escape');
  await wait(800);
  await go('hpm477');
  await wait(2000);
  await sit();
  await wait(2500);
  check(`and still there in the printer's room: ${await pocketed()}`, await pocketed() === 'here');
  await writeOnCarried(2, 'listing-written');
  await press(await middleOf('.museum-take:not(.is-leave)'));
  await wait(1500);
  check(`written on, it is still carried: ${await pocketed()}, ${await keptStrokes()}`, await pocketed() === 'here' && await keptStrokes() === '[[1,1]]');
  await page.reload();
  await page.waitForFunction(() => window.__museumHall?.places[0], null, { timeout: 60000 });
  await wait(2000);
  check(`and after the page was loaded anew: ${await pocketed()}, ${await keptStrokes()}`, await pocketed() === 'here' && await keptStrokes() === '[[1,1]]');
  await shoot('loaded-anew');
  await go('hpm477');
  await wait(2000);
  await sit();
  await wait(2500);
  await press(await middleOf('.museum-carried'));
  await wait(1800);
  await shoot('read-after-loading');
  await press(await middleOf('.museum-take.is-leave'));
  await wait(1200);
  const gone = await pocketed();
  await shoot('left-behind');
  await press(await middleOf('.museum-pill button'));
  await wait(1200);
  check(`left behind by mistake and taken back: ${await pocketed()}, ${await keptStrokes()}`, gone === '' && await pocketed() === 'here' && await keptStrokes() === '[[1,1]]');
  await use('lid-up-for-listing', [180, 380, 90]);
  await drag(await middleOf('.museum-carried'), await at([40, 354, -20]), 'listing-to-the-glass');
  await wait(1200);
  check(`two sheets are not for the glass: ${await page.locator('.museum-pill').allTextContents()}`, pictures.length === 0);
  await shoot('listing-not-on-glass');
  await use('lid-down-for-listing', [180, 380, 90], null, 'panel_scanner_lid');
  await drag(await middleOf('.museum-carried'), await at([30, 412, -60]), 'listing-to-the-feeder');
  await wait(6000);
  check(`both sheets are in the feeder: ${JSON.stringify(pictures)}, ${await pocketed()}`, pictures.length === 2 && pictures.every(({ on, size }) => on === 'feeder' && size === 1240 * 1754 * 3) && await pocketed() === 'away');
  check('the line is where it was drawn', pictures[0]?.inked);
  await shoot('listing-in-the-feeder');
  await writeOnCarried(1, 'written-in-the-feeder');
  await press(await middleOf('.museum-take:not(.is-leave)'));
  await wait(1500);
  check(`written on since, it can go there again: ${await pocketed()}`, await pocketed() === 'here');
  await drag(await middleOf('.museum-carried'), await at([30, 412, -60]), 'listing-again');
  await wait(6000);
  check(`in place of what lay there: ${unit.scanner.feeder.sheets}, ${pictures.length}, ${await pocketed()}`, unit.scanner.feeder.sheets === 2 && pictures.length === 4 && await pocketed() === 'away');
  await use('listing-out', [30, 400, 20], 'feeder {"sheets":0}');
  await wait(3500);
  check(`one has it in hand again: ${await pocketed()}`, await pocketed() === 'here');
  await press(await middleOf('.museum-carried'));
  await wait(1500);
  await press(await middleOf('.museum-take.is-leave'));
  await wait(1200);
  check('and it is left behind', await pocketed() === '');
  if (touch) await press([12, height - 12]);
  else await page.keyboard.press('Escape');
  await wait(1800);
};
if (process.env.ONLY !== 'guest') await carryAcross();
if (process.env.ONLY === 'carry') { await browser.close(); process.exit(); }

await go(FROM);
await sit();
check(`at ${FROM}`, await seated());
await wait(4000);
tray = [...tray, { serial: 9, run: 1, sheet: 9, image: 'p000009-cmyk.png', ...own }];
jobs = [{ key: '2026-12-23T08:00:00#7', state: 'done', proto: 'raw', sides: 1, pages: 1, opened: null }];
await wait(5500);
await shoot('printed');
check('a printer came', await page.evaluate(() => window.__museumHall.printers.beside) === FROM);
await press([12, height - 12]);
await wait(1800);
if (await seated()) { await page.evaluate(() => window.__museumHall.visitor.at); await page.keyboard.down('Escape'); await wait(900); await page.keyboard.up('Escape'); await wait(1500); }
await page.evaluate(() => {
  const hall = window.__museumHall;
  const { at: [x, z] } = hall.printers.guest;
  const [vx, vz] = hall.visitor.at;
  hall.visitor.yaw = Math.atan2(vx - x, vz - z);
  hall.visitor.pitch = -0.45;
  hall.redraw();
});
await wait(3500);
await shoot('guest');
await sit();
check('at the printer that came', await seated());
await wait(1500);
await shoot('guest-whole');
await use('guest-panel', [-145, 372, 140]);
await leavePanel();
// A copy is made at the printer: no machine sent it.
const inBin = () => page.evaluate(() => window.__museumHall.printers.rig.loose.shapesOf('bin').length);
const copy = { serial: 10, run: 1, image: 'p000010-cmyk.png', source: 'copy', job: 8 };
const before = tray;
/** Its sheet as an object of its own: another one would slide out once more. */
const lying = () => page.evaluate(() => {
  const { items } = window.__museumHall.printers.rig.loose;
  const item = items.get('p10');
  if (item) window.__copy ??= item;
  return item !== undefined && item === window.__copy;
});
tray = [...before, { ...copy, state: 'unknown' }];
await wait(2500);
const came = [await lying()];
[tray, inside] = [before, [{ ...copy, sheet: 10, state: 'in-printer' }]];
await wait(2500);
came.push(await lying());
[tray, inside] = [[...before, { ...copy, sheet: 10, state: 'delivered' }], []];
await wait(3000);
came.push(await lying());
check(`it comes out once, as soon as it has a picture: ${came}`, came.every(Boolean));
await shoot('guest-copy');
check(`the copy lies in its bin, with what was printed: ${await inBin()}`, await inBin() === 2);
const asked = calls.length;
await use('guest-bin', [-28, 278, 140]);
check('it asked nothing of the real bin', !calls.slice(asked).some((call) => call.startsWith('take')));
await page.keyboard.press('Escape');
await wait(1000);
await shoot('guest-pile');
await press(await at([235, 60, 505]));
await wait(2500);
check('sent away by its sign', await page.evaluate(() => window.__museumHall.printers.beside) === null);
await shoot('guest-gone');
await browser.close();
