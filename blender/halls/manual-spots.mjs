// Finds where on each machine's desk its paper guide can lie.
//
//     node blender/halls/manual-spots.mjs <site>
//
// site is a hall release: tour.json, room*.json and the exact models in hq/. It looks at every
// machine from above, and lays the guide where the sheet is flat on the desk, clear of the
// machine and its card, as near as can be to the visitor's right hand. Writes
// spa/src/museum/manualSpots.json: for each place in the hall [x, height, z, turn] in the
// machine's own frame, metres and radians. A machine with no desk gets `stand: true`: a small
// stand of its own on the floor. Run it again when a machine's model changes shape.
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { gunzipSync } from 'node:zlib';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const THREE = join(ROOT, 'spa/node_modules/three');
const load = (path) => import(pathToFileURL(join(THREE, path)).href);
const { Mesh, Vector3 } = await load('build/three.module.js');
const { GLTFLoader } = await load('examples/jsm/loaders/GLTFLoader.js');
const { MeshoptDecoder } = await load('examples/jsm/libs/meshopt_decoder.module.js');

const DESK = 0.72; // the height a machine's own frame has its table at
const SHEET = [0.148, 0.21];
const AROUND = 0.015; // free on each side of it
const CELL = 0.01;
const FLAT = 0.005;
const STAND = 0.92;
/** Room kept free for a model that will soon be wider: x from and to, z from and to. */
const KEPT = { armeval: [[-0.205, 0.426], [-0.5, 0.5]] };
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
  }

  raise(x, y, z) {
    const [i, j] = [Math.round((x - this.x0) / CELL), Math.round((z - this.z0) / CELL)];
    if (i >= 0 && j >= 0 && i < this.w && j < this.h) this.high[j * this.w + i] = Math.max(this.high[j * this.w + i], y);
  }

  at(x, z) {
    const [i, j] = [Math.round((x - this.x0) / CELL), Math.round((z - this.z0) / CELL)];
    return i >= 0 && j >= 0 && i < this.w && j < this.h ? this.high[j * this.w + i] : -Infinity;
  }

  triangle(a, b, c) {
    const steps = Math.ceil(Math.max(
      Math.hypot(b.x - a.x, b.z - a.z), Math.hypot(c.x - a.x, c.z - a.z), Math.hypot(c.x - b.x, c.z - b.z),
    ) / (CELL * 0.6)) || 1;
    for (let i = 0; i <= steps; i += 1) {
      for (let j = 0; j <= steps - i; j += 1) {
        const [u, v] = [i / steps, j / steps];
        const w = 1 - u - v;
        this.raise(a.x * w + b.x * u + c.x * v, a.y * w + b.y * u + c.y * v, a.z * w + b.z * u + c.z * v);
      }
    }
  }
}

/** The top of the niche or island a machine stands on, without its rounded corners. */
const onTable = (x, z) => Math.abs(x) < 0.8 && z > -0.5 && z < 0.5 - Math.max(0, Math.abs(x) - 0.5) * 0.65;

