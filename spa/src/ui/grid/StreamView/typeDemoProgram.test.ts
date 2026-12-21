import { describe, expect, it } from 'vitest';
import type { DemoProgram, KeyChord } from '../../../types';
import {
  DEMO_CHUNK_CHARS, DEMO_ENTER_DELAY_MS, DEMO_LINE_DELAY_MS, DEMO_PER_CHAR_MS, LAUNCHER_KEY_DELAY_MS,
  applyKeyboard, typeDemoProgram, typeLauncher,
} from './typeDemoProgram';
import { demoProgramFor, launchersFor } from '../../../data/demoPrograms';
import { keyboardFor } from '../../../data/keyboards';

const PROGRAM: DemoProgram = {
  label: 'Type in a demo program',
  lines: ['10 MODE 1', '20 PRINT "HI"'],
  runCommand: 'RUN',
};

function recorder() {
  const typed: string[] = [];
  const waits: number[] = [];
  return {
    typed,
    waits,
    // A line arrives in DEMO_CHUNK_CHARS-sized calls; the recorder joins them
    // back into lines at each newline so the tests read like the listing.
    handle: {
      typeText: (t: string) => {
        if (t === '\n' || typed.length === 0 || typed[typed.length - 1] === '\n') typed.push(t);
        else typed[typed.length - 1] += t;
      },
    },
    sleep: async (ms: number) => { waits.push(ms); },
  };
}

