// An IBM 7094 with IBSYS on its tapes, for one job: s709 as WebAssembly (scripts/ibm7094/), which goes on by so
// many of the machine's own cycles at a time.
import { printed, punched, recordsOf, TAPE_MARK, tapeOf } from './code';
import { Files } from './files';

/** A cycle takes 2 microseconds. */
export const CYCLES_S = 500_000;
/** What kh_state() in scripts/ibm7094/kh.c gives. */
const WORDS = 96;
const two = (n: number) => String(n).padStart(2, '0');
const [LISTING, LOG] = ['listing.bcd', 'printlog.lst'];
/** The tape units of channel A as IBSYS wants them, from 2 on; the system itself is on A1. */
const TAPES = { a2r: 'library.bin', a3: 'cards.bcd', a4: LISTING, a5: 'u1.bin', a6: 'u3.bin', a7: 'u2.bin', a8: 'punch.bin', a9: 'u4.bin', a10: 'check.bin' };
/** The operator's cards in the 711: IBSYS reads its control cards there until $TAPE sends it to tape A3. The machine's
 *  calendar has two figures for the year; here it is always 1962. */
const operator = (today: Date) => [
  `$DATE          ${two(today.getMonth() + 1)}${two(today.getDate())}62`, '$*             JOBS ARE ON A3, LISTINGS ON A4', '$TAPE',
];
export const CARDS = 3;
/** Sense switch 1 down: control cards come from the card reader. */
const CARDS_FIRST = 0o40;
/** Loads the first record of tape A1 and starts it, as the operator did with the LOAD TAPE key. */
const LOAD = 'ek 000000000000\nlt A1\ner 002000000003\nst\n';

interface Exports {
  memory: WebAssembly.Memory;
  _start: () => void;
  kh_step: (cycles: number) => number;
  kh_state: () => number;
  kh_switches: (six: number) => void;
}
export interface System { module: WebAssembly.Module; system: Uint8Array; library: Uint8Array }

export class Machine {
  private constructor(private files: Files, private run: Exports) {}

  static async load({ module, system, library }: System, deck: string[], today: Date): Promise<Machine> {
    const files = new Files({
      'system.bin': system,
      'library.bin': library,
      'cards.bcd': tapeOf([...deck, TAPE_MARK, '$IBSYS', '$STOP']),
      'reader.cbn': punched(operator(today)),
      'go.cmd': new TextEncoder().encode(LOAD),
    }, ['s709', '-cgo.cmd', '-m7094', '-p', 'r=reader.cbn', 'p=print', 'u=punch', 'a1r=system.bin',
      ...Object.entries(TAPES).map(([unit, name]) => `${unit}=${name}`)]);
    const { exports } = await WebAssembly.instantiate(module, { wasi_snapshot_preview1: files.imports() });
    const run = exports as unknown as Exports;
    files.memory = run.memory;
    run._start();
    run.kh_switches(CARDS_FIRST);
    return new Machine(files, run);
  }

  /** Goes on for so many cycles; true once the machine has come to a stop. */
  step(cycles: number) { return this.run.kh_step(cycles) !== 0; }

  /** What its lamps and tapes show now. */
  state() { return new Uint32Array(this.run.memory.buffer, this.run.kh_state(), WORDS).slice(); }

  /** What the machine told its operator, on the 716 beside the console: its lines down to the last with something on it.
   *  Where it went on to the next form there are two blank ones. */
  log() { return new TextDecoder().decode(this.files.read(LOG)).replace(/\f/g, '\n\n').replace(/\r/g, '').trimEnd().split('\n').map((line) => line.trimEnd()); }

  /** How much is written on the tape for the printer, in characters. */
  get written() { return this.files.size(LISTING); }
  listing() { return printed(recordsOf(this.files.read(LISTING))); }
}

/** Whether the system came to the end of its work by itself. */
export const isDone = (log: string[]) => log.some((line) => line.startsWith('END OF JOBS'));
