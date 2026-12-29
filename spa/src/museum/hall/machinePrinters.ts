// The printers that belong to a machine and not to the office: which model prints for which station,
// and on what paper. What they printed comes from /prints/<station> (docs/lab/MACHINE-PRINTERS.md).
import { A4_WIDE, FANFOLD, FANFOLD_128, LETTER, NARROW, ROLL, WIDE_BARS, WIDE_RULED, type Form } from './forms';

/** A recording of printers/kits, `rate` times as fast; duller than `lid` hertz behind a cover. */
export interface PrinterSound { kit: string; rate?: number; level?: number; lid?: number }

interface Common {
  /** Whose printouts these are: `<station>`, or `<station>.<printer>` for a machine's second printer. */
  station: string;
  /** The machine of the hall that has the paper, and the model that stands with it if the paper is on that. */
  machine: string;
  joined?: string;
  /** The page prints on it, and no server is asked. */
  local?: true;
  /** The stations whose users are told that their paper has come. */
  users: string[];
  form: Form;
  /** Said to whoever sits at the machine, and to those who stand in the room. */
  notes: [string, string];
}
interface Heard extends Common {
  /** What it sounds like (docs/lab/PRINTER-SOUNDS.md). */
  sound: PrinterSound;
}
/** Its mesh `paper` shows the end of a web that runs out of a slot, `out` long, so many inches a second. */
export interface RollPrinter extends Heard {
  kind: 'roll';
  out: number;
  speed: number;
  /** The paper hangs from the slot, with the top of a page at it. */
  down?: true;
  /** Of pages that are pictures: how far from the slot what was printed last stands. The printer's cover hides
   *  what is nearer, and the doors over the holes the ends of the lines that are further up. */
  clear?: number;
}
/** Its mesh `paper` is the last sheet in a tray. */
interface TrayPrinter extends Heard {
  kind: 'tray';
  /** The top of a page comes out first and lies nearest to who stands in front. */
  turned?: true;
}
/** A printing terminal: the machine's console, line by line. The paper is `high` long, with the last line
 *  `under` above its foot. It is the machine's mesh `paper`, or a part of the picture of the model that stands
 *  with it: `area` of that from the top left, as shares. */
export interface ConsolePrinter extends Heard { kind: 'console'; area?: [number, number, number, number]; high: number; under: number }
/** A printout that is laid on the machine's table, `at` a place on it, in metres from the middle of its foot. It is
 *  not the server that has it, but the page. */
export interface DeskPrinter extends Common { kind: 'desk'; local: true; at: [number, number, number]; turn: number }
export type HeardPrinter = RollPrinter | TrayPrinter | ConsolePrinter;
export type MachinePrinter = HeardPrinter | DeskPrinter;

const inches = (millimetres: number) => (millimetres / 25.4) * 100;

