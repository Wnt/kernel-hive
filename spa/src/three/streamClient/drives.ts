// ============================================================================
//  drives — WHAT THE DISK DRIVES OF THE MACHINE DO
//  ---------------------------------------------------------------------------
//  KIND_PARAMS subtype 6: every start and stop of a motor and every motion of a
//  head, with the machine's own time (streamhost drives.rs). The 3D hall plays the
//  sound of them (docs/lab/DRIVE-SOUNDS.md). The records ride streams of their own;
//  one that was overtaken still counts, for its motions carry their time.
// ============================================================================

import type { StreamClient } from '../streamClient';
import type { ByteReader } from './byteReader';

export type DriveName = 'fd0' | 'fd1' | 'hd' | 'hd1' | 'cd';
export type Motion = {
  /** Milliseconds of the machine's time; wraps after 49 days. */
  ms: number;
  drive: DriveName;
} & (
  | { what: 'motor'; on: boolean }
  /** The half track it leaves, and the way it goes: -1 or 1. */
  | { what: 'step'; half: number; way: number }
  | { what: 'seek'; from: number; to: number });
type Listener = (motions: Motion[]) => void;

const DRIVES: Record<number, DriveName> = { 0: 'fd0', 1: 'fd1', 8: 'hd', 9: 'hd1' };
const BYTES = 10;

const listeners = new Map<string, Set<Listener>>();
const addressOf = (endpoint: string) => endpoint.split('?')[0];

/** Hears of the drives of whatever session runs at that address; returns what ends it. */
export function onDrives(endpoint: string, listener: Listener): () => void {
  const address = addressOf(endpoint);
  const all = listeners.get(address) ?? new Set();
  listeners.set(address, all.add(listener));
  return () => {
    all.delete(listener);
    if (!all.size && listeners.get(address) === all) listeners.delete(address);
  };
}

function motionAt(view: DataView, at: number): Motion | null {
  const drive = DRIVES[view.getUint8(at + 4)];
  const [ms, a, b] = [view.getUint32(at, true), view.getInt16(at + 6, true), view.getInt16(at + 8, true)];
  if (!drive) return null;
  switch (view.getUint8(at + 5)) {
    case 1: return { ms, drive, what: 'motor', on: a !== 0 };
    case 2: return { ms, drive, what: 'step', half: a, way: b };
    case 3: return { ms, drive, what: 'seek', from: a, to: b };
    default: return null; // of a newer daemon
  }
}

/** Reads a record of subtype 6 whose first two bytes have been read. */
export async function readDrives(client: Pick<StreamClient, 'cfg'>, br: Pick<ByteReader, 'readBytes' | 'readToEnd'>) {
  const head = await br.readBytes(4);
  const rest = await br.readToEnd();
  const heard = listeners.get(addressOf(client.cfg.signalEndpoint));
  if (!head || !heard) return;
  const view = new DataView(rest.buffer, rest.byteOffset, rest.byteLength);
  const motions: Motion[] = [];
  for (let at = 0; at + BYTES <= rest.byteLength; at += BYTES) {
    const motion = motionAt(view, at);
    if (motion) motions.push(motion);
  }
  if (motions.length) heard.forEach((listener) => listener(motions));
}
