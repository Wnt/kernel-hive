import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { CODE_TO_SCANCODE } from '../../three/guestQuirks';
import { boardFor } from '.';
import { keyAt, layoutOf } from './boardLayout';
import { pcSender, WAITING } from './boardSender';
import type { Board, BoardPage } from './boardTypes';
import { Keys } from './Keys';

const PC = Object.fromEntries([
  'win311', 'win95', 'win2000', 'winxp', 'pcbsd', 'debian22', 'nt4', 'os213', 'nt351', 'win98se', 'beos', 'msdoswin1', 'openbsd', 'win11', 'sculpt',
  'bebox', 'drsnx', 'hpuxvue', 'c3700', 'irix', 'indyr4400', 'o2', 'fuel',
].map((id) => [id, boardFor(id)!]));
const VIC = boardFor('vic20')!;
const HOME = [
  'vic20', 'c64', 'c128', 'plus4', 'pet2001', 'cbm8032', 'cbm2', 'amiga', 'a1000', 'a3000', 'atarist', 'atari800xl', 'apple2e', 'apple2', 'apple2gs', 'zxspectrum', 'zx81', 'sinclairql', 'bbcmicro',
  'riscos3', 'amstradcpc', 'oricatmos', 'dragon32', 'samcoupe', 'kc854', 'msx2', 'symbos', 'svi728', 'svi738', 'svi328', 'msxturbor', 'cpm22', 'mpf2', 'macsys1', 'lisa', 'aux', 'macos9', 'sunos414', 'v120', 'blade1000', 'ultra80', 'ultra45', 'solaris', 'voyager', 'nextstep', 'newsos', 'fmtowns', 'alto', 'star', 'daybreak', 'medley', 'perq', 'pdp11', 'its', 'multics', 'mvs38',
  'g3aio', 'g4cube', 'g5', 'xserve', 'xserve2008', 'crayconsole', 'besm6', 'cdc6600', 'pdp1', 'pdp7', 'trs80m3', 'voyager', 'symbolics', 'domainos', 'ataritt', 'hp370',
];
const ALL: [string, Board][] = [...Object.entries(PC), ...HOME.map((id): [string, Board] => [id, boardFor(id)!])];
const MAC_PRO = /^(pad\.equals|vol\.\w+|mute|eject)$/;
/** Keys that the real machine has and its emulator does not hear. */
const DEAF: Record<string, RegExp> = {
  amiga: /^pad\./, a3000: /^pad\./, atari800xl: /^(Break|Inverse)$/, apple2gs: /^(Clear|pad\.equals)$/, bbcmicro: /^(Break|Pipe)$/, samcoupe: /^pad\.dot$/, kc854: /^Lock$/,
  riscos3: /^(PrintScreen|ScrollLock|Break|NumLock|Pound|pad\.hash|NumpadDivide)$/, msx2: /^Bar$/, svi728: /^Bar$/, svi738: /^Bar$/, symbos: /^Dead$/, svi328: /^(Select|Print)$/,
  msxturbor: /^(Under|Cancel|Do|Pause|Select|Numpad(Multiply|Add))$/, mpf2: /^(Logo|Reset|fire\.[lr])$/,
  lisa: /^option/, aux: /^(pad\.equals|power)$/, macos9: MAC_PRO, g4cube: MAC_PRO, g5: /^(pad\.equals|vol\.\w+|mute|eject|F16)$/, xserve: /^(pad\.equals|vol\.\w+|mute|eject|F16)$/, xserve2008: /^(pad\.equals|eject|Insert|F1[6-9])$/, g3aio: /^(pad\.equals|power)$/, indyr4400: /^(CapsLock|PrintScreen|Pause)$/,
  ...Object.fromEntries(['sunos414', 'v120', 'blade1000', 'ultra80', 'ultra45', 'ultra40', 'solaris', 'voyager'].map((id) => [id, /^(Stop|Again|Props|Undo|Front|Copy|Open|Paste|Find|Cut|Help|blank|sound\.\d)$/])),
  nextstep: /^(vol|sun)\.|^power$/, newsos: /^(kana|nonconvert|convert|under|do)$/,
  fmtowns: /^(Break|Copy|dictionary|word\..*|line\..*|width|katakana|cancel|nonconvert|convert|do|under|pf\..*|pad\..*)$/,
  daybreak: /^(Numpad\w+|print|pad\.comma)$/, medley: /^(stop|center|print|NumpadDecimal|pad\.comma)$/, pdp11: /^(setup|Break|scroll)$/, its: /^(Break|scroll|repeat|copy|blank\.\d)$/,
  multics: /^(clear|F\d+|transmit|print|auto\.lf|local|erase\.page|tab\.set|(char|line)\.edit|seg\..*|text|attribute|blank\.\d)$/, mvs38: /^(blank\.1|blink|ident|click)$/,
  crayconsole: /^(Break|CapsLock|print|send\..*|back\.tab|tab\..*|line\..*|page\..*|char\..*|clear|protect|block|write\.protect|blank|prog\.[ab])$/,
  domainos: /^repeat$/, hp370: /^(stop|menu|user|(clear|insert|delete)\.\w+|blank\.[lr])$/,
  besm6: /^(off|on|print|mp|par|ul|blink|erase|[di][lc]|etx|repeat|lock|Home)$/, pdp1: /^margin\.[lr]$/, pdp7: /^(here|repeat|Break)$/,
};
const PHONE = { wide: 390, high: 844 };

