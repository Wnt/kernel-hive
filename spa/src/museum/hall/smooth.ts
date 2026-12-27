// Gives shapes normals, worked out in a worker where there is one.
import { BufferAttribute, type BufferGeometry } from 'three';
import { normalsOf } from './normals';
import type { NormalsAnswer, NormalsAsk } from './normals.worker';

type Indices = Uint16Array | Uint32Array;
type Helper = (at: Float32Array, index: Indices | null) => Promise<Float32Array<ArrayBuffer>>;

/** The worker, once it has said that it runs; null where it does not. */
let helper: Promise<Helper | null> | null = null;
/** Seconds without work after which the worker goes: a phone is short of the memory it holds. */
const IDLE_S = 3;
/** One shape after another: each on its way is there twice. */
let last: Promise<unknown> = Promise.resolve();

const callHelper = () => new Promise<Helper | null>((resolve) => {
  if (typeof Worker === 'undefined') { resolve(null); return; }
  const worker = new Worker(new URL('./normals.worker.ts', import.meta.url), { type: 'module' });
  const waiting = new Map<number, { done: (normals: Float32Array<ArrayBuffer>) => void; at: Float32Array; index: Indices | null }>();
  let asked = 0;
  let idle: ReturnType<typeof setTimeout> | undefined;
  worker.onerror = () => {
    // Whatever it still owes is worked out here.
    helper = Promise.resolve(null);
    resolve(null);
    for (const { done, at, index } of waiting.values()) done(normalsOf(at, index));
    waiting.clear();
  };
  worker.onmessage = ({ data }: MessageEvent<NormalsAnswer | 'ready'>) => {
    if (data === 'ready') {
      resolve((at, index) => new Promise((done) => {
        clearTimeout(idle);
        asked += 1;
        waiting.set(asked, { done, at, index });
        worker.postMessage({ id: asked, at, index } satisfies NormalsAsk);
      }));
      return;
    }
    waiting.get(data.id)?.done(data.normals);
    waiting.delete(data.id);
    if (!waiting.size) idle = setTimeout(() => { helper = null; worker.terminate(); }, IDLE_S * 1000);
  };
});

/** Gives a shape normals. The baker cuts surfaces apart for its picture of the light;
 *  here points at the same place are one again where the surface is round. */
export async function smoothNormals(geometry: BufferGeometry) {
  const { attributes: { position }, index } = geometry;
  const [at, corners] = [position.array as Float32Array, (index?.array ?? null) as Indices | null];
  const normals = last.then(async () => {
    helper ??= callHelper().catch(() => null);
    const help = await helper;
    return help ? help(at, corners) : normalsOf(at, corners);
  });
  last = normals.catch(() => {});
  geometry.setAttribute('normal', new BufferAttribute(await normals, 3));
}
