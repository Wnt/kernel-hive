// Write layout.json: where every machine stands in each of the three halls.
//   cd spa && node ../blender/halls/make_layout.mjs <exhibits.json> <out-dir>
// Hall A is the plan the SPA already has; B and C are laid out here. The
// Blender builder and the viewer both read the result, so they cannot disagree.
import { execFileSync } from 'node:child_process';
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';

const root = path.resolve(import.meta.dirname, '../..');
const out = path.resolve(process.argv[3]);
const ts = createRequire(path.join(root, 'spa/'))('typescript');

// plan.ts and walk.ts are pure geometry: strip their types and use them as is.
const lib = path.join(out, 'plan');
fs.mkdirSync(lib, { recursive: true });
for (const [from, name] of [
  ['museum/plan', 'plan'], ['museum/walk', 'walk'], ['museum/highlights', 'highlights'],
  ['scene/exhibitVariation', 'exhibitVariation'],
]) {
  const source = fs.readFileSync(path.join(root, `spa/src/${from}.ts`), 'utf8');
  const { outputText } = ts.transpileModule(source, {
    compilerOptions: { module: 'ESNext', target: 'ES2022' },
  });
  fs.writeFileSync(path.join(lib, `${name}.js`), outputText
    .replace(/from '(?:\.\.?\/)+(?:scene\/)?(\w+)'/g, "from './$1.js'"));
}
fs.writeFileSync(path.join(lib, 'package.json'), '{"type":"module"}');
const { planMuseum } = await import(path.join(lib, 'plan.js'));
const { HIGHLIGHT_IDS } = await import(path.join(lib, 'highlights.js'));

const manifest = JSON.parse(execFileSync('python3',
  ['scripts/stations-registry.py', 'emit', 'gallery-manifest.json'],
  { cwd: root, maxBuffer: 1 << 28 }).toString());
// Only what the gallery really showed: the export has one group per exhibit.
const shown = new Set(JSON.parse(fs.readFileSync(process.argv[2])).E.map(({ key }) => key));
const entries = manifest.entries.filter(({ id }) => shown.has(id))
  .map(({ id, displayName, era_year, order }) => ({ id, displayName, era_year, order }));
const museum = planMuseum(entries, HIGHLIGHT_IDS);

const round = (value) => +value.toFixed(4);
const spot = (stop, pos, rotY, extra = {}) => ({
  key: stop.key, id: stop.entry.id, name: stop.entry.displayName, year: stop.entry.era_year,
  room: stop.roomIndex, pos: pos.map(round), rotY: round(rotY), ...extra,
});

// --- B: one ramp winding up a round tower -----------------------------------
const spiral = {
  desk: 9.55, wall: 10.35, inner: 6.5, rise: 3.7, start: 0, machines: [], eras: [],
};
{
  const step = 1.42 / spiral.desk;
  let angle = 0.32;
  museum.rooms.forEach((room, era) => {
    spiral.eras.push({ label: room.label, angle: round(angle + 0.05), room: era });
    angle += 0.27;
    for (const stop of room.stations) {
      const y = angle / (Math.PI * 2) * spiral.rise;
      // Clockwise seen from above; every machine faces the middle of the tower.
      const pos = [Math.sin(angle) * spiral.desk, y, -Math.cos(angle) * spiral.desk];
      spiral.machines.push(spot(stop, pos, -angle, { angle: round(angle) }));
      angle += step;
    }
  });
  spiral.end = round(angle + 0.1);
}

// --- C: a doll's house, three floors by three rooms, front wall removed -----
const house = { w: 7.7, h: 3.7, d: 4.9, wall: 0.16, slab: 0.26, machines: [], rooms: [] };
museum.rooms.forEach((room, index) => {
  const cell = index + 1; // cell 0, bottom left, is the entrance hall
  const column = cell % 3;
  const floor = Math.floor(cell / 3);
  const x = (column - 1) * (house.w + house.wall);
  const y = floor * (house.h + house.slab);
  house.rooms.push({ index, label: room.label, x: round(x), y: round(y), rows: [] });
  const total = room.stations.length;
  const rows = total <= 8 ? 2 : 3;
  let next = 0;
  for (let row = 0; row < rows; row += 1) {
    const count = Math.ceil((total - next) / (rows - row));
    const z = -1.0 - (rows === 2 ? row * 1.6 : row * 1.45); // front row first
    const lift = row * 0.5;
    house.rooms[index].rows.push({ z: round(z), lift, count });
    for (let i = 0; i < count; i += 1) {
      const pitch = Math.min(1.45, (house.w - 0.5) / count);
      const mx = x + (i - (count - 1) / 2) * pitch;
      house.machines.push(spot(room.stations[next + i], [mx, y + lift, z], 0, { row }));
    }
    next += count;
  }
});

fs.writeFileSync(path.join(out, 'layout.json'), JSON.stringify({
  entries, highlightIds: HIGHLIGHT_IDS,
  museum: {
    length: museum.length,
    rooms: museum.rooms.map(({ index, label, side, depth, origin, rotY, islandLength, stations, free }) => ({
      index, label, side, depth, origin, rotY, islandLength,
      desks: [...stations.map((s) => ({ local: s.local, rotY: s.localRotY, line: s.line, key: s.key })),
        ...free.map((s) => ({ local: s.local, rotY: s.localRotY, line: s.line, key: null }))],
    })),
    machines: museum.stops.map((stop) => spot(stop, stop.world, stop.rotY)),
  },
  spiral,
  house,
}));
console.log(entries.length, 'machines; spiral turns', (spiral.end / 2 / Math.PI).toFixed(2));