/** A line to the machine that notes what goes down and up. */
function line() {
  const sent: string[] = [];
  return {
    sent,
    control: {
      sendKey: (keysym: number, down: boolean) => { sent.push(`${down ? '+' : '-'}${keysym.toString(16)}`); },
      sendKeyEvent: ({ code }: { code: string }, down: boolean) => { sent.push(`${down ? '+' : '-'}${code}`); },
    } as never,
  };
}
const overlaps = ({ keys }: BoardPage) => keys.flatMap((a, i) => keys.slice(i + 1).filter((b) => (
  a.x < b.x + b.w - 0.01 && b.x < a.x + a.w - 0.01 && a.y < b.y + b.h - 0.01 && b.y < a.y + a.h - 0.01 && !a.notch && !b.notch
)).map((b) => `${a.id} ${b.id}`));

beforeEach(() => { vi.useFakeTimers(); });
afterEach(() => { vi.useRealTimers(); });

describe('the keyboards', () => {
  it.each(ALL)('%s: no key lies on another or beside its page, and none stands twice', (_, board) => {
    for (const page of [board.full, ...board.narrow, ...(board.middle ? [board.middle(true), board.middle(false)] : [])]) {
      expect(overlaps(page)).toEqual([]);
      expect(new Set(page.keys.map(({ id }) => id)).size).toBe(page.keys.length);
      for (const { x, y, w, h } of page.keys) {
        expect(Math.min(x, y)).toBeGreaterThanOrEqual(-0.01);
        expect(x + w).toBeLessThanOrEqual(page.w + 0.01);
        expect(y + h).toBeLessThanOrEqual(page.h + 0.01);
      }
    }
  });

  it.each(ALL)('%s: a phone reaches every key of the real one', (station, board) => {
    const reached = new Set(board.narrow.flatMap(({ keys }) => keys.map(({ id }) => id)));
    // The second key of a pair does what the first does; Gateway's own macro keys do nothing here.
    const doubles = /^IntlBackslash$|^(Shift|Control|Alt|Meta)Right$|^shift\.r$|\.left$|^way\.|^macro\.|^page\.|^Fn|^ctrl\.r$|^symbol\.r$|^option\.right$|^tab\.right$|^(control|meta|super|hyper)\.r$/;
    expect(board.full.keys.map(({ id }) => id).filter((id) => !reached.has(id) && !doubles.test(id) && !DEAF[station]?.test(id))).toEqual([]);
  });

  it.each(ALL)('%s: every key sends something, and lets go of it', (id, board) => {
    for (const { id: key } of board.full.keys) {
      const { control, sent } = line();
      const sender = board.sender(() => control);
      sender.press(key);
      sender.release(key);
      sender.releaseAll();
      vi.runOnlyPendingTimers();
      const downs = sent.filter((one) => one[0] === '+').map((one) => one.slice(1)).sort();
      const ups = sent.filter((one) => one[0] === '-').map((one) => one.slice(1)).sort();
      expect(ups, key).toEqual(downs);
      // The emulator of the Commodores hears of a held key when another goes down.
      const silent = (!/^(symbolics|domainos)$/.test(id) && /^macro\.|^way\.5$|^page\.|^Fn|^(shift\.[lr]|ctrl|cbm)$/.test(key)) || (/^(its|multics|mvs38|crayconsole|besm6|pdp[17]|trs80m3)$/.test(id) && /^(Shift\w+|ControlLeft|alt)$/.test(key)) || !!DEAF[id]?.test(key);
      expect(downs.length > 0, key).toBe(!silent);
    }
  });
});

