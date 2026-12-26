// Finds where on each machine's desk its paper guide can lie.
//
//     node blender/halls/manual-spots.mjs <site> [check]
//
// site is a hall release: tour.json, room*.json and the exact models in hq/. It looks at every
// machine from above, and lays the guide where the sheet is flat on the desk, whole on it,
// clear of the machine, its mouse mat and its card, where the visitor who stands before the
// machine sees all of it, as near as can be to the right hand. Writes
// spa/src/museum/manualSpots.json: for each place in the hall [x, height, z, turn] in the
// machine's own frame, metres and radians. A machine with no desk gets `stand: true`: a small
// stand of its own on the floor. Run it again when a machine's model or a table changes shape.
// check writes nothing and says FAIL for a guide that hangs over an edge, overlaps something of the
// machine, or cannot be seen. GUIDES="star perq" looks at those alone.
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { gunzipSync } from 'node:zlib';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const THREE = join(ROOT, 'spa/node_modules/three');
const load = (path) => import(pathToFileURL(join(THREE, path)).href);
const { Matrix4, Mesh, Vector3 } = await load('build/three.module.js');
const { GLTFLoader } = await load('examples/jsm/loaders/GLTFLoader.js');
const { MeshoptDecoder } = await load('examples/jsm/libs/meshopt_decoder.module.js');

const DESK = 0.72; // the height a machine's own frame has its table at
const SHEET = [0.148, 0.21];
const AROUND = 0.015; // free on each side of it, where it lies on something of the machine's
const BESIDE = 0.035; // and on the table, between it and the machine: the lower sheets stick out
const CELL = 0.01;
const FLAT = 0.005;
const EDGE = 0.025; // free between it and the edge of a table
const STAND = 0.92;
const CARD = [0.26, 0.24];
const EYE = 1.6; // as high as the visitor's eyes
/** A machine whose table is full: how high the flat part of it is that takes a paper, a drawing tablet here. */
const ONTO = { perq: 0.05 };
/** Half the width a visitor with a wide screen sees of what is a metre away, with a little to spare. */
const VIEW = 0.61;
/** And how far to the left, for each metre away, a phone held upright shows, turned as it is for the card. */
const PHONE = 0.48;
/** Where leads go through the table. */
const HOLES = JSON.parse(readFileSync(join(ROOT, 'blender/halls/loose-ends.json')));

const site = process.argv[2];
const read = (name) => {
  const path = join(site, name);
  return existsSync(path) ? readFileSync(path) : gunzipSync(readFileSync(`${path}.gz`));
};
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);

/** A model without its pictures, which need a browser. */
async function shape(name) {
  const raw = read(`hq/${name}.near.glb`);
  const long = raw.readUInt32LE(12);
  const about = JSON.parse(raw.subarray(20, 20 + long).toString());
  for (const mesh of about.meshes) for (const part of mesh.primitives) delete part.material;
  for (const key of ['materials', 'textures', 'images', 'samplers']) delete about[key];
  for (const key of ['extensionsUsed', 'extensionsRequired']) {
    if (about[key]) about[key] = about[key].filter((one) => !/texture|materials/i.test(one));
  }
  let text = Buffer.from(JSON.stringify(about));
  text = Buffer.concat([text, Buffer.alloc((4 - (text.length % 4)) % 4, ' ')]);
  const rest = raw.subarray(20 + long);
  const head = Buffer.from(raw.subarray(0, 20));
  head.writeUInt32LE(20 + text.length + rest.length, 8);
  head.writeUInt32LE(text.length, 12);
  const glb = Buffer.concat([head, text, rest]);
  return (await loader.parseAsync(glb.buffer.slice(glb.byteOffset, glb.byteOffset + glb.length), '')).scene;
}

/** What one sees from above: the greatest height in each cell. */
class Above {
  constructor([x0, x1], [z0, z1]) {
    Object.assign(this, { x0, z0, w: Math.ceil((x1 - x0) / CELL) + 1, h: Math.ceil((z1 - z0) / CELL) + 1 });
    this.high = new Float32Array(this.w * this.h).fill(-Infinity);
    /** Cells of the table itself, and those that something of the machine is over. */
    this.table = new Uint8Array(this.w * this.h);
    this.taken = new Uint8Array(this.w * this.h);
  }

  cell(x, z) {
    const [i, j] = [Math.round((x - this.x0) / CELL), Math.round((z - this.z0) / CELL)];
    return i >= 0 && j >= 0 && i < this.w && j < this.h ? j * this.w + i : -1;
  }

