// Finds how much of each picture tube's glass one sees in its bezel, and so how large its picture can be.
//
//     node --experimental-transform-types blender/halls/tubes.mjs <site> [check]
//
// site is a hall release with the exact models in hq/. The models have the size of the picture as it was
// measured or guessed for each monitor, often with a wide unlit border round it. This looks at the glass as
// the visitor who sits there does, in a wide window and on a phone, and writes spa/src/museum/tubes.json: for each
// model the [left, top, right, bottom] of the picture in the millimetres of its tube's own face, from its middle, downwards as uvs go.
// Run it again when a model with a tube is new or changes shape; check writes nothing and says what differs.
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { registerHooks } from 'node:module';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { isMainThread, parentPort, Worker, workerData } from 'node:worker_threads';
import { gunzipSync } from 'node:zlib';

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '../..');
const THREE = join(ROOT, 'spa/node_modules/three');
const load = (path) => import(pathToFileURL(join(THREE, path)).href);
const { Matrix4, PerspectiveCamera, Vector3, Vector4 } = await load('build/three.module.js');
const { GLTFLoader } = await load('examples/jsm/loaders/GLTFLoader.js');
const { MeshoptDecoder } = await load('examples/jsm/libs/meshopt_decoder.module.js');

// tube.ts reads the file this writes, and the page's own files name each other without the .ts.
registerHooks({
  resolve: (name, about, next) => next(/^\.\.?\/[^.]+$/.test(name) && about.parentURL?.endsWith('.ts') ? `${name}.ts` : name, about),
  load: (url, about, next) => (url.endsWith('/tubes.json') ? { format: 'json', source: '{}', shortCircuit: true } : next(url, about)),
});
const { deskOf, lookAtDesk } = await import('../../spa/src/museum/hall/seat.ts');
const { frameOf } = await import('../../spa/src/museum/hall/tube.ts');

const OUT = join(ROOT, 'spa/src/museum/tubes.json');
const STEP = 1; // mm between two points of the glass that are looked at
const SIZE = 1400; // pixels of the depth picture
const ASPECTS = [1.5, 0.6]; // of the window
const BEFORE = 0.3; // mm: the page draws the glass so far before the model's own (tube.ts)
const NEAR_GLASS = 0.0001; // metres: what is closer to it than this does not cover it
const GAP = 0.015; // left dark between picture and bezel, of the picture's size
const ROUND = 0.03; // of the picture's height: so much of its corners the bezel's own may take
/** A picture is drawn out of its proportions by this much at most; one of another shape keeps its own. */
const STRETCH = 1.16;
/** Terminals for text alone, whose own picture was as wide as the glass. */
const WIDE = ['vt100'];
/** A picture that is this much larger than the glass in sight was made so, or by a hair: it stays. */
const SAME = 1.02;
const HANDS = 2;

const site = process.argv[2];
const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);

/** A model without its pictures, which need a browser. */
async function shape(file) {
  const path = join(site, 'hq', file);
  const raw = file.endsWith('.gz') ? gunzipSync(readFileSync(path)) : readFileSync(path);
  const long = raw.readUInt32LE(12);
  const about = JSON.parse(raw.subarray(20, 20 + long).toString());
  for (const mesh of about.meshes) {
    for (const part of mesh.primitives) {
      const { name = '', alphaMode = 'OPAQUE' } = about.materials[part.material] ?? {};
      part.extras = { glass: name === 'screen' || name.endsWith('.screen') || alphaMode === 'BLEND' };
      delete part.material;
    }
  }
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
  const { scene } = await loader.parseAsync(glb.buffer.slice(glb.byteOffset, glb.byteOffset + glb.length), '');
  scene.updateMatrixWorld(true);
  return scene;
}

