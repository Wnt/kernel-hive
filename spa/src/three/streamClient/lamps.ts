// ============================================================================
//  lamps — WHAT THE LAMPS OF THE MACHINE SHOW
//  ---------------------------------------------------------------------------
//  KIND_PARAMS subtype 5: which drives work, which trays the guest has opened and
//  which lock lamps it has lit (streamhost lamps.rs). The records ride streams of
//  their own and may overtake each other, so each carries its number, and only a
//  newer one counts. The 3D hall listens, by the address the session was opened at.
// ============================================================================

import type { StreamClient } from '../streamClient';
import type { ByteReader } from './byteReader';

export interface LampWords {
  /** Who tells: QEMU, or the emulator of the machine itself. */
  by: string;
  /** What it can tell of at all. */
  has: string[];
  on: string[];
  open: string[];
  /** What the display of a device beside the machine says. */
  text?: string;
  /** Registers with a lamp for each bit: bit `n` of `acc` is the lamp `acc_n`. */
  bits?: Record<string, number>;
}
type Listener = (words: LampWords) => void;

const listeners = new Map<string, Set<Listener>>();
const newest = new WeakMap<WebTransport, number>();
const addressOf = (endpoint: string) => endpoint.split('?')[0];

/** Hears of the lamps of whatever session runs at that address; returns what ends it. */
export function onLamps(endpoint: string, listener: Listener): () => void {
  const address = addressOf(endpoint);
  const all = listeners.get(address) ?? new Set();
  listeners.set(address, all.add(listener));
  return () => {
    all.delete(listener);
    if (!all.size && listeners.get(address) === all) listeners.delete(address);
  };
}

const isBits = (bits: unknown) => bits === undefined
  || (typeof bits === 'object' && bits !== null && Object.values(bits).every(Number.isSafeInteger));
const isWords = (value: unknown): value is LampWords => {
  const words = value as Partial<LampWords> | null;
  return typeof words?.by === 'string' && ['string', 'undefined'].includes(typeof words.text) && isBits(words.bits) && [words.has, words.on, words.open].every((list) => Array.isArray(list));
};

/** Reads a record of subtype 5 whose first two bytes have been read. */
export async function readLamps(client: Pick<StreamClient, 'wt' | 'cfg'>, br: Pick<ByteReader, 'readBytes' | 'readToEnd'>) {
  const { wt } = client;
  const head = await br.readBytes(4);
  const rest = await br.readToEnd();
  if (!head || !wt) return;
  const count = new DataView(head.buffer, head.byteOffset, 4).getUint32(0, true);
  if (count <= (newest.get(wt) ?? -1)) return;
  let words: unknown;
  try {
    words = JSON.parse(new TextDecoder().decode(rest));
  } catch {
    return; // of a daemon with other ideas: the lamps stay as they are
  }
  if (!isWords(words)) return;
  newest.set(wt, count);
  listeners.get(addressOf(client.cfg.signalEndpoint))?.forEach((listener) => listener(words));
}
