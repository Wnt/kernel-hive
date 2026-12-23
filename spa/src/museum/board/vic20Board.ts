// The keyboard of the VIC-20. Keys and widths are those of the model (key_list in
// blender/hq/c64.py). VICE is told characters, not keys, so a key sends what is
// printed on it: the figures' Shift signs are the VIC's own and not a PC's.
import type { DeviceKey } from '../../ui/device/deviceTypes';
import type { Board, BoardKey, BoardPage, Mark } from './boardTypes';
import { printedSender } from './boardSender';
import { DIGITS, LETTER_ROWS, NARROW, rows, type Row } from './pcKeys';

const XK = { Escape: 0xff1b, Prior: 0xff55, Next: 0xff56, End: 0xff57, Home: 0xff50, BackSpace: 0xff08, Return: 0xff0d, Tab: 0xff09, Down: 0xff54, Right: 0xff53, Control: 0xffe3, Caps: 0xffe5, F1: 0xffbe };

/** The two graphic signs on the front of a key, as petscii.tsx draws them. */
const SIGNS: Record<string, string> = {
  Q: 'teeR disc', W: 'teeL ring', E: 'teeU h.27', R: 'teeD h.77', T: 'top.18 v.27', Y: 'top.32 v.73', U: 'top.47 aSE', I: 'bot.52 aSW',
  O: 'bot.4 left.2+top.2', P: 'bot.3 right.22+top.2', A: 'cSE spade', S: 'cSW heart', D: 'qSE h.36', F: 'qSW h.66', G: 'left.16 v.36',
  H: 'left.3 v.66', J: 'left.42 aNE', K: 'left.52 aNW', L: 'right.45 left.18+bot.18', Z: 'cNE diam', X: 'cNW club', C: 'qNE h.5', V: 'qNW x',
  B: 'qNW+qSE v.5', N: 'right.33 up', M: 'right.18 dn', at: 'bot.18 right.2+bot.18', asterisk: 'triUR h.5', plus: 'chk plus', minus: 'chkL v.5', pound: 'chkD triUL',
};
const UPPER = '!"#$%&\'()';

const middle = (text: string, size: number, y = 0.5): Mark => ({ text, x: 0.5, y, size, anchor: 'middle' });
const two = (upper: string, lower: string, size = 13): Mark[] => [middle(upper, size, 0.27), middle(lower, size, 0.72)];
const signed = (id: string, marks: Mark[]): Mark[] => (SIGNS[id] ? [...marks, { signs: SIGNS[id], x: 0.5, y: 0.5, size: 7 }] : marks);

type Sent = Pick<DeviceKey, 'kind' | 'keysym'> & Partial<Pick<DeviceKey, 'base' | 'shift'>>;
interface VicKey { name: string; marks: Mark[]; sent: Sent; tone?: string }

const char = (base: string, shift?: string): Sent => ({ kind: 'char', keysym: base.charCodeAt(0), base, shift });
const named = (keysym: number): Sent => ({ kind: 'key', keysym });
const held = (keysym: number): Sent => ({ kind: 'mod', keysym });

const KEYS: Record<string, VicKey> = {
  // VICE finds the left and the upward arrow under End and Page Down, with Shift as without.
  left: { name: 'Left arrow sign', marks: [{ glyph: 'left', x: 0.5, y: 0.5, size: 8 }], sent: named(XK.End) },
  power: { name: 'Up arrow sign', marks: [{ glyph: 'up', x: 0.5, y: 0.5, size: 8 }], sent: named(XK.Next) },
  ...Object.fromEntries(DIGITS.map((id, i) => {
    const digit = id.slice(-1);
    return [id, { name: digit, marks: UPPER[i] ? two(UPPER[i], digit) : [middle('0', 17)], sent: char(digit, UPPER[i]) }];
  })),
  ...Object.fromEntries(LETTER_ROWS.flat().map((id) => {
    const letter = id.slice(-1);
    return [id, { name: letter, marks: signed(letter, [middle(letter, 17)]), sent: char(letter.toLowerCase(), letter) }];
  })),
  plus: { name: 'Plus', marks: signed('plus', [middle('+', 17)]), sent: char('+') },
  minus: { name: 'Minus', marks: signed('minus', [middle('-', 17)]), sent: char('-') },
  pound: { name: 'Pound', marks: signed('pound', [middle('£', 16)]), sent: char('\\', '|') },
  at: { name: 'At', marks: signed('at', [middle('@', 15)]), sent: char('@') },
  asterisk: { name: 'Asterisk', marks: signed('asterisk', [middle('*', 19, 0.58)]), sent: char('*') },
  colon: { name: 'Colon', marks: two('[', ':'), sent: char(':', '[') },
  semicolon: { name: 'Semicolon', marks: two(']', ';'), sent: char(';', ']') },
  equals: { name: 'Equals', marks: [middle('=', 17)], sent: char('=') },
  comma: { name: 'Comma', marks: two('<', ','), sent: char(',', '<') },
  period: { name: 'Full stop', marks: two('>', '.'), sent: char('.', '>') },
  slash: { name: 'Slash', marks: two('?', '/'), sent: char('/', '?') },
  home: { name: 'Clear, Home', marks: two('CLR', 'HOME', 9.5), sent: named(XK.Home) },
  del: { name: 'Insert, Delete', marks: two('INST', 'DEL', 9.5), sent: named(XK.BackSpace) },
  restore: { name: 'Restore', marks: [middle('RESTORE', 9.5)], sent: named(XK.Prior) },
  stop: { name: 'Run, Stop', marks: two('RUN', 'STOP', 9.5), sent: named(XK.Escape) },
  lock: { name: 'Shift lock', marks: two('SHIFT', 'LOCK', 9.5), sent: named(XK.Caps) },
  return: { name: 'Return', marks: [middle('RETURN', 11)], sent: named(XK.Return) },
  space: { name: 'Space', marks: [], sent: named(0x20) },
  ctrl: { name: 'Control', marks: [middle('CTRL', 11)], sent: held(XK.Control) },
  cbm: { name: 'Commodore', marks: [{ sign: 'cbm', x: 0.5, y: 0.5, size: 9 }], sent: held(XK.Tab) },
  'shift.l': { name: 'Shift', marks: [middle('SHIFT', 11)], sent: held(0xffe1) },
  'shift.r': { name: 'Shift', marks: [middle('SHIFT', 11)], sent: held(0xffe2) },
  down: { name: 'Cursor up, down', marks: [{ glyph: 'up', x: 0.5, y: 0.17, size: 4 }, middle('CRSR', 9), { glyph: 'down', x: 0.5, y: 0.83, size: 4 }], sent: named(XK.Down) },
  right: { name: 'Cursor left, right', marks: [{ glyph: 'left', x: 0.5, y: 0.17, size: 4 }, middle('CRSR', 9), { glyph: 'right', x: 0.5, y: 0.83, size: 4 }], sent: named(XK.Right) },
  ...Object.fromEntries([1, 3, 5, 7].map((n) => [`f${n}`, {
    name: `f${n}, f${n + 1}`, tone: 'brown', marks: [middle(`f ${n}`, 14), { text: `f ${n + 1}`, x: 0.5, y: 1, size: 9, anchor: 'middle' as const, front: true }], sent: named(XK.F1 + n - 1),
  }])),
};