  raise(x, y, z) {
    const k = this.cell(x, z);
    if (k < 0) return;
    this.high[k] = Math.max(this.high[k], y);
    if (y > -0.002) this.taken[k] = 1;
  }

  lay(x, y, z) {
    const k = this.cell(x, z);
    if (k >= 0 && Math.abs(y) < 0.002) this.table[k] = 1;
  }

  at(x, z) {
    const k = this.cell(x, z);
    return k < 0 ? -Infinity : this.high[k];
  }

  triangle(a, b, c, put = this.raise) {
    const steps = Math.ceil(Math.max(
      Math.hypot(b.x - a.x, b.z - a.z), Math.hypot(c.x - a.x, c.z - a.z), Math.hypot(c.x - b.x, c.z - b.z),
    ) / (CELL * 0.6)) || 1;
    for (let i = 0; i <= steps; i += 1) {
      for (let j = 0; j <= steps - i; j += 1) {
        const [u, v] = [i / steps, j / steps];
        const w = 1 - u - v;
        put.call(this, a.x * w + b.x * u + c.x * v, a.y * w + b.y * u + c.y * v, a.z * w + b.z * u + c.z * v);
      }
    }
  }
}

// Where a lead that the room itself has runs over the table of one: kaari.py's SHARES.
const LEADS = { palmpc: [[0.55, 0.088], [0.515, 0.107], [0.47, 0.108], [0.435, 0.085], [0.42, 0.04], [0.415, -0.04], [0.41, -0.13], [0.385, -0.23], [0.32, -0.31]] };

/** The level faces of a room's own furniture that may be a table, in the room's metres. */
function tabletops(raw, { meshes }) {
  const faces = [];
  const buffer = raw.buffer.slice(raw.byteOffset, raw.byteOffset + raw.length);
  for (const { position: { offset, low, step }, vertices, index, indices } of meshes) {
    const packed = new Uint16Array(buffer, offset, vertices * 3);
    const order = new (vertices > 65535 ? Uint32Array : Uint16Array)(buffer, index, indices);
    const point = (i) => new Vector3(...[0, 1, 2].map((k) => low[k] + packed[i * 3 + k] * step[k]));
    const y = (i) => low[1] + packed[order[i] * 3 + 1] * step[1];
    for (let i = 0; i < indices; i += 3) {
      if (y(i) > 0.6 && y(i) < 1.2 && Math.abs(y(i) - y(i + 1)) < 0.002 && Math.abs(y(i) - y(i + 2)) < 0.002) faces.push([point(order[i]), point(order[i + 1]), point(order[i + 2])]);
    }
  }
  return faces;
}

/** `others`: the models that share the table, each with its place; `papers`: where guides lie on it already; `leads`: points along a lead. */
async function lookAt({ hq, with: joined = [] }, floor, others = [], papers = [], leads = []) {
  const whole = await shape(hq);
  for (const { model, pos, rotY } of joined) {
    const other = await shape(model);
    other.position.set(...pos);
    other.rotation.y = rotY;
    whole.add(other);
  }
  for (const { model, place } of others) {
    const other = await shape(model);
    other.applyMatrix4(place);
    whole.add(other);
  }
  whole.updateMatrixWorld(true);
  const triangles = [];
  whole.traverse((part) => {
    if (!(part instanceof Mesh)) return;
    const { position } = part.geometry.attributes;
    const points = Array.from({ length: position.count }, (_, i) => new Vector3().fromBufferAttribute(position, i).applyMatrix4(part.matrixWorld));
    const index = part.geometry.index?.array ?? points.keys();
    const order = [...index];
    for (let i = 0; i < order.length; i += 3) triangles.push([points[order[i]], points[order[i + 1]], points[order[i + 2]]]);
  });
  const range = (axis) => triangles.flat().reduce(([low, high], p) => [Math.min(low, p[axis]), Math.max(high, p[axis])], [Infinity, -Infinity]);
  const [xs, zs] = [range('x'), range('z')];
  const above = floor ? new Above(xs, zs) : new Above([-0.85, 0.85], [-0.55, 0.55]);
  for (const one of triangles) above.triangle(...one);
  const block = ([x0, x1], [z0, z1]) => {
    for (let x = x0; x <= x1; x += CELL / 2) for (let z = z0; z <= z1; z += CELL / 2) above.raise(x, 1, z);
  };
  for (const [x, z] of HOLES[hq] ?? []) block([x - 0.035, x + 0.035], [z - 0.035, z + 0.035]);
  for (const [x, , z] of papers) block([x - 0.08, x + 0.08], [z - 0.11, z + 0.11]);
  for (const [x, , z] of leads) block([x - 0.03, x + 0.03], [z - 0.03, z + 0.03]);
  return { above, xs: floor ? xs : [-0.85, 0.85], zs: floor ? zs : [-0.55, 0.55] };
}