/** How near anything of the model is to the eye, in each pixel of a picture of the glass. */
function depths(model, eye) {
  const near = new Float32Array(SIZE * SIZE).fill(Infinity);
  const see = new Matrix4().multiplyMatrices(eye.projectionMatrix, eye.matrixWorldInverse);
  model.traverse((part) => {
    if (!part.isMesh || part.geometry.userData.glass || part.name === 'screen') return;
    const { index, attributes: { position } } = part.geometry;
    const to = new Matrix4().multiplyMatrices(see, part.matrixWorld);
    const spots = Array.from({ length: position.count }, (_, i) => {
      const at = new Vector4(position.getX(i), position.getY(i), position.getZ(i), 1).applyMatrix4(to);
      return [((at.x / at.w + 1) / 2) * SIZE, ((at.y / at.w + 1) / 2) * SIZE, at.w];
    });
    const count = index?.count ?? position.count;
    for (let i = 0; i < count; i += 3) {
      const [a, b, c] = [i, i + 1, i + 2].map((k) => spots[index ? index.getX(k) : k]);
      if (Math.min(a[2], b[2], c[2]) < 0.02) continue;
      const area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
      if (Math.abs(area) < 1e-9) continue;
      const [x0, x1] = [Math.max(0, Math.ceil(Math.min(a[0], b[0], c[0]) - 0.5)), Math.min(SIZE - 1, Math.floor(Math.max(a[0], b[0], c[0]) - 0.5))];
      const [y0, y1] = [Math.max(0, Math.ceil(Math.min(a[1], b[1], c[1]) - 0.5)), Math.min(SIZE - 1, Math.floor(Math.max(a[1], b[1], c[1]) - 0.5))];
      for (let y = y0; y <= y1; y += 1) {
        for (let x = x0; x <= x1; x += 1) {
          const v = ((x + 0.5 - a[0]) * (c[1] - a[1]) - (y + 0.5 - a[1]) * (c[0] - a[0])) / area;
          const w = ((b[0] - a[0]) * (y + 0.5 - a[1]) - (b[1] - a[1]) * (x + 0.5 - a[0])) / area;
          if (v < 0 || w < 0 || v + w > 1) continue;
          const far = 1 / ((1 - v - w) / a[2] + v / b[2] + w / c[2]);
          if (far < near[y * SIZE + x]) near[y * SIZE + x] = far;
        }
      }
    }
  });
  return { near, see };
}

/** Where on the glass one sees it: a test for a point of it in its own millimetres. */
function visible(model, screen, frame, [w, h, radius, , , , , vert]) {
  const on = (x, z) => new Vector3(x, BEFORE - (x * x + vert * z * z) / 2 / radius, z).applyMatrix4(frame);
  const middle = on(0, 0);
  const desk = deskOf(model, [screen], new Vector3(0, 0, 1));
  const looks = ASPECTS.map((aspect) => {
    const eye = new PerspectiveCamera(1, 1, 0.02, 10);
    lookAtDesk(desk, aspect, eye);
    eye.up.set(0, 1, 0);
    eye.lookAt(middle);
    eye.fov = (2 * Math.atan(((Math.hypot(w, h) / 2000) * 1.15) / eye.position.distanceTo(middle)) * 180) / Math.PI;
    eye.updateProjectionMatrix();
    eye.updateMatrixWorld(true);
    return depths(model, eye);
  });
  return (x, z) => {
    if (Math.abs(x) > w / 2 || Math.abs(z) > h / 2) return false;
    return looks.every(({ near, see }) => {
      const at = new Vector4(...on(x, z), 1).applyMatrix4(see);
      const [px, py] = [Math.floor(((at.x / at.w + 1) / 2) * SIZE), Math.floor(((at.y / at.w + 1) / 2) * SIZE)];
      return near[py * SIZE + px] > at.w - NEAR_GLASS;
    });
  };
}

