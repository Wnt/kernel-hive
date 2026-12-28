// Where a visitor of the hall can stand, from the shapes that are there: walls, tables and machines
// as one sees them, not the circles round them that the baked plan has. Writes
// spa/src/museum/hall/floor.json, which spa/src/museum/hall/floor.ts reads.
//
//   node blender/halls/floor.mjs                  from build/hall/<version of release.json>/
//   MAP=<folder> node blender/halls/floor.mjs     also draws a map of each part, as .png
//
// `publish-hall.py pack` runs it; floor.test.ts fails while a room or a model of the release is
// another one than this was made from, and walks through each gap that is listed here.
import { createRequire } from 'node:module';
import { readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { isMainThread, parentPort, Worker, workerData } from 'node:worker_threads';
import { gunzipSync, gzipSync } from 'node:zlib';

const repo = path.resolve(import.meta.dirname, '../..');
const need = createRequire(`${repo}/spa/`);
const { Matrix4, Quaternion, Vector3 } = need('three');
const { MeshoptDecoder } = await import(need.resolve('three/addons/libs/meshopt_decoder.module.js'));
await MeshoptDecoder.ready;

const { version, files } = JSON.parse(readFileSync(`${repo}/spa/src/museum/hall/release.json`));
const hall = `${repo}/build/hall/${version}`;
const target = `${repo}/spa/src/museum/hall/floor.json`;
/** The files a part was made from. */
const used = new Set();
const file = (name) => { used.add(name); return readFileSync(`${hall}/${name}`); };
const packed = (name) => gunzipSync(file(`${name}.gz`));

/** Metres: a cell of the drawing, and of what is written. */
const FINE = 0.025;
const COARSE = 0.1;
/** What lies lower one steps over, what is higher one walks under. */
const [STEP, HEAD] = [0.13, 1.75];
/** Up to here a thing is lower than the visitor's eyes and chest: one can bend over it. */
const LOW = 0.86;
/** Up to here what belongs to a machine on a table stands on the floor beside it; the rest is on the table. */
const UNDER = 0.66;
/** How far the eyes stay from what is as high as they are, and from what is lower. */
const FACE = 0.2;
const KNEE = 0.06;
/** How far one bends over a table or a desk. */
const BEND = 0.25;
/** How far the feet stay from where the floor ends. */
const BRINK = 0.3;
/** Half of the narrowest way there is, so that nobody gets stuck in a slit. */
const SLIT = 0.06;
/** How far off the line of the baked plan, which keeps 0.85 m off the walls, one can get. */
const BEYOND = 2.6;
/** So far round a door of the entrance hall it stays with the baked plan, or one would get out beside it. */
const MOUTH = 1.4;
const DESK = 0.72;

// --- models -------------------------------------------------------------------
const kept = new Map();
/** The corners of a model's faces, three by three, in its own metres. */
function facesOf(name) {
  if (kept.has(name)) return kept.get(name);
  const raw = packed(name);
  const long = raw.readUInt32LE(12);
  const glb = JSON.parse(raw.subarray(20, 20 + long));
  const bin = raw.subarray(28 + long);
  const views = new Map();
  const viewOf = (index) => {
    if (views.has(index)) return views.get(index);
    const view = glb.bufferViews[index];
    const tight = view.extensions?.EXT_meshopt_compression;
    let bytes;
    if (tight) {
      bytes = new Uint8Array(tight.count * tight.byteStride);
      const from = tight.byteOffset ?? 0;
      MeshoptDecoder.decodeGltfBuffer(bytes, tight.count, tight.byteStride, new Uint8Array(bin.subarray(from, from + tight.byteLength)), tight.mode, tight.filter);
    } else bytes = new Uint8Array(bin.subarray(view.byteOffset ?? 0, (view.byteOffset ?? 0) + view.byteLength));
    const made = { bytes, stride: tight?.byteStride ?? view.byteStride };
    views.set(index, made);
    return made;
  };
  const KIND = { 5120: ['getInt8', 1, 127], 5121: ['getUint8', 1, 255], 5122: ['getInt16', 2, 32767], 5123: ['getUint16', 2, 65535], 5125: ['getUint32', 4, 1], 5126: ['getFloat32', 4, 1] };
  const read = (index) => {
    const { bufferView, byteOffset = 0, componentType, count, type, normalized } = glb.accessors[index];
    const [get, size, whole] = KIND[componentType];
    const wide = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[type];
    const { bytes, stride } = viewOf(bufferView);
    const data = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
    const out = new Float64Array(count * wide);
    for (let i = 0; i < count; i += 1) {
      for (let k = 0; k < wide; k += 1) {
        const value = data[get](byteOffset + i * (stride || wide * size) + k * size, true);
        out[i * wide + k] = normalized ? Math.max(-1, value / whole) : value;
      }
    }
    return out;
  };
  const out = [];
  const visit = (index, above) => {
    const node = glb.nodes[index];
    const own = node.matrix ? new Matrix4().fromArray(node.matrix) : new Matrix4().compose(
      new Vector3(...(node.translation ?? [0, 0, 0])), new Quaternion(...(node.rotation ?? [0, 0, 0, 1])), new Vector3(...(node.scale ?? [1, 1, 1])),
    );
    const world = above.clone().multiply(own);
    for (const { attributes, indices, mode = 4 } of node.mesh === undefined ? [] : glb.meshes[node.mesh].primitives) {
      if (mode !== 4) continue;
      const points = read(attributes.POSITION);
      const order = indices === undefined ? Array.from({ length: points.length / 3 }, (_, i) => i) : read(indices);
      const v = new Vector3();
      for (const i of order) {
        v.fromArray(points, i * 3).applyMatrix4(world);
        out.push(v.x, v.y, v.z);
      }
    }
    for (const child of node.children ?? []) visit(child, world);
  };
  for (const root of glb.scenes[glb.scene ?? 0].nodes) visit(root, new Matrix4());
  kept.set(name, out);
  return out;
}

/** The faces of a machine and all that stands with it, in the coordinates of its room. */
function* machineFaces(baked, about, spec, raw) {
  const frame = new Matrix4().fromArray(baked.matrix);
  const moved = (faces, matrix) => {
    const out = new Float64Array(faces.length);
    const v = new Vector3();
    for (let i = 0; i < faces.length; i += 3) v.fromArray(faces, i).applyMatrix4(matrix).toArray(out, i);
    return out;
  };
  if (about.hq) {
    const stand = frame.clone().multiply(new Matrix4().makeTranslation(0, DESK, 0));
    yield moved(facesOf(`hq/${about.hq}.near.glb`), stand);
    for (const { model, pos, rotY } of about.with || []) {
      yield moved(facesOf(`hq/${model}.near.glb`), stand.clone().multiply(new Matrix4().makeRotationY(rotY).setPosition(...pos)));
    }
  }
  for (const one of [about.hq ? null : baked.body, baked.card]) {
    if (!one) continue;
    const points = new Int16Array(raw.buffer, raw.byteOffset + one.offset, one.vertices * 4);
    const order = new Uint16Array(raw.buffer, raw.byteOffset + one.offset + one.vertices * 16, one.triangles * 3);
    yield moved(Array.from(order).flatMap((i) => [0, 1, 2].map((k) => points[i * 4 + k] / spec.scale)), frame);
  }
}

/** The faces of the room's own shapes. */
function* roomFaces(spec, raw) {
  for (const { material, position: { offset, low, step }, vertices, indices, index } of spec.meshes) {
    const points = new Uint16Array(raw.buffer, raw.byteOffset + offset, vertices * 3);
    const Order = vertices > 65535 ? Uint32Array : Uint16Array;
    const order = new Order(raw.buffer, raw.byteOffset + index, indices);
    const out = new Float64Array(indices * 3);
    order.forEach((v, i) => { for (let k = 0; k < 3; k += 1) out[i * 3 + k] = low[k] + points[v * 3 + k] * step[k]; });
    yield [material, out];
  }
}

// --- drawing ------------------------------------------------------------------
class Sheet {
  constructor([x0, x1, z0, z1]) {
    Object.assign(this, { x0, z0, w: Math.ceil((x1 - x0) / FINE) + 1, h: Math.ceil((z1 - z0) / FINE) + 1 });
    this.layers = { tall: this.blank(), low: this.blank(), table: this.blank(), floor: this.blank() };
  }

  blank() { return new Uint8Array(this.w * this.h); }

  /** Marks what a face covers between two heights. */
  draw(faces, layer, from, to) {
    const cells = this.layers[layer];
    for (let t = 0; t < faces.length; t += 9) {
      let shape = [0, 3, 6].map((k) => [faces[t + k], faces[t + k + 1], faces[t + k + 2]]);
      if (shape.every((p) => p[1] < from) || shape.every((p) => p[1] > to)) continue;
      for (const [edge, sign] of [[from, 1], [to, -1]]) {
        const cut = [];
        shape.forEach((a, i) => {
          const b = shape[(i + 1) % shape.length];
          const [da, db] = [(a[1] - edge) * sign, (b[1] - edge) * sign];
          if (da >= 0) cut.push(a);
          if (da * db < 0) cut.push(a.map((v, k) => v + ((b[k] - v) * da) / (da - db)));
        });
        shape = cut;
      }
      if (shape.length) this.fill(shape.map(([x, , z]) => [(x - this.x0) / FINE, (z - this.z0) / FINE]), cells);
    }
  }

  /** The edges of a flat shape, and all cells whose middle is in it. */
  fill(points, cells) {
    const { w, h } = this;
    const mark = (i, j) => { if (i >= 0 && j >= 0 && i < w && j < h) cells[j * w + i] = 1; };
    points.forEach(([ax, az], i) => {
      const [bx, bz] = points[(i + 1) % points.length];
      const steps = Math.ceil(Math.hypot(bx - ax, bz - az) * 2) || 1;
      for (let k = 0; k <= steps; k += 1) mark(Math.round(ax + ((bx - ax) * k) / steps), Math.round(az + ((bz - az) * k) / steps));
    });
    const zs = points.map(([, z]) => z);
    for (let j = Math.max(0, Math.ceil(Math.min(...zs))); j <= Math.min(h - 1, Math.max(...zs)); j += 1) {
      const hits = points.flatMap(([ax, az], i) => {
        const [bx, bz] = points[(i + 1) % points.length];
        return (az > j) === (bz > j) ? [] : [ax + ((j - az) * (bx - ax)) / (bz - az)];
      });
      if (hits.length < 2) continue;
      for (let i = Math.ceil(Math.min(...hits)); i <= Math.max(...hits); i += 1) mark(i, j);
    }
  }
}

/** Metres from each cell to the nearest marked one (Felzenszwalb and Huttenlocher). */
function distances(marked, w, h) {
  const far = Float64Array.from(marked, (on) => (on ? 0 : 1e12));
  const line = (start, step, n) => {
    const f = Float64Array.from({ length: n }, (_, i) => far[start + i * step]);
    const [v, z] = [new Int32Array(n), new Float64Array(n + 1)];
    let k = 0;
    [z[0], z[1]] = [-Infinity, Infinity];
    for (let q = 1; q < n; q += 1) {
      let s;
      do {
        s = (f[q] + q * q - f[v[k]] - v[k] * v[k]) / (2 * q - 2 * v[k]);
      } while (s <= z[k] && (k -= 1) >= 0);
      k += 1;
      v[k] = q;
      z[k] = s;
      z[k + 1] = Infinity;
    }
    for (let q = 0, at = 0; q < n; q += 1) {
      while (z[at + 1] < q) at += 1;
      far[start + q * step] = (q - v[at]) ** 2 + f[v[at]];
    }
  };
  for (let i = 0; i < w; i += 1) line(i, w, h);
  for (let j = 0; j < h; j += 1) line(j * w, 1, w);
  return Float32Array.from(far, (d) => Math.min(99, Math.sqrt(d) * FINE));
}

const inside = (outline, x, z) => outline.reduce((odd, [ax, az], i) => {
  const [bx, bz] = outline[(i + outline.length - 1) % outline.length];
  return (az > z) !== (bz > z) && x < ((bx - ax) * (z - az)) / (bz - az) + ax ? !odd : odd;
}, false);

/** The cells one gets to from the start, going no further than `allowed`. */
function flood(allowed, starts, w) {
  const seen = new Uint8Array(allowed.length);
  const todo = starts.filter((at) => allowed[at]);
  for (const at of todo) seen[at] = 1;
  while (todo.length) {
    const at = todo.pop();
    for (const next of [at - 1, at + 1, at - w, at + w]) if (allowed[next] && !seen[next]) { seen[next] = 1; todo.push(next); }
  }
  return seen;
}

/** One part of the museum: what stands there, and how much room is where. */
function floorOf(part, mouths) {
  const spec = JSON.parse(file(`${part.file}.json`));
  const raw = packed(`${part.file}.bin`);
  const { outline, stops, door } = part.walk;
  const span = (k) => [Math.min(...outline.map((p) => p[k])) - BEYOND, Math.max(...outline.map((p) => p[k])) + BEYOND];
  const sheet = new Sheet([...span(0), ...span(1)]);
  for (const [material, faces] of roomFaces(spec, raw)) {
    sheet.draw(faces, 'floor', -0.03, 0.03);
    if (/^(ground|raised|carpet|sign\d*)$/.test(material)) continue;
    sheet.draw(faces, 'tall', LOW, HEAD);
    sheet.draw(faces, material === 'white' ? 'table' : 'low', STEP, LOW);
  }
  part.machines.forEach((about, i) => {
    for (const faces of machineFaces(spec.machines[i], about, spec, raw)) {
      sheet.draw(faces, 'tall', LOW, HEAD);
      sheet.draw(faces, 'low', STEP, spec.machines[i].floor ? LOW : UNDER);
    }
  });
  const { w, h, x0, z0, layers } = sheet;
  // What one bends over is narrower by that. A thin thing, such as a chair, stays as it is.
  const flat = layers.low.map((on, at) => on | layers.table[at]);
  const over = distances(flat.map((on) => 1 - on), w, h);
  const core = distances(over.map((d) => Number(d > BEND)), w, h);
  const tall = distances(layers.tall, w, h);
  const low = distances(flat.map((on, at) => Number(on && core[at] > BEND + 0.15)), w, h);
  const plan = sheet.blank();
  for (let j = 0; j < h; j += 1) for (let i = 0; i < w; i += 1) plan[j * w + i] = Number(inside(outline, x0 + i * FINE, z0 + j * FINE));
  const off = distances(plan, w, h);
  const brink = distances(layers.floor.map((on) => 1 - on), w, h);
  const starts = stops.map(({ stand: [x, z] }) => Math.round((z - z0) / FINE) * w + Math.round((x - x0) / FINE));
  const reach = (face, knee) => {
    const allowed = plan.map((on, at) => {
      const [i, j] = [at % w, Math.floor(at / w)];
      const [x, z] = [x0 + i * FINE, z0 + j * FINE];
      const doorway = (door && z > door[1] - MOUTH) || mouths.some(([mx, mz]) => Math.hypot(x - mx, z - mz) < MOUTH);
      return Number(i > 0 && j > 0 && i < w - 1 && j < h - 1
        // In a doorway another part's floor goes on.
        && (doorway ? on : brink[at] > BRINK && off[at] < BEYOND - 0.1)
        && tall[at] > face && low[at] > knee && core[at] > 0);
    });
    const wide = distances(distances(allowed.map((on) => 1 - on), w, h).map((d) => Number(d > SLIT)), w, h);
    return flood(allowed.map((on, at) => Number(on && wide[at] <= SLIT)), starts, w);
  };
  const free = reach(FACE, KNEE);
  const [within, without] = [distances(free.map((on) => 1 - on), w, h), distances(free, w, h)];
  const room = within.map((d, at) => (free[at] ? d : -without[at]));
  return { part, sheet, free, room, over: over.map((d) => Math.min(d, BEND)) };
}

// --- the ways between things ----------------------------------------------------
/** Metres between two things that a person fits through, and that nobody would try. */
const [FITS, SHUT] = [0.5, 0.25];

/** The narrowest place between each two things that stand apart: its middle, how wide it is, and a spot on either side. */
function gapsOf({ part, sheet: { w, h, x0, z0, layers }, free }, mouths) {
  const open = distances(free, w, h);
  // Not one behind a wall, nor a door, beyond which another part goes on.
  const onTheWay = (x, z) => open[Math.round((z - z0) / FINE) * w + Math.round((x - x0) / FINE)] < 0.5
    && ![...mouths, ...(part.walk.door ? [part.walk.door] : [])].some(([mx, mz]) => Math.hypot(x - mx, z - mz) < MOUTH);
  const solid = layers.tall.map((on, at) => on | layers.low[at] | layers.table[at]);
  // What stands less than 10 cm apart is one thing.
  const joined = distances(solid, w, h).map((d) => Number(d < 0.05));
  const names = new Int32Array(w * h);
  const sizes = [0];
  for (let at = 0; at < joined.length; at += 1) {
    if (!joined[at] || names[at]) continue;
    const name = sizes.push(0) - 1;
    const todo = [at];
    names[at] = name;
    while (todo.length) {
      const one = todo.pop();
      sizes[name] += 1;
      for (const next of [one - 1, one + 1, one - w, one + w]) if (joined[next] && !names[next]) { names[next] = name; todo.push(next); }
    }
  }
  // Every spot belongs to the thing that it is nearest to.
  const far = distances(joined, w, h);
  const order = [...names.keys()].filter((at) => !names[at] && far[at] < 2).sort((a, b) => far[a] - far[b]);
  const owner = Int32Array.from(names);
  for (const at of order) {
    let best = 9;
    for (const step of [-1, 1, -w, w, -w - 1, -w + 1, w - 1, w + 1]) {
      if (owner[at + step] > 0 && far[at + step] < best) { best = far[at + step]; owner[at] = owner[at + step]; }
    }
  }
  const pairs = new Map();
  for (const at of order) {
    for (const next of [at + 1, at + w]) {
      const [a, b] = [owner[at], owner[next]].sort((one, two) => one - two);
      if (!(a > 0) || !(b > 0) || a === b || sizes[a] < 40 || sizes[b] < 40) continue;
      const wide = far[at] + far[next] + 0.1 + FINE;
      if (wide < (pairs.get(`${a},${b}`)?.wide ?? 3)) pairs.set(`${a},${b}`, { at, wide });
    }
  }
  const metres = (at) => [x0 + (at % w) * FINE, z0 + Math.floor(at / w) * FINE].map((v) => Math.round(v * 1000) / 1000);
  return [...pairs.values()].map(({ at, wide }) => {
    // Across the way lie the two things; a spot on either side is as far along it as one gets in 0.9 m.
    const [i, j] = [at % w, Math.floor(at / w)];
    const seen = new Map([[at, null]]);
    const reach = 0.9 / FINE;
    const near = [at];
    for (let k = 0; k < near.length; k += 1) {
      for (const next of [near[k] - 1, near[k] + 1, near[k] - w, near[k] + w]) {
        if (seen.has(next) || !free[next] || Math.hypot((next % w) - i, Math.floor(next / w) - j) > reach) continue;
        seen.set(next, near[k]);
        near.push(next);
      }
    }
    const edge = near.filter((one) => Math.hypot((one % w) - i, Math.floor(one / w) - j) > reach - 1.5);
    let sides = null;
    for (const a of edge.filter((_, k) => k % 6 === 0)) {
      for (const b of edge) {
        const apart = Math.hypot((a % w) - (b % w), Math.floor(a / w) - Math.floor(b / w)) + 6 * Math.min(0.3, within(a), within(b));
        if (!sides || apart > sides.apart) sides = { a, b, apart };
      }
    }
    function within(one) { return far[one]; }
    return { at: metres(at), wide: Math.round(wide * 100) / 100, sides: sides && free[at] && sides.apart > reach * 1.4 ? [metres(sides.a), metres(sides.b)] : null };
  }).filter(({ at: [x, z], wide }) => wide > SHUT && onTheWay(x, z));
}

// --- what is written --------------------------------------------------------------
/** Every fourth cell, in whole centimetres: 1.2 m off a wall is as good as any more, 0.6 m in it as bad. */
function coarse({ room, over, sheet: { w, h, x0, z0 } }) {
  const every = Math.round(COARSE / FINE);
  const [wide, high] = [Math.floor((w - 1) / every) + 1, Math.floor((h - 1) / every) + 1];
  const cells = new Int8Array(wide * high * 2);
  for (let j = 0; j < high; j += 1) {
    for (let i = 0; i < wide; i += 1) {
      const [at, to] = [j * every * w + i * every, j * wide + i];
      cells[to] = Math.max(-60, Math.min(120, Math.round(room[at] * 100)));
      // How far one bends over something there, for the cells one gets to and those beside them.
      cells[wide * high + to] = room[at] > -0.2 ? Math.round(over[at] * 100) : 0;
    }
  }
  return { x0, z0, w: wide, h: high, cells };
}

const COLOURS = { tall: [150, 20, 30], low: [90, 110, 150], table: [130, 130, 220] };
async function map({ part, free, sheet: { w, h, x0, z0, layers } }, gaps, folder) {
  const circles = part.walk.obstacles;
  const picture = Buffer.alloc(w * h * 3, 60);
  for (let at = 0; at < free.length; at += 1) {
    const [x, z] = [x0 + (at % w) * FINE, z0 + Math.floor(at / w) * FINE];
    const before = inside(part.walk.outline, x, z) && !circles.some(([ox, oz, r]) => Math.hypot(x - ox, z - oz) < r);
    const layer = Object.keys(COLOURS).find((name) => layers[name][at]);
    const colour = layer ? COLOURS[layer] : free[at] ? (before ? [236, 240, 236] : [150, 215, 150]) : null;
    if (colour) picture.set(colour, at * 3);
  }
  for (const { at: [x, z], wide, sides } of gaps) {
    const [i, j] = [Math.round((x - x0) / FINE), Math.round((z - z0) / FINE)];
    for (let k = 0; k < 9; k += 1) for (let l = 0; l < 9; l += 1) picture.set(sides ? [0, 120, 0] : wide >= FITS ? [255, 0, 255] : [255, 160, 0], ((j + l - 4) * w + i + k - 4) * 3);
  }
  await need('sharp')(picture, { raw: { width: w, height: h, channels: 3 } }).png().toFile(`${folder}/${part.file}.png`);
}

/** The doors of the rooms, in the entrance hall's own coordinates, which are the museum's. */
const mouthsOf = (parts) => parts.flatMap(({ place: { pos, rotY }, walk: { door } }) => (door
  ? [[pos[0] + door[0] * Math.cos(rotY) + door[1] * Math.sin(rotY), pos[2] - door[0] * Math.sin(rotY) + door[1] * Math.cos(rotY)]] : []));

if (isMainThread) {
  const { parts } = JSON.parse(readFileSync(`${hall}/tour.json`));
  const made = await Promise.all(parts.map((_, index) => new Promise((resolve, reject) => {
    new Worker(new URL(import.meta.url), { workerData: { parts, index } }).once('message', resolve).once('error', reject);
  })));
  const all = Buffer.concat(made.map(({ cells }) => Buffer.from(cells.buffer)));
  // Neighbours are alike: how each differs from the one before it packs well.
  for (let at = all.length - 1; at > 0; at -= 1) all[at] = (all[at] - all[at - 1]) & 255;
  const from = Object.fromEntries([...new Set(made.flatMap((one) => one.used))].sort().map((name) => [name, files[name].sha256.slice(0, 12)]));
  const lines = made.map(({ x0, z0, w, h, gaps }, i) => JSON.stringify({ file: parts[i].file, x0, z0, w, h, gaps, place: parts[i].place, walk: { ...parts[i].walk, obstacles: [] } }));
  writeFileSync(target, `{"from":${JSON.stringify(from)},\n"cells":"${gzipSync(all, { level: 9 }).toString('base64')}",\n"parts":[\n${lines.join(',\n')}\n]}\n`);
  made.forEach(({ gaps, area }, i) => {
    console.log(`${parts[i].label}: ${area} m2, ${gaps.filter(({ sides }) => sides).length} ways between things`);
    for (const { at, wide, sides } of gaps) if (!sides) console.log(`  ${wide >= FITS ? 'SHUT' : 'narrow'} ${wide} m at ${at}`);
  });
} else {
  const { parts, index } = workerData;
  const mouths = index ? [] : mouthsOf(parts);
  const floor = floorOf(parts[index], mouths);
  const gaps = gapsOf(floor, mouths);
  if (process.env.MAP) await map(floor, gaps, process.env.MAP);
  parentPort.postMessage({ ...coarse(floor), gaps, used: [...used], area: Math.round(floor.free.reduce((sum, on) => sum + on, 0) * FINE ** 2) });
}