describe('typeDemoProgram', () => {
  it('types one line per call, each committed by a SEPARATE newline', async () => {
    const r = recorder();
    await typeDemoProgram({ program: PROGRAM, handle: r.handle, sleep: r.sleep });
    // The ENTER is its own call so it can be followed by a longer settle than
    // the inter-line pace: the guest tokenises the line it just received.
    expect(r.typed.slice(0, 4)).toEqual(['10 MODE 1', '\n', '20 PRINT "HI"', '\n']);
  });

  it('types the run command LAST and WITHOUT a newline — ENTER is the visitor\'s', async () => {
    const r = recorder();
    const done = await typeDemoProgram({ program: PROGRAM, handle: r.handle, sleep: r.sleep });
    expect(done).toBe(true);
    expect(r.typed[r.typed.length - 1]).toBe('RUN');
    expect(r.typed.join('')).not.toMatch(/RUN\n/);
  });

  it('paces the guest with one delay per line', async () => {
    const r = recorder();
    await typeDemoProgram({
      program: PROGRAM, handle: r.handle, sleep: r.sleep,
      delayMs: 42, enterDelayMs: 99, perCharMs: 0,
    });
    // perCharMs 0 makes every chunk wait 0; what remains is the line pace and
    // the ENTER settle, once per line, then the run command's chunk.
    expect(r.waits.filter((w) => w !== 0)).toEqual([42, 99, 42, 99]);
  });

  it('defaults the pacing to the named constant', async () => {
    const r = recorder();
    await typeDemoProgram({ program: PROGRAM, handle: r.handle, sleep: r.sleep });
    // Every character is paid for at DEMO_PER_CHAR_MS across the chunks, plus
    // one line pace and one ENTER settle per line; the run command is chunked
    // the same way. Compare totals, not the chunk boundaries.
    const chars = PROGRAM.lines.join('').length + PROGRAM.runCommand.length;
    const total = chars * DEMO_PER_CHAR_MS + PROGRAM.lines.length * (DEMO_LINE_DELAY_MS + DEMO_ENTER_DELAY_MS);
    expect(r.waits.reduce((a, b) => a + b, 0)).toBe(total);
    expect(Math.max(...r.waits)).toBeLessThanOrEqual(Math.max(DEMO_ENTER_DELAY_MS, DEMO_CHUNK_CHARS * DEMO_PER_CHAR_MS));
    expect(DEMO_LINE_DELAY_MS).toBeGreaterThan(0);
    // The post-ENTER settle must be the longer of the two, or the next line's
    // first character lands while BASIC is still tokenising and is lost.
    expect(DEMO_ENTER_DELAY_MS).toBeGreaterThan(DEMO_LINE_DELAY_MS);
  });

  it('honours a tile-declared perCharMs over the fleet default', async () => {
    // vic20 paces 80 ms hold + 80 ms gap, so its characters reach the guest at
    // half the fleet default's assumed rate. Waiting the default would submit
    // each line before the previous one finished arriving.
    const slow: DemoProgram = { ...PROGRAM, perCharMs: 170 };
    const r = recorder();
    await typeDemoProgram({ program: slow, handle: r.handle, sleep: r.sleep });
    // The first line's chunk waits add up to its length at the tile's rate,
    // before the line pace; the run command's chunks end the run.
    const firstLineChunks = Math.ceil(PROGRAM.lines[0].length / DEMO_CHUNK_CHARS);
    expect(r.waits.slice(0, firstLineChunks).reduce((a, b) => a + b, 0)).toBe(PROGRAM.lines[0].length * 170);
    const runChunks = Math.ceil(PROGRAM.runCommand.length / DEMO_CHUNK_CHARS);
    expect(r.waits.slice(-runChunks).reduce((a, b) => a + b, 0)).toBe(PROGRAM.runCommand.length * 170);
  });

  it('waits for a disk interpreter before sending the next line', async () => {
    const events: (string | number)[] = [];
    await typeDemoProgram({
      program: { label: 'CP/M demo', lines: ['MBASIC', '10 PRINT 1'], runCommand: 'RUN', enterDelayMs: [4000] },
      handle: { typeText: (text) => { events.push(text); } },
      sleep: async (ms) => { events.push(ms); },
    });
    const enter = events.indexOf('\n');
    expect(events.slice(enter, enter + 3)).toEqual(['\n', 4000, '1']);
    expect(events.filter((event) => event === 4000)).toHaveLength(1);
    expect(events.filter((event) => event === DEMO_ENTER_DELAY_MS)).toHaveLength(1);
  });

  it('lets an explicit perCharMs argument override even a tile-declared one', async () => {
    const r = recorder();
    await typeDemoProgram({
      program: { ...PROGRAM, perCharMs: 170 }, handle: r.handle, sleep: r.sleep,
      delayMs: 1, enterDelayMs: 1, perCharMs: 0,
    });
    // perCharMs 0 wins over the tile's 170: every chunk wait is 0.
    expect(r.waits.filter((w) => w !== 0)).toEqual([1, 1, 1, 1]);
  });

  it('stops mid-listing when cancelled and never sends the run command', async () => {
    const r = recorder();
    const done = await typeDemoProgram({
      program: PROGRAM, handle: r.handle, sleep: r.sleep,
      cancelled: () => r.typed.length >= 1,
    });
    expect(done).toBe(false);
    // Cancelled after the first chunk of the first line: nothing else, and
    // never the run command.
    expect(r.typed).toEqual(['1']);
  });

  it('sends a bare ENTER for an empty line and never types an empty string', async () => {
    // bootOS's `enter` command reads hex lines until it receives an EMPTY one,
    // so a listing that types a program must be able to say "just ENTER here".
    const hex: DemoProgram = {
      label: 'x',
      lines: ['enter', 'cd 20', '', 'nop'],
      runCommand: 'nop',
    };
    const r = recorder();
    await typeDemoProgram({
      program: hex, handle: r.handle, sleep: r.sleep,
      delayMs: 42, enterDelayMs: 99, perCharMs: 0,
    });
    expect(r.typed).toEqual(['enter', '\n', 'cd 20', '\n', '\n', 'nop', '\n', 'nop']);
    expect(r.typed).not.toContain('');
    // The empty line costs only its ENTER settle: no chunk wait, no line pace.
    expect(r.waits.filter((w) => w !== 0)).toEqual([42, 99, 42, 99, 99, 42, 99]);
    // The empty line costs only the post-ENTER settle: there was nothing to pace.

  });

  it('is content-agnostic: any listing length works', async () => {
    const long: DemoProgram = {
      label: 'x',
      lines: Array.from({ length: 25 }, (_, i) => `${(i + 1) * 10} REM LINE`),
      runCommand: 'RUN',
    };
    const r = recorder();
    await typeDemoProgram({ program: long, handle: r.handle, sleep: r.sleep });
    expect(r.typed).toHaveLength(25 * 2 + 1);
  });
});