describe('the keys of an emulator', () => {
  const files = import.meta.glob<string>('../../../../streamhost/stations/*/*.keymap', { query: '?raw', import: 'default', eager: true });
  const keymap = (name: string) => files[`../../../../streamhost/stations/${name}.keymap`];
  const maps = [...HOME, 'indyr4400'].map((id): [string, string] => [id, keymap(/^a\d000$|^amiga$/.test(id) ? 'fsuae-native/amiga' : `${id}/${id === 'indyr4400' ? 'indy' : id}`)]).filter(([, map]) => map);
  it('knows the keymaps', () => { expect(maps.length).toBeGreaterThan(27); });
  it.each(maps)('%s: what a key sends is a key of the machine', (id, map) => {
    const known = new Set([...map.matchAll(/^(?:0x)?([0-9a-f]+)\s/gim)].map(([, code]) => parseInt(code, 16)));
    const board = boardFor(id)!;
    const missing = board.full.keys.flatMap(({ id: key }) => {
      const { control, sent } = line();
      const sender = board.sender(() => control);
      sender.press(key);
      sender.releaseAll();
      return sent.filter((one) => /^\+[A-Z]/.test(one) && !known.has(CODE_TO_SCANCODE[one.slice(1)])).map((one) => `${key}: ${one}`);
    });
    expect(missing).toEqual([]);
  });
});

describe('the drawing', () => {
  it.each(ALL)('%s: every key is drawn, with its print', (_, board) => {
    for (const page of [board.full, ...board.narrow]) {
      const drawn = renderToStaticMarkup(createElement(Keys, { page, look: board.look, pitch: 36, row: 50 }));
      expect(drawn).not.toMatch(/NaN|undefined/);
      expect(drawn.match(/role="button"/g)).toHaveLength(page.keys.length);
      // Only a space bar is blank, and the middle of Gateway's arrows.
      expect(page.keys.filter(({ marks, name }) => !marks.length && !/blank/i.test(name)).map(({ id }) => id.toLowerCase()).filter((id) => id !== 'space' && id !== 'way.5')).toEqual([]);
    }
  });
});

describe('the layout', () => {
  it('closes the keys up on a phone, and shows the real keyboard where a thumb fits', () => {
    const shown = (wide: number, high: number) => layoutOf(PC.win311, wide, { wide, high }).pages.map(({ id }) => id);
    expect(shown(390, 844)).toEqual(['main', 'more', 'pad']);
    expect(layoutOf(PC.win311, 844, { wide: 844, high: 390 }).pages[0].w).toBe(15);
    expect(shown(1180, 820)).toEqual(['all']);
  });

  it.each(ALL)('%s: keys are large enough and leave the machine its place', (_, board) => {
    // The last two are a phone on its side, in full height and with Safari's bars; its strip and its rounded ends lie beside the keys.
    for (const [wide, high, beside, below] of [[360, 640, 6, 0], [390, 844, 6, 0], [820, 1180, 6, 0], [1180, 820, 6, 0], [844, 390, 146, 25], [812, 311, 146, 25]]) {
      const low = high < 400;
      const layout = layoutOf(board, wide - beside, { wide, high, below });
      for (const page of layout.pages) {
        const { pitch, row } = layout.size(page);
        expect(pitch).toBeGreaterThan(33);
        expect(row).toBeGreaterThanOrEqual(low ? 27 : 34);
        expect(page.w * pitch).toBeLessThanOrEqual(wide);
        expect(page.h * row + below).toBeLessThan(high * 0.62);
      }
    }
  });

  it('gives a touch between keys to the nearest one, and none far away', () => {
    const { pages, size } = layoutOf(PC.win311, 384, PHONE);
    const { pitch, row } = size(pages[0]);
    const at = (x: number, y: number) => keyAt(pages[0].keys, [x * pitch, y * row], { pitch, row });
    expect(at(0.5, 0.5)).toBe('Digit1');
    expect(at(0.2, 1.5)).toBe('KeyQ');
    expect(at(2, 3.5)).toBe('KeyZ');
    expect(at(-3, 0.5)).toBe(null);
  });

  it('knows that the L of an Enter key lacks a corner', () => {
    const size = { pitch: 46, row: 50 };
    const { keys } = PC.win95.full;
    const enter = keys.find(({ id }) => id === 'Enter')!;
    expect(keyAt(keys, [(enter.x + 0.3) * 46, (enter.y + 0.5) * 50], size)).toBe('BracketRight');
    expect(keyAt(keys, [(enter.x + 0.3) * 46, (enter.y + 1.5) * 50], size)).toBe('Enter');
  });
});