const place = (id: string) => ({ name: KEYS[id].name, marks: KEYS[id].marks, tone: KEYS[id].tone ?? 'dark' });
const [Q, A, Z] = LETTER_ROWS;
const at = (x: number, y: number, row: Row): BoardKey[] => rows([row], place, x, y);

/** The two lower rows stand out to the left by a fifth of a key, the function keys apart on the right. */
const OUT = 0.21;
const FULL: BoardPage = {
  id: 'all', w: 18.9, h: 5,
  keys: [
    ...at(OUT, 0, ['left', ...DIGITS, 'plus', 'minus', 'pound', 'home', 'del']),
    ...at(OUT, 1, [['ctrl', 1.5], ...Q, 'at', 'asterisk', 'power', ['restore', 1.5]]),
    ...at(0, 2, ['stop', 'lock', ...A, 'colon', 'semicolon', 'equals', ['return', 2]]),
    ...at(0, 3, ['cbm', ['shift.l', 1.5], ...Z, 'comma', 'period', 'slash', ['shift.r', 1.5], 'down', 'right']),
    ...at(2.84, 4, [['space', 8.95]]),
    ...[1, 3, 5, 7].flatMap((n, i) => at(17.4, i, [[`f${n}`, 1.5]])),
  ],
};

const page = (id: BoardPage['id'], all: Row[]): BoardPage => ({ id, w: NARROW, h: all.length, keys: rows(all, place) });
const NARROWED = [
  page('main', [
    DIGITS,
    [0.5, ...Q],
    [0.25, ...A, ['at', 1]],
    [['shift.l', 1.5], ...Z, ['del', 2]],
    [['cbm', 1.25], ['space', 4.5], 'comma', 'period', ['return', 2.75]],
  ]),
  page('more', [
    [['f1', 2], ['f3', 2], ['f5', 2], ['f7', 2], ['restore', 2.5]],
    ['left', 'plus', 'minus', 'pound', 'asterisk', 'power', 'colon', 'semicolon', 'equals', ['slash', 1.5]],
    [['stop', 1.75], ['lock', 1.75], ['home', 1.75], ['del', 1.75], ['down', 1.75], ['right', 1.75]],
    [['shift.l', 2.5], ['ctrl', 2.5], ['cbm', 2.5], ['return', 3]],
  ]),
];

const DRAWN = {
  keys: Object.entries(KEYS).map(([id, { name, sent }]) => ({ ...sent, id, hint: name, box: { x: 0, y: 0, w: 1, h: 1 } })),
  // The Commodore key is held like the Nokia's Chr: with it a key goes out as itself.
  mods: { 'shift.l': 'shift', 'shift.r': 'shift', ctrl: 'ctrl', cbm: 'chr' } as const,
};

export const VIC20: Board = {
  look: {
    shell: '#cfc7b2', well: '#211c18', tones: { dark: '#3b312c', brown: '#ae825e' }, ink: '#f3f1e9',
    font: '"Barlow Semi Condensed", "Arial Narrow", "Roboto Condensed", Helvetica, Arial, sans-serif', weight: 500,
    slope: { side: 4, back: 2, front: 12 }, round: 6,
  },
  full: FULL,
  narrow: NARROWED,
  // The station paces the keys itself.
  sender: (control) => printedSender(DRAWN, control, 0),
};