async function seen({ id, hq, with: joined = [] }, floor) {
  const whole = await shape(hq);
  for (const { model, pos, rotY } of joined) {
    const other = await shape(model);
    other.position.set(...pos);
    other.rotation.y = rotY;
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
  if (!floor) {
    for (let x = -0.8; x <= 0.8; x += CELL / 2) for (let z = -0.5; z <= 0.5; z += CELL / 2) if (onTable(x, z)) above.raise(x, 0, z);
  }
  const block = ([x0, x1], [z0, z1]) => {
    for (let x = x0; x <= x1; x += CELL / 2) for (let z = z0; z <= z1; z += CELL / 2) above.raise(x, 1, z);
  };
  if (KEPT[id]) block(...KEPT[id]);
  for (const [x, z] of HOLES[hq] ?? []) block([x - 0.035, x + 0.035], [z - 0.035, z + 0.035]);
  return { above, xs: floor ? xs : [-0.8, 0.8], zs: floor ? zs : [-0.5, 0.5] };
}

/** Where the card stands, as large as the page draws it. */
function cardOf(raw, { offset, vertices }, scale) {
  const at = [0, 1, 2].map((k) => Array.from({ length: vertices }, (_, i) => raw.readInt16LE(offset + i * 8 + k * 2) / scale));
  const [low, high] = [at.map((all) => Math.min(...all)), at.map((all) => Math.max(...all))];
  return { x: (low[0] + high[0]) / 2, y: low[1], z: (low[2] + high[2]) / 2 };
}

/** The height a sheet lies flat at, or null. */
function lies(above, x, z, turn) {
  const [c, s] = [Math.cos(turn), Math.sin(turn)];
  const [wide, high] = SHEET.map((size) => size / 2 + AROUND);
  let [low, top] = [Infinity, -Infinity];
  for (let u = -wide; u <= wide + 1e-6; u += wide / 9) {
    for (let v = -high; v <= high + 1e-6; v += high / 12) {
      const y = above.at(x + u * c + v * s, z - u * s + v * c);
      [low, top] = [Math.min(low, y), Math.max(top, y)];
      if (top - low > FLAT) return null;
    }
  }
  return top;
}

const round = (value) => Math.round(value * 1000) / 1000;

function best({ above, xs, zs }, floor, card) {
  let found = null;
  for (const turn of [-0.14, 0, 0.14, Math.PI / 2 - 0.1]) {
    for (let x = xs[0]; x <= xs[1]; x += 0.02) {
      for (let z = zs[0]; z <= zs[1]; z += 0.02) {
        // Neither before the card, where it would hide its words, nor behind it.
        if (card && Math.abs(x - card.x) < 0.2 && z > card.z - 0.34 && z < card.z + 0.3) continue;
        const y = lies(above, x, z, turn);
        if (y === null || (floor ? y < 0.55 || y > 0.95 : y > 0.01)) continue;
        const cost = (zs[1] - z) + 0.4 * Math.abs(x - 0.35) + (x < 0 ? 0.08 : 0) + (turn > 1 ? 0.3 : 0) + (turn ? 0 : 0.01);
        if (!found || cost < found.cost) found = { cost, spot: [x, y + DESK, z, turn] };
      }
    }
  }
  return found?.spot.map(round) ?? null;
}

const guides = new Set((process.env.GUIDES?.split(' ') ?? readdirSync(join(ROOT, 'spa/public/manuals')).map((name) => name.replace('.json', ''))));
const spots = {};
const looks = new Map();
for (const part of JSON.parse(read('tour.json')).parts) {
  const spec = JSON.parse(read(`${part.file}.json`));
  const raw = read(`${part.file}.bin`);
  for (const [i, baked] of spec.machines.entries()) {
    const about = part.machines[i];
    if (!guides.has(about.id) || !about.hq) continue;
    const floor = baked.floor ?? false;
    const name = JSON.stringify([about.hq, about.with, floor, about.id in KEPT]);
    if (!looks.has(name)) looks.set(name, await seen(about, floor));
    const card = baked.card ? cardOf(raw, baked.card, spec.scale) : null;
    const spot = best(looks.get(name), floor, card);
    const key = `${part.file}/${about.key}`;
    // The card's own stand is beside it on the floor; the guide's goes before that, nearer the machine.
    if (spot) spots[key] = { at: spot };
    else if (card && floor) spots[key] = { at: [round(card.x - 0.02), round(STAND + DESK), round(card.z + 0.34), 0], stand: true };
    console.log(key, floor ? 'floor' : 'table', JSON.stringify(spots[key] ?? null), card && [card.x, card.y, card.z].map((v) => v.toFixed(2)).join(' '));
  }
}
const lines = Object.entries(spots).sort(([a], [b]) => a.localeCompare(b)).map(([key, value]) => `  ${JSON.stringify(key)}: ${JSON.stringify(value)}`);
writeFileSync(join(ROOT, 'spa/src/museum/manualSpots.json'), `{\n${lines.join(',\n')}\n}\n`);