/** The largest picture that is in sight whole, but for the tips of its corners. */
function largest(seen, [, , , , , wide, high], free) {
  const reach = (dx, dz) => {
    let far = 0;
    while (seen(dx * (far + STEP), dz * (far + STEP))) far += STEP;
    return far;
  };
  // A lead or a lamp of the machine may stand before the glass on one side, so that the least of both counts across.
  const half = Math.min(reach(1, 0), reach(-1, 0));
  const [foot, head] = [reach(0, -1), reach(0, 1)];
  const middle = (head - foot) / 2;
  const up = (head + foot) / 2;
  const whole = (k) => {
    const [x, z] = [half * k, up * k];
    const cut = ROUND * 2 * z;
    const edge = [];
    for (let t = 0; t <= 1; t += 0.05) edge.push([(x - cut) * t, z], [x, (z - cut) * t]);
    edge.push([x - cut * 0.3, z - cut * 0.3]);
    return edge.every(([ex, ez]) => [-1, 1].every((sx) => [-1, 1].every((sz) => seen(ex * sx, middle + ez * sz))));
  };
  let k = 1;
  while (k > 0.5 && !whole(k)) k -= 0.0025;
  k *= 1 - GAP;
  let [x, z] = [half * k, up * k];
  const shape = wide / high;
  const wider = x / z / shape;
  if (free) z = Math.min(z, up * k);
  else if (wider > STRETCH) x = z * shape;
  else if (wider < 1 / STRETCH) z = x / shape;
  return [-x, middle - z, x, middle + z].map((value) => Math.round(value * 10) / 10);
}

/** One model's picture, and a line about it; null for a model without a tube. */
async function look(file) {
  const name = file.split('.')[0];
  const model = await shape(file);
  let screen = null;
  model.traverse((part) => { if (part.isMesh && part.name === 'screen' && part.userData.crt) screen ??= part; });
  if (!screen) return null;
  const { crt } = screen.userData;
  const frame = frameOf(screen, crt)?.premultiply(screen.matrixWorld);
  if (!frame) return { name, words: 'its glass has another shape than its tube, left as it is' };
  const now = largest(visible(model, screen, frame, crt), crt, WIDE.includes(name));
  const [w, h] = [now[2] - now[0], now[3] - now[1]];
  const stays = !WIDE.includes(name) && w / crt[5] < SAME && h / crt[6] < SAME;
  const words = `${crt[5]}x${crt[6]} -> ${w.toFixed(0)}x${h.toFixed(0)} (${(w / crt[5]).toFixed(2)}, ${(h / crt[6]).toFixed(2)}), up ${((now[1] + now[3]) / 2).toFixed(1)}${stays ? ', stays' : ''}`;
  return { name, words, now: stays ? null : now };
}

if (isMainThread) {
  const files = readdirSync(join(site, 'hq')).filter((name) => /\.near\.glb(\.gz)?$/.test(name)).sort();
  const seen = [];
  await Promise.all(Array.from({ length: HANDS }, () => new Promise((done, fail) => {
    const hand = new Worker(fileURLToPath(import.meta.url), { argv: process.argv.slice(2), workerData: true });
    const next = () => { if (files.length) hand.postMessage(files.shift()); else void hand.terminate().then(done); };
    hand.on('message', (found) => { if (found) seen.push(found); next(); });
    hand.on('error', fail);
    next();
  })));
  seen.sort((a, b) => (a.name < b.name ? -1 : 1));
  for (const { name, words } of seen) console.log(`${name}: ${words}`);
  const text = `{\n${seen.filter(({ now }) => now).map(({ name, now }) => `  "${name}": [${now.join(', ')}]`).join(',\n')}\n}\n`;
  if (process.argv[3] === 'check') {
    const same = existsSync(OUT) && readFileSync(OUT, 'utf8') === text;
    console.log(same ? 'as in tubes.json' : 'FAIL: tubes.json is out of date');
    process.exitCode = same ? 0 : 1;
  } else writeFileSync(OUT, text);
} else if (workerData) parentPort.on('message', async (file) => parentPort.postMessage(await look(file)));
