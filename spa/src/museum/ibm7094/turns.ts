// What turns beside the IBM 7094: the reels of its tape units, the stacker drum of the card reader and the platen of
// the printer (docs/lab/IBM7094.md). The emulator tells 10 times a second how much tape has gone by; in between
// the reels go on.
import { CARDS } from './machine';
import { isReading, UNITS } from './lamps';

const [WOUND, REWINDS] = [40, 60];
/** Cycles for an inch of tape on its way back: the last 5,400 inches slowly, the others fast (scripts/ibm7094/src/kh.c). */
const [SLOW, FAST, SLOW_FROM] = [500_000 / 75, 500_000 / 400, 5400];
/** Inches: the hub of a reel, a full one of 2,400 feet, and the tape's thickness. */
const [HUB, FULL, THICK] = [2.56, 4.9, 0.0019];
/** Inches a second: a little more than a 729 II, so that a reel keeps up, and what is left of a fast rewind. */
const [RUNS, RUSHES] = [82, 420];
/** Inches behind which another reel was hung, and none was wound back. */
const HUNG = 600;

/** How many inches are on the machine reel. The emulator has a tape that rewinds at its beginning already. */
export function woundOn(state: Uint32Array, unit: number): number {
  const left = state[REWINDS + unit];
  if (!left) return state[WOUND + unit] / 100;
  const slow = SLOW_FROM * SLOW;
  return left <= slow ? left / SLOW : SLOW_FROM + (left - slow) / FAST;
}

/** How far a reel has turned, in radians, when so much tape has gone from the file reel to the machine reel. */
export function reelTurn(reel: 'file' | 'machine', inches: number): number {
  const area = (inches * THICK) / Math.PI;
  const radius = reel === 'machine' ? Math.sqrt(HUB ** 2 + area) : Math.sqrt(Math.max(HUB ** 2, FULL ** 2 - area));
  return ((2 * Math.PI) / THICK) * (reel === 'machine' ? radius - HUB : FULL - radius);
}

/** Follows the emulator no faster than a tape goes: a record, or a file that is skipped, is counted as it begins. */
class Tape {
  private goal = 0;
  private speed = RUNS;
  at = 0;
  aim(goal: number) {
    if (Math.abs(goal - this.at) > HUNG) this.at = goal;
    this.speed = goal > SLOW_FROM ? RUSHES : RUNS;
    this.goal = goal;
  }
  go(dt: number) {
    const most = this.speed * dt;
    this.at += Math.max(-most, Math.min(most, this.goal - this.at));
  }
}

/** The reels of the three units that stand here. */
export function reels() {
  const tapes = UNITS.map(() => new Tape());
  return {
    look: (state: Uint32Array) => { tapes.forEach((tape, i) => { tape.aim(woundOn(state, UNITS[i] - 1)); }); },
    go: (dt: number) => { for (const tape of tapes) tape.go(dt); },
    turnOf: (part: string) => {
      const [, reel, unit] = /^reel_(file|machine)_([1-3])$/.exec(part) ?? [];
      return reel ? reelTurn(reel as 'file' | 'machine', tapes[Number(unit) - 1].at) : null;
    },
  };
}

const CARDS_S = 250 / 60;
/** Cycles before which no job has read a card: a new one begins with a new deck in the hopper. */
const FRESH = 400_000;
/** Cards in the pack that lies in the hopper of the model, and the share of a turn that the drum makes for one. */
const [PACK, DRUM] = [143, 0.25];

/** The drum lays a card in the stacker for each one read, and the pack in the hopper goes down by its thickness. */
export function cards() {
  let [read, gone, was] = [0, 0, false];
  let drum = 0;
  return {
    look: (state: Uint32Array) => {
      if (state[0] < FRESH) [read, gone] = [0, 0];
      const reads = isReading(state);
      if (reads && !was) read = Math.min(CARDS, read + 1);
      was = reads;
    },
    go: (dt: number) => {
      const by = Math.min(read - gone, dt * CARDS_S);
      gone += by;
      drum += by * DRUM * 2 * Math.PI;
    },
    turnOf: (part: string) => (part === 'drum_stacker' ? drum : part === 'cards_hopper' ? gone / PACK : null),
  };
}

/** Millimetres: a sixth of an inch for each line, round a platen of this radius. */
const [LINE, PLATEN] = [25.4 / 6, 32];
/** Lines a second at which the paper is moved up at least. */
const LINES_S = 5;

export function platen(lines: () => number) {
  let [goal, at] = [lines(), lines()];
  return {
    look: () => { goal = lines(); },
    go: (dt: number) => { at = Math.min(goal, at + Math.max(LINES_S, goal - at) * dt); },
    turnOf: (part: string) => (part === 'roller_platen' ? (at * LINE) / PLATEN : null),
  };
}
