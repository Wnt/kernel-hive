// The office printer's model (blender/hq/machines/m477/model.py): which of its nodes
// move and how, and where on it one can take hold of something. Millimetres in
// the model's own axes: x to the viewer's right, y up, z towards the viewer.
// Every name of a node is here. One the model does not have is left out.
import type { Travel } from './joint';
import type { Lying } from './loose';
import { A4 } from './sheet';

export type Three = [number, number, number];
interface XYZ { y: number; z: number }
export type JointName = 'front' | 'inner' | 'leaf' | 'rear' | 'tray2' | 'lid' | 'power' | 'latch' | 'back' | 'home' | 'help';

export const JOINTS: Record<JointName, { node: string; travel: Travel; speed?: number }> = {
  front: { node: 'panel_front_door', travel: { at: [0, 67.8, 236], axis: [1, 0, 0], deg: 90 } },
  // Behind the door: it stays up while the door is tray 1, and comes down with it to show the cartridges.
  inner: { node: 'front_door_inner', travel: { at: [0, 67.8, 236], axis: [1, 0, 0], deg: 90 } },
  // The end of tray 1, folded on the door until that is down.
  leaf: { node: 'tray1_leaf', travel: { at: [0, 236, 220], axis: [1, 0, 0], deg: 180 } },
  rear: { node: 'panel_rear_door', travel: { at: [0, 20, -236], axis: [1, 0, 0], deg: -90 } },
  tray2: { node: 'panel_paper_tray', travel: { move: [0, 0, 215] } },
  lid: { node: 'panel_scanner_lid', travel: { at: [0, 354, -216], axis: [1, 0, 0], deg: -58 } },
  power: { node: 'button_power', travel: { move: [0, 0, -1.5] }, speed: 30 },
  latch: { node: 'button_toner', travel: { move: [1.5, 0, 0] }, speed: 30 },
  back: { node: 'key_back', travel: { move: [0, -0.8, -0.5] }, speed: 30 },
  home: { node: 'key_home', travel: { move: [0, -0.8, -0.5] }, speed: 30 },
  help: { node: 'key_help', travel: { move: [0, -0.8, -0.5] }, speed: 30 },
};

/** A place on the printer to aim at. */
export interface Spot {
  name: string;
  /** Its corners while everything is shut. */
  low: Three;
  high: Three;
  /** The part it moves with. */
  on?: JointName;
  /** Parts of the station page's drawing (m477.json) that are here, the first one there is to use now counts. */
  parts?: string[];
  /** Turned about x, as the glass of the panel is. */
  tilt?: number;
  /** The button that goes down with it. */
  presses?: JointName;
  /** The part of it that shows while it is shut, where that is less than the whole. */
  shows?: [Three, Three];
  /** Only there while this flag of the printer holds. */
  when?: string;
}

/** How far the panel's glass leans back from lying flat. */
const PANEL_TILT = 0.588;
const key = (name: 'back' | 'home' | 'help', x: number): Spot => ({
  name, low: [x - 14, 352, 159.5], high: [x + 14, 357, 173.5], tilt: PANEL_TILT, parts: [`mini-key-${name}`], presses: name,
});

export const SPOTS: Spot[] = [
  key('back', -177.5), key('home', -144.7), key('help', -112.9),
  { name: 'panel', low: [-206, 369, 98], high: [-84, 373, 178], tilt: PANEL_TILT },
  // Between and round the three keys, where a finger that misses one lands.
  { name: 'panel', low: [-206, 349.5, 150], high: [-84, 353.5, 186], tilt: PANEL_TILT, shows: [[-206, 369, 98], [-84, 373, 178]] },
  { name: 'power', low: [145, 197, 226], high: [180, 217, 241], parts: ['power'], presses: 'power' },
  { name: 'latch', low: [-213, 209, 160], high: [-200, 239, 187], parts: ['front-door'], presses: 'latch' },
  { name: 'feeder', on: 'lid', low: [-95, 392, -165], high: [160, 416, 56], parts: ['feeder'] },
  { name: 'lid', on: 'lid', low: [-209, 354, -228], high: [211, 414, 96], parts: ['lid'] },
  { name: 'glass', low: [-108, 349, -148], high: [194, 354.5, 76], when: 'lidOpen' },
  { name: 'bin', low: [-146, 262, -10], high: [89, 300, 200], parts: ['bin'] },
  // Folded down as tray 1 the whole door is the tray, and what is behind it opens the printer.
  { name: 'folded', on: 'front', low: [-208, 67, 167], high: [208, 244, 238], parts: ['tray1'], when: 'doorTray1' },
  { name: 'inner', on: 'inner', low: [-190, 80, 170], high: [190, 240, 226], parts: ['front-door'], when: 'doorTray1' },
  { name: 'door', on: 'front', low: [-207, 160, 168], high: [207, 243, 237], parts: ['front-door'], shows: [[-207, 160, 215], [207, 243, 237]] },
  { name: 'tray1', on: 'front', low: [-207, 68, 168], high: [207, 160, 237], parts: ['tray1', 'front-door'], shows: [[-207, 68, 215], [207, 160, 237]] },
  { name: 'jamFront', low: [-105, 75, 150], high: [105, 130, 232], parts: ['jam-front'], when: 'jamFront' },
  { name: 'paper2', on: 'tray2', low: [-105, 45, -60], high: [105, 68, 205], parts: ['jam-tray2', 'paper2'], when: 'tray2Out' },
  { name: 'tray2', on: 'tray2', low: [-207, 5, -70], high: [207, 66, 237], parts: ['tray2'], shows: [[-207, 5, 215], [207, 66, 237]] },
  { name: 'jamRear', low: [-105, 60, -225], high: [105, 200, -165], parts: ['jam-rear'], when: 'jamRear' },
  { name: 'rear', on: 'rear', low: [-167, 20, -238], high: [138, 301, -200], parts: ['rear-door'] },
  // The pens on the table, each with room for a finger.
  { name: 'ball', low: [50, 0, 262], high: [79, 14, 414] },
  { name: 'marker', low: [79, 0, 262], high: [110, 20, 414] },
  { name: 'cord', low: [-185, 296, -245], high: [-150, 330, -210], parts: ['cord'] },
  // The case itself: nothing to use, but what is behind it is out of reach.
  { name: 'case', low: [-207, 0, -219], high: [207, 262, 167] },
  { name: 'case', low: [-207, 262, -219], high: [-148, 353, 100] },
  { name: 'case', low: [-207, 262, 100], high: [-90, 345, 236] },
  { name: 'case', low: [92, 262, -219], high: [207, 331, 207] },
  { name: 'case', low: [-207, 262, -219], high: [207, 331, -60] },
  { name: 'case', low: [-207, 326, -228], high: [211, 353, 96] },
];

