// The light panels of the hall. No emulator runs the Connection Machines, so the hall plays what
// their panels showed: rows that run on the CM-5, a random flicker on the CM-2 (docs/lab/HQ-LIVE-PARTS.md).
// The IBM 7094 runs in the visitor's own browser: its lamps show what is in its registers, and its reels turn with its tapes (docs/lab/IBM7094.md).
// What is lit is given by the name of the lamp's node.
import { panelOf711, panelOf716, panelOf7094 } from '../ibm7094/panel';

/** A panel at work. */
export interface Panel {
  /** Goes on by so many seconds; true when other lamps are lit than before. */
  play: (dt: number) => boolean;
  isLit: (lamp: string) => boolean;
  /** How far a part has turned, in radians, or gone, as a share of its way; null for one that stands still. */
  turnOf?: (part: string) => number | null;
  /** How far down their columns the two loops of a tape hang, as shares of a column; null where the tape stands still. */
  loopsOf?: (part: string) => [number, number] | null;
}
type Random = () => number;

const NODES = 16;
/** Calls `step` whenever its time is up, once at most: a tab that comes back does not catch up. */
const ticking = (wait: () => number, step: () => void) => {
  let left = wait();
  return (dt: number) => {
    left -= dt;
    if (left > 0) return false;
    left = wait();
    step();
    return true;
  };
};

const RUN_S = 0.15;
/** Steps after which one of the lit nodes becomes another. */
const CHANGE = 24;

/** Each node has a lamp in every row: a set that moves on by one runs along all the rows. */
function running(random: Random): Panel {
  const lit = new Set([0, 1, 3, 7, 8, 12]);
  let at = 0;
  return {
    play: ticking(() => RUN_S, () => {
      at += 1;
      if (at % CHANGE) return;
      const dark = Array.from({ length: NODES }, (_, i) => i).filter((i) => !lit.has(i));
      lit.delete([...lit][Math.floor(random() * lit.size)]);
      lit.add(dark[Math.floor(random() * dark.length)]);
    }),
    isLit: (lamp) => {
      const node = /^led_(\d+)$/.exec(lamp);
      return Boolean(node) && lit.has((Number(node![1]) - (at % NODES) + NODES) % NODES);
    },
  };
}

/** Every node goes on or off at random, a few times a second. */
function flickering(random: Random): Panel {
  let lit = new Set<string>();
  const next = () => {
    lit = new Set(['front', 'rear'].flatMap((side) => Array.from({ length: NODES / 2 }, (_, i) => `leds_${side}_${i}`))
      .filter(() => random() < 0.5));
  };
  next();
  return { play: ticking(() => 0.1 + 0.15 * random(), next), isLit: (lamp) => lit.has(lamp) };
}

const PANELS: Record<string, (random: Random) => Panel> = {
  cm5: running, cm2: flickering, ibm7094: panelOf7094, reader_ibm711: panelOf711, printer_ibm716: panelOf716,
};

/** The panel of that model, if it has one. */
export const panelOf = (model: string, random: Random = Math.random): Panel | null => PANELS[model]?.(random) ?? null;
/** Whether the hall keeps this machine's panel running: it is on, though nobody can use it. */
export const hasPanel = (id: string) => id in PANELS;
