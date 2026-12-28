// The one IBM 7094 of the page: its queue of jobs, what its lamps show and what it printed. It is there only while a
// visitor is near it (useBatchMachine.ts); the emulator runs in a worker of its own.
import type { End, Task, Told } from './batch';
import { deckOf, JOBS, type Job } from './jobs';
import { CYCLES_S } from './machine';

/** The operator hangs the next tapes. */
const BETWEEN_MS = 7000;

export interface Listing { id: string; name: string; text: string; end: End; own: boolean }
export interface Status {
  /** `failed`: it could not be loaded. */
  phase: 'off' | 'loading' | 'running' | 'between' | 'failed';
  job: Job | null;
  seconds: number;
  /** The last lines on the printer at the console. */
  log: string[];
  /** All that is on the paper of the 716, whichever job it was. */
  paper: string;
  listing: Listing | null;
}
type Port = Pick<Worker, 'postMessage' | 'terminate' | 'onmessage' | 'onerror'>;
const LOG_LINES = 4;
/** Lines of the 716 that are kept, some pages. After a job the operator moves the paper on by the blank ones, until what
 *  is printed comes out from under the hood. */
const [KEPT, BLANK] = [300, 26];

export class Computer {
  private worker: Port | null = null;
  private listeners = new Set<() => void>();
  private status: Status = { phase: 'off', job: null, seconds: 0, log: [], paper: '', listing: null };
  private next = 0;
  private run = 0;
  private timer: ReturnType<typeof setTimeout> | undefined;
  /** What the lamps show, and how many times that has changed. */
  lamps: Uint32Array | null = null;
  looks = 0;
  /** Lines printed since the page was opened. */
  lines = 0;
  private paper: string[] = [];
  /** Those of the job on the machine. */
  private heard = 0;

  constructor(private make: () => Port, private jobs: Job[] = JOBS) {}

  subscribe = (listener: () => void) => {
    this.listeners.add(listener);
    return () => { this.listeners.delete(listener); };
  };
  snapshot = () => this.status;

  private set(change: Partial<Status>) {
    this.status = { ...this.status, ...change };
    for (const listener of this.listeners) listener();
  }
  private show(state: Uint32Array | null) {
    this.lamps = state;
    this.looks += 1;
  }

  private print(log: string[]) {
    if (log.length <= this.heard) return;
    const fresh = log.slice(this.heard);
    this.heard = log.length;
    this.feed(fresh);
  }
  private feed(fresh: string[]) {
    this.lines += fresh.length;
    this.paper = [...this.paper, ...fresh].slice(-KEPT);
    this.set({ paper: this.paper.join('\n') });
  }

  /** Switches it on, with the job it had, from the start of that. */
  start() {
    if (this.worker) return;
    this.worker = this.make();
    this.worker.onmessage = ({ data }: MessageEvent<Told>) => this.hear(data);
    this.worker.onerror = () => this.fail('its worker did not start');
    this.load(this.status.job ?? this.jobs[this.next]);
  }

  stop() {
    if (!this.worker) return;
    clearTimeout(this.timer);
    this.worker.terminate();
    this.worker = null;
    this.show(null);
    // A job that has ended is not run again.
    this.set({ phase: 'off', seconds: 0, log: [], ...(this.status.phase === 'between' ? { job: null } : {}) });
  }

  /** Runs a job now, in place of the one on the machine. */
  submit(job: Job) {
    const at = this.jobs.indexOf(job);
    if (at >= 0) this.next = at;
    this.set({ job });
    if (this.worker) this.load(job);
  }
  submitText(text: string) { this.submit({ key: 'own', name: 'Your program', about: '', cards: deckOf(text), own: true }); }

  private load(job: Job) {
    clearTimeout(this.timer);
    this.run += 1;
    this.heard = 0;
    if (!job.own) this.next = (this.jobs.indexOf(job) + 1) % this.jobs.length;
    this.set({ phase: 'loading', job, seconds: 0, log: [] });
    const task: Task = { run: this.run, cards: job.cards, own: job.own === true };
    this.worker?.postMessage(task);
  }

  private fail(why: string) {
    console.warn('[museum]', `the IBM 7094: ${why}`);
    clearTimeout(this.timer);
    this.worker?.terminate();
    this.worker = null;
    this.show(null);
    this.set({ phase: 'failed' });
  }

  private hear(told: Told) {
    if (told.run !== this.run || !this.worker) return;
    if (told.kind === 'failed') { this.fail(told.why); return; }
    this.show(told.state);
    if (told.log.some(Boolean)) this.print(told.log);
    const [seconds, log] = [Math.floor(told.state[0] / CYCLES_S), told.log.map((line) => line.trim()).filter(Boolean).slice(-LOG_LINES)];
    if (told.kind === 'lamps') {
      const { status } = this;
      if (status.phase !== 'running' || status.seconds !== seconds || status.log.join() !== log.join()) this.set({ phase: 'running', seconds, log });
      return;
    }
    const job = this.status.job!;
    this.feed(Array.from({ length: BLANK }, () => ''));
    this.set({
      phase: 'between', seconds, log,
      listing: { id: `${Date.now().toString(36)}-${told.run}`, name: job.name, text: told.listing, end: told.end, own: job.own === true },
    });
    this.timer = setTimeout(() => this.load(this.jobs[this.next]), BETWEEN_MS);
  }
}

export const computer = new Computer(() => new Worker(new URL('./batch.worker.ts', import.meta.url), { type: 'module' }));