describe('keys of a PC', () => {
  const tap = (sender: ReturnType<typeof pcSender>, ...ids: string[]) => ids.forEach((id) => { sender.press(id); sender.release(id); });

  it('keeps a tapped Shift for one key', () => {
    const { control, sent } = line();
    const sender = pcSender(() => control);
    tap(sender, 'ShiftLeft');
    expect(sender.snapshot().get('ShiftLeft')).toBe(WAITING);
    tap(sender, 'KeyA', 'KeyB');
    expect(sent).toEqual(['+ShiftLeft', '+KeyA', '-KeyA', '-ShiftLeft', '+KeyB', '-KeyB']);
  });

  it('lets a waiting key go with a second tap', () => {
    const { control, sent } = line();
    tap(pcSender(() => control), 'AltLeft', 'AltLeft');
    expect(sent).toEqual(['+AltLeft', '-AltLeft']);
  });

  it('holds modifiers under a finger, and several that wait', () => {
    const { control, sent } = line();
    const sender = pcSender(() => control);
    sender.press('ShiftLeft');
    tap(sender, 'KeyA', 'KeyB');
    sender.release('ShiftLeft');
    tap(sender, 'ControlLeft', 'AltLeft', 'Delete');
    expect(sent.slice(0, 6)).toEqual(['+ShiftLeft', '+KeyA', '-KeyA', '+KeyB', '-KeyB', '-ShiftLeft']);
    expect(sent.slice(6)).toEqual(['+ControlLeft', '+AltLeft', '+Delete', '-Delete', '-ControlLeft', '-AltLeft']);
  });

  it('gives the Shift to the first of two quick keys only', () => {
    const { control, sent } = line();
    const sender = pcSender(() => control);
    tap(sender, 'ShiftLeft');
    sender.press('KeyA');
    sender.press('KeyB');
    sender.release('KeyA');
    sender.release('KeyB');
    expect(sent).toEqual(['+ShiftLeft', '+KeyA', '-ShiftLeft', '+KeyB', '-KeyA', '-KeyB']);
  });

  it('repeats a held key until it comes up', () => {
    const { control, sent } = line();
    const sender = pcSender(() => control);
    sender.press('ArrowDown');
    vi.advanceTimersByTime(650);
    sender.release('ArrowDown');
    vi.advanceTimersByTime(1000);
    expect(sent).toEqual(['+ArrowDown', '+ArrowDown', '+ArrowDown', '+ArrowDown', '-ArrowDown']);
  });
});

describe('keys of the VIC-20', () => {
  const typed = (...ids: string[]) => {
    const { control, sent } = line();
    const sender = VIC.sender(() => control);
    ids.forEach((id) => { sender.press(id); sender.release(id); });
    return sent.filter((one) => one[0] === '+').map((one) => one.slice(1));
  };

  it('sends what is printed on the key, not what a PC has there', () => {
    // Shift and 2 is a quotation mark: on a US keyboard that is Shift and the apostrophe.
    expect(typed('shift.l', 'Digit2')).toEqual(['ffe1', '27']);
    expect(typed('at')).toEqual(['ffe1', '32']);
    expect(typed('KeyA')).toEqual(['61']);
  });

  it('has f2 behind Shift and f1, and the colours behind Control', () => {
    expect(typed('f1')).toEqual(['ffbe']);
    expect(typed('shift.r', 'f1')).toEqual(['ffe2', 'ffbe']);
    expect(typed('ctrl', 'Digit3')).toEqual(['ffe3', '33']);
    expect(typed('cbm', 'KeyA')).toEqual(['ff09', '61']);
  });
});