/** A sheet that lies on a part which moves. */
export interface Placed extends Lying { on?: JointName }
/** Paper in the output bin, the lowest sheet: clear of the bin's own studs. */
export const IN_BIN: Lying = { at: [-28.5, 277.8, 137.5], dip: 0.1046, size: A4 };
export const IN_FEEDER: Placed = { at: [30, 395, -60], dip: 0.0923, size: [210, 240], on: 'lid' };
/** A sheet lies across the glass, the side that is scanned down. */
export const ON_GLASS: Lying = { at: [40, 354.8, -38], dip: 0, size: A4 };
export const IN_TRAY_2: Placed = { at: [0, 49, 72], dip: 0, size: [210, 262], on: 'tray2' };
/** On the front door folded down: tray 1. */
export const IN_TRAY_1: Placed = { at: [-14, 84.7, 388.5], dip: 0, size: A4 };
export const JAMMED: Record<string, Placed> = {
  jamFront: { at: [0, 100, 170], dip: 0.25, size: [210, 120] },
  jamTray2: { at: [12, 56, 130], dip: 0.18, size: [210, 200], on: 'tray2' },
  jamRear: { at: [0, 130, -205], dip: 1.25, size: [210, 130] },
};
/** Sheets taken out of the bin lie on the table before the printer. */
export const ON_TABLE: Lying = { at: [-70, 1.2, 397], dip: 0, size: A4 };
/** The slot above the bin, where a printed sheet comes out. */
export const SLOT_Z = -8;
/** Keeps a point of a loose sheet, `high` above the foot of its pile, out of the printer and the table.
 *  `glass`: the lid is up, and a sheet may lie under it. */
export function outOfPrinter(at: Float32Array, i: number, high: number, glass = false) {
  const [x, y, z] = [at[i], at[i + 1], at[i + 2]];
  if (Math.abs(x) > 209 || z > 236 || z < -230) {
    at[i + 1] = Math.max(y, 1 + high);
    return;
  }
  // Under the scanner, over the bin.
  const roof = z < 100 ? 324 : Infinity;
  if (x > -149 && x < 93 && y < (z < 100 ? 345 : 290 + high)) {
    const [, foot, middle] = IN_BIN.at;
    const floor = foot + (middle - z) * Math.tan(IN_BIN.dip) + high;
    if (y < floor - 45 && z > 190) at[i + 2] = 237; // before the front, not on it
    else at[i + 1] = Math.min(roof, Math.max(y, floor));
    return;
  }
  if (x > -149 && x < 93 && z >= 100) return;
  const top = z < 100 ? (glass ? ON_GLASS.at[1] : 414) : x < 0 ? 353 : 331;
  if (y >= top) return;
  if (y > top - 25) at[i + 1] = top;
  else if (z > 190) at[i + 2] = 237;
  else if (x > 0) at[i] = x > 150 ? 210 : 92;
  else at[i] = x < -178 ? -210 : -148;
}
/** How much nearer to the eye a sheet from the table is carried at a point: until all of it is before the
 *  printer or over its lid, whichever is less, or it would crumple at the front. One from the bin comes
 *  out under the scanner, and is left alone. */
export function carried(pile: 'bin' | 'pile' | 'glass', { y, z }: XYZ, eye: XYZ) {
  if (pile !== 'pile') return 0;
  const until = (short: number, by: number) => (short <= 0 ? 0 : by > 0.05 ? short / by : Infinity);
  return Math.min(500, until(390 - z, eye.z), until(450 - y, eye.y));
}
/** The LINE jack at the back. */
export const LINE_JACK: Three = [-168.8, 312, -219];
/** The glass of the panel and what its three keys take below it. */
export const PANEL_VIEW: { points: Three[]; normal: Three } = {
  points: [[-203, 391, 110], [-87, 391, 110], [-203, 347, 176], [-87, 347, 176]],
  normal: [0, 0.832, 0.555],
};
