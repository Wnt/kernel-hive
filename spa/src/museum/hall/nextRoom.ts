// Which room to have ready before the visitor stands at its door.
import type { Object3D } from 'three';
import { LEAN } from './lean';

export interface Door { part: number; x: number; z: number }

/** The `most` rooms the visitor is likeliest to go to, the likeliest first: near, and before the eyes. */
export function likely(doors: Door[], [x, z]: [number, number], yaw: number, most: number, goal = 0): number[] {
  const score = ({ part, x: dx, z: dz }: Door) => {
    if (part === goal) return -1;
    const far = Math.hypot(dx - x, dz - z);
    const before = far > 0.1 ? (-Math.sin(yaw) * (dx - x) - Math.cos(yaw) * (dz - z)) / far : 1;
    return far * (1.6 - before); // a door behind one's back counts as four times as far
  };
  return [...doors].sort((a, b) => score(a) - score(b)).slice(0, most).map(({ part }) => part);
}

/** How many of the likeliest rooms are made ready, one at a time; on a phone only their files. Not all rooms:
 *  together they are three times the entrance hall, and most visitors see a few. */
const READY = LEAN ? 1 : 3;
/** This waits until the visitor moves, or has looked this long: whoever leaves at once loads the hall alone. */
const LOOKS_MS = 8000;
/** After a failure the line gets a rest. */
const REST_MS = 20_000;
/** A visitor at the door has a shorter one: this is looked at many times a second. */
const DOOR_REST_MS = 5000;
/** Metres from the likeliest door at which its room is needed now. */
const COMES = LEAN ? 9 : 13;

/** Metres from a door at which one is about to go in. */
const ENTERS = 4;

/** Whether the visitor is on the way to a room that is coming but not there yet. */
export const hurries = (
  coming: unknown[], places: unknown[], veils: (Object3D | null)[], [x, z]: [number, number], goal?: number,
) => veils.some((veil, part) => veil && coming[part] && !places[part]
  && (part === goal || Math.hypot(veil.position.x - x, veil.position.z - z) < ENTERS));

interface Ways {
  /** Bring a room's files into the browser's cache: its walls and light, and what stands in it. */
  walls: (part: number, signal: AbortSignal) => Promise<unknown>;
  /** The visitor waits for this room from now on. */
  wanted: (part: number) => void;
  rest: (part: number, signal: AbortSignal) => Promise<unknown>;
  build: (part: number) => Promise<unknown>;
  /** The room before the visitor did not come. */
  failed: (error: unknown) => void;
}

/** One room at a time has the line for itself: the one the visitor is on the way to, else the likeliest. */
export class RoomsAhead {
  private opened = 0;
  private roams = false;
  private from = 0;
  private doorFrom = 0;
  private have = new Set<number>();
  private now: { part: number; walls: Promise<unknown>; stop: AbortController } | null = null;

  constructor(private ways: Ways) {}

  /** This room is wanted now, and any other on its way waits. Ends when its walls are there; if they
   *  did not come, the room asks for them again itself, and more patiently. */
  async walls(part: number): Promise<void> {
    if (this.have.has(part)) return;
    this.ways.wanted(part);
    const mine = this.now?.part === part ? this.now : this.begin(part);
    await mine.walls.catch(() => {});
    if (this.now === mine) this.now = null;
  }

  private begin(part: number) {
    this.now?.stop.abort();
    const stop = new AbortController();
    this.now = { part, walls: this.ways.walls(part, stop.signal), stop };
    return this.now;
  }

  private async bring(part: number) {
    const mine = this.begin(part);
    try {
      await mine.walls;
      await this.ways.rest(part, mine.stop.signal);
      if (mine.stop.signal.aborted) return;
      this.have.add(part);
      if (!LEAN) await this.ways.build(part);
    } catch {
      if (!mine.stop.signal.aborted) this.from = performance.now() + REST_MS;
    } finally {
      if (this.now === mine) this.now = null;
    }
  }

  /** Called now and then. `coming`: the rooms that are there or being built; `building`: whether one is. */
  look(
    now: number, { at, yaw, moving }: { at: [number, number]; yaw: number; moving: boolean },
    veils: (Object3D | null)[], coming: unknown[], building: boolean, goal?: number,
  ) {
    this.opened ||= now;
    this.roams ||= moving || now - this.opened > LOOKS_MS;
    const doors = veils.flatMap((veil, part) => (veil ? [{ part, x: veil.position.x, z: veil.position.z }] : []));
    const next = likely(doors, at, yaw, READY, goal);
    const first = doors.find(({ part }) => part === next[0]);
    if (first && !coming[first.part] && Math.hypot(first.x - at[0], first.z - at[1]) < COMES) {
      if (now < this.doorFrom) return;
      this.ways.build(first.part).catch((error: unknown) => {
        this.doorFrom = performance.now() + DOOR_REST_MS;
        this.ways.failed(error);
      });
      return;
    }
    if (!this.roams || this.now || building || now < this.from) return;
    const ahead = next.find((part) => !coming[part] && !this.have.has(part));
    if (ahead !== undefined) void this.bring(ahead);
  }

  dispose() { this.now?.stop.abort(); }
}
