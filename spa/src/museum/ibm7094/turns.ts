// What moves beside the IBM 7094: the tapes and the reels of its tape units, the stacker drum of the card reader and the platen of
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

function radiusOf(reel: 'file' | 'machine', inches: number) {
  const area = (inches * THICK) / Math.PI;
  return reel === 'machine' ? Math.sqrt(HUB ** 2 + area) : Math.sqrt(Math.max(HUB ** 2, FULL ** 2 - area));
}

/** How far a reel has turned to the left, in radians, when so much tape has gone from the file reel, or to the machine
 *  reel. Both turn to the right as the tape goes on (figure 35 of the manual). */
export function reelTurn(reel: 'file' | 'machine', inches: number): number {
  const radius = radiusOf(reel, inches);
  return ((-2 * Math.PI) / THICK) * (reel === 'machine' ? radius - HUB : FULL - radius);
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

/** Inches: how long a column is, with a hole at each third of it, by which a switch feels where the loop is. */
const COLUMN = 42.4;
const [UPPER, LOWER] = [COLUMN / 3, (2 * COLUMN) / 3];
/** Inches a second at which a full reel gives tape through its clutch: 280 on a 729 IV, which is half as fast again as a II. */
const CLUTCH = 280 / 1.5;
/** Inches a second in a second: a reel is at the speed of the tape before its loop is 7 inches past a hole, and the brake is stronger. */
const [STARTS, BRAKES] = [500, 1000];
/** Inches that a loop comes back past the hole before the reel lets go. An estimate, by a film of four units at work whose reels turn
 *  for about 0.4 seconds and rest for up to a second. */
const LETS_GO = 6;
/** Seconds of one step, and the most that are made up for. */
const [STEP, MOST] = [0.005, 0.25];

/** A loop of tape in its column. Tape goes in and out at the head; the reel stands still until the loop has passed a hole,
 *  and then gives or takes tape by its clutch until it is back. So the reels go by jerks, however evenly the tape runs. */
class Loop {
  private speed = 0;
  /** What the clutch does: 1 gives tape, -1 takes it, 0 holds the reel. */
  private clutch = 0;
  /** `down`: inches from the top of the column. */
  constructor(private reel: 'file' | 'machine', public down: number) {}
  /** `fed`: how much tape comes from the head in this step. */
  step(fed: number, wound: number) {
    const full = (CLUTCH * radiusOf(this.reel, wound)) / FULL;
    if (this.down < UPPER) this.clutch = 1;
    else if (this.down > LOWER) this.clutch = -1;
    else if (this.clutch > 0 ? this.down > UPPER + LETS_GO : this.down < LOWER - LETS_GO) this.clutch = 0;
    const goal = this.clutch * full;
    const most = (goal ? STARTS : BRAKES) * STEP;
    this.speed += Math.max(-most, Math.min(most, goal - this.speed));
    this.down = Math.max(0, Math.min(COLUMN, this.down + (fed + this.speed * STEP) / 2));
  }
}

class Unit {
  readonly tape = new Tape();
  private left: Loop;
  private right: Loop;
  private owed = 0;
  constructor(i: number) {
    // The units were not loaded at the same moment.
    this.left = new Loop('file', UPPER + 1 + 3 * i);
    this.right = new Loop('machine', LOWER - 2 - 2 * i);
  }
  go(dt: number) {
    const { tape, left, right } = this;
    for (this.owed += Math.min(dt, MOST); this.owed >= STEP; this.owed -= STEP) {
      const before = tape.at;
      tape.go(STEP);
      const by = tape.at - before;
      left.step(-by, before);
      right.step(by, before);
    }
  }
  /** A column holds twice as much tape as its loop is long. */
  turn(reel: 'file' | 'machine') { return reelTurn(reel, reel === 'file' ? this.tape.at + 2 * this.left.down : this.tape.at - 2 * this.right.down); }
  loops(): [number, number] { return [this.left.down / COLUMN, this.right.down / COLUMN]; }
}

/** The tapes of the three units that stand here. No job winds on so much that a tape would be lifted out of its columns to
 *  rewind fast (450 feet): they come back at the speed at which they are read. */
export function reels() {
  const units = UNITS.map((_, i) => new Unit(i));
  return {
    look: (state: Uint32Array) => { units.forEach(({ tape }, i) => { tape.aim(woundOn(state, UNITS[i] - 1)); }); },
    go: (dt: number) => { for (const unit of units) unit.go(dt); },
    turnOf: (part: string) => {
      const [, reel, unit] = /^reel_(file|machine)_([1-3])$/.exec(part) ?? [];
      return reel ? units[Number(unit) - 1].turn(reel as 'file' | 'machine') : null;
    },
    loopsOf: (part: string) => {
      const [, unit] = /^tape_([1-3])$/.exec(part) ?? [];
      return unit ? units[Number(unit) - 1].loops() : null;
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
