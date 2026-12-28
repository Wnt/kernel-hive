import { beforeAll, expect, test, vi } from 'vitest';
import { Batch, type Task, type Told } from './batch';
import { printed, recordsOf, TAPE_MARK, tapeOf } from './code';
import { Computer } from './computer';
import { deckOf, JOBS, SAMPLE } from './jobs';
import { isLampLit } from './lamps';
import type { System } from './machine';

const { readFileSync } = await import('node:fs' as string) as { readFileSync: (at: URL) => Uint8Array<ArrayBuffer> };
const file = (name: string) => new Response(new Blob([readFileSync(new URL(name, import.meta.url))]).stream()
  .pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
let system: System;
beforeAll(async () => {
  system = {
    module: await WebAssembly.compile(await file('./s709.gz.bin')),
    system: new Uint8Array(await file('./tapes/asys1.gz.bin')), library: new Uint8Array(await file('./tapes/asys8.gz.bin')),
  };
});
const DAY = new Date(2026, 11, 28);
/** Runs a job as fast as this computer can, and gives the end and all the states on the way. */
async function run(cards: string[], own = true) {
  const batch = await Batch.load(system, { run: 1, cards, own }, DAY);
  const states: Uint32Array[] = [];
  for (let i = 0; i < 9000; i += 1) {
    const told = batch.go(0.1);
    if (told.kind === 'failed') throw new Error(told.why);
    states.push(told.state);
    if (told.kind === 'end') return { ...told, states };
  }
  throw new Error('it has no end');
}

test('cards go to tape and back', () => {
  const tape = tapeOf(['      X = (3.5*Y)/2', TAPE_MARK]);
  expect(tape).toHaveLength(85);
  expect(recordsOf(tape)[0].trimEnd()).toBe('      X = (3.5*Y)/2');
});

test('the first character of a line moves the paper', () => {
  expect(printed([' ONE', '0TWO', '1PAGE', '+    X', '-THREE'])).toBe('ONE\n\nTWO\fPAGEX\n\n\nTHREE');
});

test('a program typed in any way gets its columns', () => {
  const deck = deckOf('do 10 i = 1, 3\n10 write (6,20) i\n20 format (1x, i5)\nCALL EXIT\nc a word\n     1 + 2\n\n$DATA\n 2.5\n');
  expect(deck.slice(4)).toEqual([
    '      DO 10 I = 1, 3', '10    WRITE (6,20) I', '20    FORMAT (1X, I5)', '      CALL EXIT', 'C A WORD', '     1 + 2', '      END', '$DATA', ' 2.5',
  ]);
  const long = deckOf(`X = ${'A + '.repeat(30)}B`).slice(4, -1);
  expect(long.length).toBeGreaterThan(1);
  expect(long.every((card, i) => card.length <= 72 && (!i || card.startsWith('     1')))).toBe(true);
  expect(deckOf('$JOB           MINE\n$EXECUTE       IBJOB')[0]).toBe('$JOB           MINE');
});

test.each(JOBS.map((job) => [job.name, job] as const))('%s runs without an error', async (_, { cards }) => {
  const { end, listing } = await run(cards, false);
  expect(end).toBe('done');
  expect(listing).not.toMatch(/SOURCE ERROR|SUPPRESSED|ERROR TRACE/);
}, 30_000);

test('the sample prints its square roots, in the time a real machine took', async () => {
  const { end, listing, states } = await run(deckOf(SAMPLE));
  expect(end).toBe('done');
  expect(listing).toMatch(/ 2 {3}1\.41421/);
  const seconds = states[states.length - 1][0] / 500_000;
  expect(seconds).toBeGreaterThan(30);
  expect(seconds).toBeLessThan(90);
  const share = (lamp: string) => states.filter((state) => isLampLit(lamp, state)).length / states.length;
  // The tapes are used one at a time, and the counter counts.
  expect(share('drive_1_selected')).toBeGreaterThan(0.2);
  expect(states.every((state) => [1, 2, 3].filter((n) => isLampLit(`drive_${n}_selected`, state)).length < 2)).toBe(true);
  for (const lamp of ['counter_35', 'accumulator_35', 'storage_1', 'mq_20', 'index_a_17', 'instruction_9', 'channel_busy_a']) {
    expect(share(lamp), lamp).toBeGreaterThan(0.02);
    expect(share(lamp), lamp).toBeLessThan(0.98);
  }
  expect(share('automatic')).toBeGreaterThan(0.9);
  expect(share('divide_check') + share('io_check') + share('unmarked')).toBe(0);
}, 30_000);

test('the compiler finds the errors of a wrong program', async () => {
  const { end, listing } = await run(deckOf('X = (3 +\nGO TO 77'));
  expect(end).toBe('done');
  expect(listing).toContain('PARENTHESES DO NOT BALANCE');
}, 30_000);

test('a program without an end is stopped, and one that prints for ever too', async () => {
  const endless = await run(deckOf('2 X = X + 1.0\nGO TO 2'));
  expect(endless.end).toBe('time');
  expect(endless.listing).toContain('GO TO 2');
  expect((await run(deckOf('2 WRITE (6,1) X\n1 FORMAT (1X, F9.1)\nGO TO 2'))).end).toBe('paper');
}, 30_000);

test('the queue goes on by itself, and a visitor goes first', () => {
  vi.useFakeTimers();
  const sent: Task[] = [];
  const port = { postMessage: (task: Task) => sent.push(task), terminate: vi.fn(), onmessage: null as unknown as (event: { data: Told }) => void, onerror: null };
  const [a, b] = JOBS;
  const computer = new Computer(() => port as never, [a, b]);
  const end = (listing: string) => port.onmessage({ data: { kind: 'end', run: sent[sent.length - 1].run, end: 'done', listing, state: new Uint32Array(96), log: ['END OF JOBS  1'] } });
  computer.start();
  expect(sent.map(({ cards }) => cards)).toEqual([a.cards]);
  end('one');
  expect(computer.snapshot()).toMatchObject({ phase: 'between', listing: { text: 'one', own: false } });
  vi.runAllTimers();
  expect(sent[1].cards).toBe(b.cards);
  computer.submitText('END');
  expect(sent[2]).toMatchObject({ own: true });
  // What the job before it still says is not heard.
  port.onmessage({ data: { kind: 'lamps', run: sent[1].run, state: new Uint32Array(96), log: ['OLD'] } });
  expect(computer.snapshot().log).toEqual([]);
  computer.stop();
  expect(port.terminate).toHaveBeenCalled();
  expect(computer.lamps).toBeNull();
  computer.start(); // the visitor came back: the program they wrote is run after all
  expect(sent[3]).toMatchObject({ own: true });
  end('mine');
  vi.runAllTimers();
  expect(sent[4].cards).toBe(a.cards);
  vi.useRealTimers();
});
