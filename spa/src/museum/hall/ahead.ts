// Files asked for before the hall gets to them. Otherwise each step of opening it
// would wait for its own: the lineup, then the tour, then the walls, then the
// machines. first.ts says which; files.ts takes them from here.

/** Bytes to expect before all sizes are known, so that one small file is not taken for half of all. */
const LEAST = 5e6;

interface Coming { bytes: Promise<Blob>; stop: AbortController }
const coming = new Map<string, Coming>();
let [got, expected] = [0, 0];
let tell: ((share: number) => void) | null = null;

async function counted(address: string, signal: AbortSignal): Promise<Blob> {
  const response = await fetch(address, { signal });
  const type = response.headers.get('content-type') ?? '';
  if (!response.ok || !response.body || type.startsWith('text/html')) throw new Error(`${address}: ${response.status}`);
  // What is packed on the way arrives larger than this says; those files are small.
  expected += Number(response.headers.get('content-length') ?? 0);
  const pieces: Uint8Array<ArrayBuffer>[] = [];
  const reader = response.body.getReader();
  for (;;) {
    const { done, value } = await reader.read();
    if (done) return new Blob(pieces, { type });
    pieces.push(value);
    got += value.length;
    tell?.(Math.min(1, got / Math.max(LEAST, expected)));
  }
}

/** Asks for a file now. It stays here until it is taken; whoever only looks at it leaves it. */
export function ask(address: string): Promise<Blob> {
  const known = coming.get(address);
  if (known) return known.bytes;
  const stop = new AbortController();
  const bytes = counted(address, stop.signal);
  bytes.catch(() => coming.delete(address)); // it is asked for again, and more patiently, when needed
  coming.set(address, { bytes, stop });
  return bytes;
}

/** A file asked for ahead, or null. */
export function take(address: string): Promise<Blob> | null {
  const { bytes } = coming.get(address) ?? { bytes: null };
  coming.delete(address);
  return bytes;
}

/** Nobody needs what is still on its way. */
export function forgetAhead() {
  for (const { stop } of coming.values()) stop.abort();
  coming.clear();
}

/** How much of all that was asked for has arrived, from 0 to 1. */
export function onArriving(listener: typeof tell) { tell = listener; }