describe('registry-declared demo programs', () => {
  it('offers the listing for amstradcpc and nothing for a tile without one', () => {
    const cpc = demoProgramFor('amstradcpc');
    expect(cpc?.label).toBeTruthy();
    expect(cpc?.runCommand.trim()).toBeTruthy();
    expect(cpc?.runCommand).not.toContain('\n');
    expect(cpc?.lines.length).toBeGreaterThan(0);
    // Every line must be its own BASIC statement line — no embedded newlines.
    for (const line of cpc?.lines ?? []) expect(line).not.toContain('\n');
    expect(demoProgramFor('solaris')).toBeUndefined();
  });

  it('declares only characters typeText can key in (ASCII)', () => {
    const cpc = demoProgramFor('amstradcpc');
    for (const line of cpc?.lines ?? []) expect(line).toMatch(/^[\x20-\x7e]+$/);
    expect(cpc?.runCommand).toMatch(/^[\x20-\x7e]+$/);
  });

  it('rewrites a listing through the guest keyboard, run command included', async () => {
    // The MPF-II puts '=' on Shift+O and '(' on Shift+8 (a PC's Shift+8 is '*').
    const kb = { charMap: { '=': 'O', '(': '*', ')': '(', '*': ')' } } as const;
    const r = recorder();
    await typeDemoProgram({
      program: { label: 'x', lines: ['20 hcolor=int(rnd(1)*8)'], runCommand: 'run(1)' },
      handle: r.handle, sleep: r.sleep, keyboard: kb, perCharMs: 0,
    });
    expect(r.typed[0]).toBe('20 hcolorOint*rnd*1()8(');
    expect(r.typed[r.typed.length - 1]).toBe('run*1(');
  });

  it('sends letters unshifted on an upper-case-only machine', () => {
    // Its shifted letter row is punctuation: typing "PRINT" as Shift+p reached
    // the real MPF-II as "+", so upper case must go down as lower case.
    expect(applyKeyboard('PRINT A$', { letterCase: 'upper-only' })).toBe('print a$');
  });

  it('applies the char map after the case rule, not before', () => {
    // '=' must still translate when it arrives beside down-cased letters.
    const kb = { charMap: { '=': 'O' }, letterCase: 'upper-only' } as const;
    // 'O' is the ESCAPE character here, so a literal 'O' in the listing must not
    // be re-translated into itself twice or the map would be order-sensitive.
    expect(applyKeyboard('A=1', kb)).toBe('aO1');
  });

  it('leaves text untouched when a tile declares no keyboard', () => {
    expect(applyKeyboard('10 hcolor=3', undefined)).toBe('10 hcolor=3');
  });

  it('mpf2 declares a keyboard covering every character its layout moves', () => {
    const p = demoProgramFor('mpf2');
    const kb = keyboardFor('mpf2');
    expect(p).toBeDefined();
    expect(kb).toBeDefined();
    const listing = [...p!.lines, p!.runCommand].join('');
    for (const ch of '=-+()*') {
      if (listing.includes(ch)) expect(kb!.charMap?.[ch]).toBeDefined();
    }
  });
});

describe('typeLauncher', () => {
  const RUN_BOX: readonly KeyChord[] = [[0x1d, 0x01], [0x13]];
  const LAUNCHER = { label: 'Flight', chords: RUN_BOX, command: 'flight' };

  function keys() {
    const events: string[] = [];
    const waits: number[] = [];
    return {
      events,
      waits,
      handle: {
        typeText: (t: string) => { events.push(t === '\n' ? 'ENTER' : `char ${t}`); },
        typeChord: (c: KeyChord) => { events.push(`chord ${c.join('+')}`); },
      },
      sleep: async (ms: number) => { waits.push(ms); },
    };
  }

  it('opens the command box, types the command one character per call, then ENTER', async () => {
    const k = keys();
    expect(await typeLauncher({ launcher: LAUNCHER, handle: k.handle, sleep: k.sleep })).toBe(true);
    expect(k.events).toEqual([
      'chord 29+1', 'chord 19',
      'char f', 'char l', 'char i', 'char g', 'char h', 'char t',
      'ENTER',
    ]);
  });

  it('waits for the guest after every chord, and a line pause before ENTER', async () => {
    const k = keys();
    await typeLauncher({ launcher: { ...LAUNCHER, keyDelayMs: 1500, perCharMs: 90 }, handle: k.handle, sleep: k.sleep });
    expect(k.waits).toEqual([1500, 1500, 90, 90, 90, 90, 90, 90, DEMO_LINE_DELAY_MS]);
    const d = keys();
    await typeLauncher({ launcher: LAUNCHER, handle: d.handle, sleep: d.sleep });
    expect(d.waits.slice(0, 3)).toEqual([LAUNCHER_KEY_DELAY_MS, LAUNCHER_KEY_DELAY_MS, DEMO_PER_CHAR_MS]);
  });

  it('sends nothing more once cancelled, the ENTER included', async () => {
    const k = keys();
    let n = 0;
    const done = await typeLauncher({ launcher: LAUNCHER, handle: k.handle, sleep: k.sleep, cancelled: () => ++n > 5 });
    expect(done).toBe(false);
    expect(k.events).not.toContain('ENTER');
  });

  it('refuses a stream that cannot send chords instead of typing a command into nothing', async () => {
    const k = keys();
    await expect(typeLauncher({ launcher: LAUNCHER, handle: { typeText: k.handle.typeText }, sleep: k.sleep }))
      .rejects.toThrow(/chords/);
    expect(k.events).toEqual([]);
  });

  it('win95 offers the two Office 97 eggs, each through Start > Run', () => {
    const rows = launchersFor('win95');
    expect(rows.map((r) => r.command)).toEqual(['flight', 'pinball']);
    for (const r of rows) expect(r.chords).toEqual(RUN_BOX);
    expect(launchersFor('vic20')).toEqual([]);
  });
});
