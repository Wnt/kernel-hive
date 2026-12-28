// Runs the IBM 7094 beside the page, so that neither the hall nor the machine waits for the other.
import { patiently } from '../patiently';
import { Batch, type Task, type Told } from './batch';
import type { System } from './machine';
import emulator from './s709.gz.bin?url';
import systemTape from './tapes/asys1.gz.bin?url';
import libraryTape from './tapes/asys8.gz.bin?url';

/** How often the lamps are looked at. */
const LOOK_MS = 100;
/** A page that was asleep does not catch up. */
const MOST_S = 0.25;

async function unpack(address: string) {
  const { ok, status, body } = await fetch(address);
  if (!ok || !body) throw new Error(`${address}: ${status}`);
  return new Response(body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

let system: Promise<System> | null = null;
const load = () => {
  system ??= Promise.all([emulator, systemTape, libraryTape].map((address) => patiently(() => unpack(address))))
    .then(async ([code, tape, library]) => ({ module: await WebAssembly.compile(code), system: new Uint8Array(tape), library: new Uint8Array(library) }));
  return system;
};

const tell = (what: Told) => { self.postMessage(what); };
let batch: Batch | null = null;
let task: Task | null = null;
let before = 0;

const fail = (reason: unknown) => {
  batch = null;
  tell({ kind: 'failed', run: task?.run ?? 0, why: String(reason) });
};

self.setInterval(() => {
  const now = performance.now();
  const seconds = Math.min(MOST_S, (now - before) / 1000);
  before = now;
  if (!batch) return;
  try {
    const told = batch.go(seconds);
    if (told.kind === 'end') batch = null;
    tell(told);
  } catch (reason) { fail(reason); }
}, LOOK_MS);

self.onmessage = async ({ data }: MessageEvent<Task>) => {
  task = data;
  batch = null;
  try {
    const made = await Batch.load(await load(), data);
    if (task === data) batch = made;
  } catch (reason) { if (task === data) fail(reason); }
};