/** Where the card stands, as large as the page draws it. */
function cardOf(raw, { offset, vertices }, scale) {
  const at = [0, 1, 2].map((k) => Array.from({ length: vertices }, (_, i) => raw.readInt16LE(offset + i * 8 + k * 2) / scale));
  const [low, high] = [at.map((all) => Math.min(...all)), at.map((all) => Math.max(...all))];
  return { x: (low[0] + high[0]) / 2, y: low[1], z: (low[2] + high[2]) / 2 };
}

const sheets = new Map();
/** Points all over a sheet turned so, from its middle, with `more` free on each side. */
function sheetOf(turn, more) {
  const name = `${turn} ${more}`;
  if (!sheets.has(name)) {
    const [c, s] = [Math.cos(turn), Math.sin(turn)];
    const [wide, high] = SHEET.map((size) => size / 2 + more);
    const steps = (half, n) => Array.from({ length: 2 * n + 1 }, (_, i) => (half * (i - n)) / n);
    sheets.set(name, steps(wide, 10).flatMap((u) => steps(high, 14).map((v) => [u * c + v * s, v * c - u * s])));
  }
  return sheets.get(name);
}

/** The height a sheet lies flat at, on the free table or on any part of the machine; or null. */
function lies(above, onto, x, z, turn) {
  if (!onto) {
    for (const [a, b] of sheetOf(turn, EDGE)) if (!above.table[above.cell(x + a, z + b)]) return null;
    for (const [a, b] of sheetOf(turn, BESIDE)) if (above.taken[above.cell(x + a, z + b)]) return null;
    return 0;
  }
  let [low, top] = [Infinity, -Infinity];
  for (const [a, b] of sheetOf(turn, AROUND)) {
    const y = above.at(x + a, z + b);
    [low, top] = [Math.min(low, y), Math.max(top, y)];
    if (top - low > FLAT) return null;
  }
  return top;
}

/** The share of a sheet that neither the machine nor its card hides from the visitor. */
function inSight(above, card, eye, x, y, z, turn) {
  let [free, all] = [0, 0];
  for (const [a, b] of sheetOf(turn, 0)) {
    const from = new Vector3(x + a, y + 0.004, z + b);
    const steps = Math.ceil(from.distanceTo(eye) / CELL);
    // The card stands on end: what looks past it below its top, it hides.
    const t = card ? (card.z - from.z) / (eye.z - from.z) : 0;
    const past = t > 0 && t < 1 && from.clone().lerp(eye, t);
    let clear = !(past && Math.abs(past.x - card.x) < CARD[0] / 2 && past.y < CARD[1]);
    for (let i = 2; clear && i < steps; i += 1) {
      const p = from.clone().lerp(eye, i / steps);
      clear = above.at(p.x, p.z) < p.y;
    }
    [free, all] = [free + clear, all + 1];
  }
  return free / all;
}

const round = (value) => Math.round(value * 1000) / 1000;

function best({ above, xs, zs }, onto, card, eye) {
  const found = [];
  for (const turn of [-0.14, 0, 0.14, Math.PI / 2 - 0.1]) {
    for (let x = xs[0]; x <= xs[1]; x += 0.02) {
      for (let z = zs[0]; z <= zs[1]; z += 0.02) {
        // Neither before the card, where it would hide its words, nor behind it.
        if (card && Math.abs(x - card.x) < 0.2 && z > card.z - 0.6 && z < card.z + 0.3) continue;
        const y = lies(above, onto, x, z, turn);
        if (y === null || (onto && (y < onto[0] || y > onto[1]))) continue;
        if (sheetOf(turn, 0).some(([a, b]) => Math.abs(x + a - eye.x) > VIEW * (eye.z - z - b))) continue;
        const cut = card && sheetOf(turn, 0).some(([a, b]) => eye.x - x - a > PHONE * (eye.z - z - b));
        const cost = (zs[1] - z) + 0.4 * Math.abs(x - 0.35) + (x < 0 ? 0.08 : 0) + (turn > 1 ? 0.3 : 0) + (turn ? 0 : 0.01) + (cut ? 0.4 : 0);
        found.push({ cost, spot: [x, y + DESK, z, turn], y });
      }
    }
  }
  found.sort((a, b) => a.cost - b.cost);
  const seen = (most) => found.find(({ y, spot }) => inSight(above, card, eye, spot[0], y, spot[2], spot[3]) > most);
  return (seen(0.97) ?? seen(0.85))?.spot.map(round) ?? null;
}

