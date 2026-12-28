// The floor of each part of the museum: how much room there is round every spot, drawn from
// the shapes of what stands there by blender/halls/floor.mjs.
import type { Place, Walk } from './ground';

export interface Floor {
  /** Metres between two spots, and where the first of them is in the part's own x, z. */
  cell: number;
  x0: number;
  z0: number;
  w: number;
  h: number;
  /** Centimetres to where one can get no further, below zero beyond it. */
  room: Int8Array;
  /** Centimetres from the edge of a table or a desk, where one bends over it. */
  over: Int8Array;
}
/** The narrowest place between two things: a spot on either side of it, or null where nobody fits through. */
export interface Gap { at: [number, number]; wide: number; sides: [[number, number], [number, number]] | null }
export interface FloorPlan { file: string; x0: number; z0: number; w: number; h: number; gaps: Gap[]; place: Place; walk: Walk }

const CELL = 0.1;
const BEYOND = -0.6;

function at({ cell, x0, z0, w, h }: Floor, cells: Int8Array, [x, z]: [number, number], beyond: number) {
  const [u, v] = [(x - x0) / cell, (z - z0) / cell];
  const [i, j] = [Math.floor(u), Math.floor(v)];
  if (i < 0 || j < 0 || i >= w - 1 || j >= h - 1) return beyond;
  const [s, t] = [u - i, v - j];
  const k = j * w + i;
  return ((cells[k] * (1 - s) + cells[k + 1] * s) * (1 - t) + (cells[k + w] * (1 - s) + cells[k + w + 1] * s) * t) / 100;
}

/** Metres of room round a spot of the part, and how far that is over a table. */
export const roomAt = (floor: Floor, spot: [number, number]) => at(floor, floor.room, spot, BEYOND);
export const overAt = (floor: Floor, spot: [number, number]) => at(floor, floor.over, spot, 0);

/** All floors of the release, with the plan each was made for. */
export async function loadFloors(): Promise<{ floor: Floor; plan: FloorPlan }[]> {
  const { cells, parts } = (await import('./floor.json')).default as unknown as { cells: string; parts: FloorPlan[] };
  const packed = new Blob([Uint8Array.from(atob(cells), (one) => one.charCodeAt(0))]).stream();
  const all = new Int8Array(await new Response(packed.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
  // Each is written as how it differs from the one before.
  for (let i = 1; i < all.length; i += 1) all[i] += all[i - 1];
  let from = 0;
  return parts.map((plan) => {
    const { x0, z0, w, h } = plan;
    const own = [0, 1].map((k) => all.subarray(from + k * w * h, from + (k + 1) * w * h));
    from += 2 * w * h;
    return { floor: { cell: CELL, x0, z0, w, h, room: own[0], over: own[1] }, plan };
  });
}