export const MACHINE_PRINTERS: MachinePrinter[] = [
  {
    kind: 'roll',
    station: 'crayconsole',
    machine: 'gould5000',
    users: ['crayconsole', 'craystation'],
    form: ROLL,
    out: Math.round(inches(420)),
    speed: 1200 / 60 / 6,
    sound: { kit: 'motor', level: 0.5 },
    notes: ['Your printout is on the Gould printer by the wall', 'The CRAY is printing on the Gould printer'],
  },
  {
    kind: 'console',
    station: 'vax43bsd',
    machine: 'vax43bsd',
    joined: 'la120',
    users: [],
    form: WIDE_BARS,
    area: [0, 0, 1, 1],
    high: inches(387.4),
    under: 100,
    sound: { kit: 'serial', rate: 1.25 },
    notes: ['', ''],
  },
  {
    kind: 'console',
    station: 'its',
    machine: 'its',
    joined: 'la36',
    users: [],
    form: WIDE_RULED,
    area: [6 / 2048, 6 / 2048, 1776 / 2048, 1231 / 2048],
    high: inches(262),
    under: inches(28),
    sound: { kit: 'serial', rate: 0.85 },
    notes: ['', ''],
  },
  {
    kind: 'roll',
    station: 'mvs38',
    machine: 'ibm3211',
    users: ['mvs38'],
    form: FANFOLD,
    out: Math.round(inches(340)),
    speed: 2000 / 60 / 6,
    sound: { kit: 'line2200', rate: 0.9, level: 1.2, lid: 3500 },
    notes: ['Your job is on the 3211 printer', 'The 3211 is printing a job from MVS'],
  },
  {
    kind: 'roll',
    station: 'cdc6600',
    machine: 'cdc501',
    users: ['cdc6600'],
    form: FANFOLD,
    out: Math.round(inches(325.5)),
    speed: 1000 / 60 / 6,
    sound: { kit: 'line1100', rate: 0.9, level: 1.2, lid: 5000 },
    notes: ['Your printout is on the 501 printer', 'The CDC 6600 is printing on its 501'],
  },
  {
    kind: 'roll',
    station: 'besm6',
    machine: 'acpu128',
    users: ['besm6'],
    form: FANFOLD_128,
    out: Math.round(inches(428)),
    speed: 1.2,
    down: true,
    sound: { kit: 'line430', rate: 0.95, level: 1.2 },
    notes: ['Your listing is on the АЦПУ-128 printer', 'The BESM-6 is printing on its АЦПУ-128'],
  },
  {
    kind: 'console',
    station: 'besm6.consul',
    machine: 'consul254',
    users: [],
    form: A4_WIDE,
    high: inches(223),
    under: 12,
    sound: { kit: 'typebars' },
    notes: ['', ''],
  },
  {
    kind: 'roll',
    station: 'c64',
    machine: 'c64',
    joined: 'mps803',
    users: ['c64'],
    form: NARROW,
    out: Math.round(inches(267.8)),
    speed: 1,
    clear: inches(10),
    sound: { kit: 'starlc10', rate: 0.88 },
    notes: ['Your page is on the MPS-803 printer', 'The Commodore 64 is printing on its MPS-803'],
  },
  {
    kind: 'roll',
    station: 'cbm8032',
    machine: 'cbm8032',
    joined: 'cbm4022',
    users: ['cbm8032'],
    form: NARROW,
    out: Math.round(inches(279.4)),
    speed: 1,
    clear: inches(10),
    sound: { kit: 'matrix80' },
    notes: ['Your page is on the CBM 4022 printer', 'The CBM 8032 is printing on its CBM 4022'],
  },
  {
    kind: 'roll',
    station: 'macsys1',
    machine: 'macsys1',
    joined: 'imagewriter',
    users: ['macsys1'],
    form: NARROW,
    out: Math.round(inches(252)),
    speed: 1,
    clear: inches(31),
    sound: { kit: 'matrix120' },
    notes: ['Your page is on the ImageWriter', 'The Macintosh is printing on the ImageWriter'],
  },
  {
    kind: 'tray',
    station: 'star',
    machine: 'xerox8044',
    users: ['star'],
    form: LETTER,
    sound: { kit: 'laser', rate: 0.9, level: 0.7 },
    notes: ['Your document is in the tray of the laser printer', 'The Star is printing on the laser printer'],
  },
  {
    kind: 'tray',
    station: 'alto',
    machine: 'xeroxdover',
    users: ['alto'],
    form: LETTER,
    sound: { kit: 'laser' },
    notes: ['Your page is in the tray of the Dover, the big laser printer', 'The Alto is printing on its Dover'],
  },
  {
    kind: 'tray',
    station: 'perq',
    machine: 'perq',
    joined: 'lbpcx',
    users: ['perq'],
    form: LETTER,
    turned: true,
    sound: { kit: 'smalllaser', level: 0.7 },
    notes: ['Your page is in the tray of the laser printer beside you', 'The PERQ has printed a page'],
  },
  {
    kind: 'desk',
    local: true,
    station: 'ibm7094',
    machine: 'ibm7094',
    users: ['ibm7094'],
    form: FANFOLD,
    at: [-0.4, 0.737, 0.335],
    turn: 0.05,
    notes: ['Your listing is on the console’s table', ''],
  },
  {
    kind: 'console',
    local: true,
    station: 'ibm716',
    machine: 'printer_ibm716',
    users: [],
    form: FANFOLD,
    high: inches(330),
    under: inches(12),
    sound: { kit: 'line430', rate: 0.75 },
    notes: ['', ''],
  },
];

/** Those that print where they stand. A listing on a table was brought there. */
export const HEARD_PRINTERS = MACHINE_PRINTERS.filter((printer): printer is HeardPrinter => printer.kind !== 'desk');