const guides = new Set((process.env.GUIDES?.split(' ') ?? readdirSync(join(ROOT, 'spa/src/museum/manuals')).map((name) => name.replace('.json', ''))));
const checking = process.argv[3] === 'check';
const file = join(ROOT, 'spa/src/museum/manualSpots.json');
const now = JSON.parse(readFileSync(file));
const spots = {};
const looks = new Map();
for (const part of JSON.parse(read('tour.json')).parts) {
  const spec = JSON.parse(read(`${part.file}.json`));
  const raw = read(`${part.file}.bin`);
  const tops = tabletops(raw, spec);
  for (const [i, baked] of spec.machines.entries()) {
    const about = part.machines[i];
    if (!guides.has(about.id) || !about.hq) continue;
    const floor = baked.floor ?? false;
    const inwards = new Matrix4().fromArray(baked.matrix).invert();
    const own = (v) => {
      v.applyMatrix4(inwards);
      v.y -= DESK;
      return v;
    };
    const table = floor ? [] : tops.map((face) => face.map((v) => own(v.clone()))).filter((face) => face.some(({ x, z }) => Math.abs(x) < 2 && Math.abs(z) < 2));
    const { stand } = part.walk.stops.find(({ key }) => key === about.key);
    const eye = own(new Vector3(stand[0], EYE, stand[1]));
    const card = baked.card ? cardOf(raw, baked.card, spec.scale) : null;
    const near = spec.machines.flatMap((other, k) => {
      const place = inwards.clone().multiply(new Matrix4().fromArray(other.matrix));
      return k === i || floor || other.floor || !part.machines[k].hq || new Vector3().setFromMatrixPosition(place).length() > 0.7
        ? [] : [{ model: part.machines[k].hq, place, at: (checking ? now : spots)[`${part.file}/${part.machines[k].key}`]?.at }];
    });
    const leads = (LEADS[about.id] ?? []).map(([x, z]) => [x, 0, z]);
    const papers = near.filter(({ at }) => at).map(({ at, place }) => new Vector3(at[0], 0, at[2]).applyMatrix4(place).toArray());
    const name = JSON.stringify([about.hq, about.with, floor, near.length && about.key]);
    if (!looks.has(name)) looks.set(name, await lookAt(about, floor, near, papers, leads));
    const view = looks.get(name);
    view.above.table.fill(0);
    for (const one of table) view.above.triangle(...one, view.above.lay);
    const onto = floor ? [0.55, 0.95] : ONTO[about.id] && [0.002, ONTO[about.id]];
    if (checking) {
      const { at: [x, y, z, turn], stand: alone } = now[`${part.file}/${about.key}`];
      const flat = alone || lies(view.above, onto, x, z, turn);
      const sight = inSight(view.above, card, eye, x, y - DESK, z, turn);
      const right = flat !== null && (alone || Math.abs(flat + DESK - y) < 0.002) && sight > 0.8;
      if (!right) process.exitCode = 1;
      console.log(right ? 'ok  ' : 'FAIL', `${part.file}/${about.key}`, flat === null ? 'does not lie flat on the free table' : `${Math.round(sight * 100)} % in sight`);
      continue;
    }
    const spot = best(view, onto, card, eye);
    const key = `${part.file}/${about.key}`;
    // The card's own stand is beside it on the floor; the guide's goes before that, nearer the machine.
    if (spot) spots[key] = { at: spot };
    else if (card && floor) spots[key] = { at: [round(card.x - 0.02), round(STAND + DESK), round(card.z + 0.34), 0], stand: true };
    console.log(key, floor ? 'floor' : 'table', JSON.stringify(spots[key] ?? null), card && [card.x, card.y, card.z].map((v) => v.toFixed(2)).join(' '));
  }
}
if (!checking) {
  const lines = Object.entries({ ...(process.env.GUIDES ? now : {}), ...spots }).sort(([a], [b]) => a.localeCompare(b)).map(([key, value]) => `  ${JSON.stringify(key)}: ${JSON.stringify(value)}`);
  writeFileSync(file, `{\n${lines.join(',\n')}\n}\n`);
}