describe('keys of the PET', () => {
  it('lets Shift through to the figures, whose graphic signs it types', () => {
    const { control, sent } = line();
    const sender = boardFor('pet2001')!.sender(() => control);
    for (const id of ['shift.l', 'Digit2', 'shift.l', 'KeyQ']) { sender.press(id); sender.release(id); }
    expect(sent).toEqual(['+ffe1', '+ffb2', '-ffb2', '-ffe1', '+ffe1', '+71', '-71', '-ffe1']);
  });
});

describe('keys of the CBM 610', () => {
  // The machine's own key table has the signs of the figures behind Control; with Shift the pad still types figures.
  it('lets Control through to the figures, whose graphic signs it types', () => {
    const { control, sent } = line();
    const sender = boardFor('cbm2')!.sender(() => control);
    for (const id of ['ctrl', 'Numpad2', 'ctrl', 'Digit2']) { sender.press(id); sender.release(id); }
    expect(sent).toEqual(['+ffe3', '+ffb2', '-ffb2', '-ffe3', '+ffe3', '+32', '-32', '-ffe3']);
  });
});

describe('the number pad', () => {
  const pressed = (station: string, id: string) => {
    const { control, sent } = line();
    boardFor(station)!.sender(() => control).press(id);
    return sent;
  };
  it('types figures, whatever the Num Lock of the machine says', () => {
    for (const station of ['fuel', 'octane', 'win311', 'v120']) expect(pressed(station, 'Numpad7')).toEqual(['+Digit7']);
  });
  it('is the way about where the keyboard has no other', () => { expect(pressed('msdoswin1', 'Numpad7')).toEqual(['+Numpad7']); });
});

describe('keys of the Symbolics', () => {
  it('has the signs of the real keyboard behind Shift, not those of a PC', () => {
    const { control, sent } = line();
    const sender = boardFor('symbolics')!.sender(() => control);
    for (const id of ['paren.open', 'shift.l', 'backslash', 'meta.l', 'x']) { sender.press(id); sender.release(id); }
    expect(sent).toEqual(['+ffcd', '-ffcd', '+ShiftLeft', '+e4', '-e4', '-ShiftLeft', '+AltLeft', '+KeyX', '-KeyX', '-AltLeft']);
  });
});

describe('keys of the Apollo', () => {
  it('stand where the model has them, and are what its emulator knows', () => {
    const { control, sent } = line();
    const board = boardFor('domainos')!;
    expect(board.full.keys).toHaveLength(106);
    const sender = board.sender(() => control);
    for (const id of ['shell.cmd', 'next.window', 'pop', 'f0', 'f9', 'delete']) { sender.press(id); sender.release(id); }
    expect(sent).toEqual(['+F1', '-F1', '+Insert', '-Insert', '+Delete', '-Delete', '+ffca', '-ffca', '+f8', '-f8', '+20ac', '-20ac']);
  });
});

describe('keys of the PDP-1', () => {
  const pressed = (...ids: string[]) => {
    const { control, sent } = line();
    const sender = boardFor('pdp1')!.sender(() => control);
    ids.forEach((id) => { sender.press(id); });
    return sent;
  };
  it('lets a ship turn and fly at once', () => { expect(pressed('KeyA', 'KeyW')).toEqual(['+61', '+77']); });
  it('lets go of one sign before the next, whose Shift would change it', () => { expect(pressed('KeyA', 'open')).toEqual(['+61', '-61', '+ffe1', '+39']); });
  it('has its own signs behind Shift', () => { expect(pressed('ShiftLeft', 'Digit4')).toContain('+33'); });
});

describe('keys of the Cray\'s terminals', () => {
  it('are capitals, as its commands are', () => {
    const { control, sent } = line();
    boardFor('craystation')!.sender(() => control).press('KeyA');
    expect(sent).toEqual(['+ffe1', '+61']);
  });
});
