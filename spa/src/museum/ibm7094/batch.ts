// One job on the IBM 7094 at the real machine's pace. The worker (batch.worker.ts) gives it the time.
import { CYCLES_S, isDone, Machine, type System } from './machine';

/** A visitor's program may have no end, or print for ever: the operator stopped such a job. */
const MOST_S = 180;
const MOST_WRITTEN = 200_000;

/** `done`: it ran to its end, though that may have been an error of its own. `halted`: the system waits for an operator. */
export type End = 'done' | 'halted' | 'time' | 'paper';
export interface Task { run: number; cards: string[]; own: boolean }
export type Told =
  | { kind: 'lamps'; run: number; state: Uint32Array; log: string[] }
  | { kind: 'end'; run: number; end: End; listing: string; state: Uint32Array; log: string[] }
  | { kind: 'failed'; run: number; why: string };

export class Batch {
  private constructor(private machine: Machine, private task: Task) {}

  static async load(system: System, task: Task, today = new Date()) { return new Batch(await Machine.load(system, task.cards, today), task); }

  /** Goes on for so many seconds, and tells what there is to see then. */
  go(seconds: number): Told {
    const { machine, task: { run, own } } = this;
    const ended = machine.step(Math.round(seconds * CYCLES_S));
    const [state, log] = [machine.state(), machine.log()];
    const end: End | null = ended ? isDone(log) ? 'done' : 'halted'
      : own && state[0] > MOST_S * CYCLES_S ? 'time' : own && machine.written > MOST_WRITTEN ? 'paper' : null;
    return end ? { kind: 'end', run, end, listing: machine.listing(), state, log } : { kind: 'lamps', run, state, log };
  }
}
