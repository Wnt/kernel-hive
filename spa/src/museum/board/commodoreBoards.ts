// The keyboards of the Commodore home computers. Keys, widths and prints are those of
// the models (key_list in blender/hq/machines/c64/desk.py, machines/c128/keys.py and plus4/keys.py).
// VICE is told characters, not keys, so a key sends what is printed on it: the
// figures' Shift signs are the machine's own and not a PC's.
import type { Board } from './boardTypes';
import { homeBoard, typing } from './homeBoard';
import { char, held, named, type HomeKey, type KeyPrint } from './homeKeys';
import { DIGITS, LETTER_ROWS, type Row } from './pcKeys';

export const XK = {
  Escape: 0xff1b, PageUp: 0xff55, PageDown: 0xff56, End: 0xff57, Home: 0xff50, BackSpace: 0xff08, Return: 0xff0d, Tab: 0xff09, Down: 0xff54, Up: 0xff52,
  Left: 0xff51, Right: 0xff53, Control: 0xffe3, ControlR: 0xffe4, Caps: 0xffe5, Insert: 0xff63, Delete: 0xffff, KpEnter: 0xff8d, KpMultiply: 0xffaa, KpDivide: 0xffaf, KpPlus: 0xffab, KpMinus: 0xffad, KpPoint: 0xffae,
};
/** A figure of the number pad: VICE lets Shift through to it, which it takes away from the character. */
export const padFigure = (n: string) => named(0xffb0 + Number(n));
export const fkey = (n: number) => named(0xffbd + n);

/** The two graphic signs on the front of a key: with the Commodore key, and with Shift. */
const SIGNS: Record<string, string> = {
  Q: 'teeR disc', W: 'teeL ring', E: 'teeU h.27', R: 'teeD h.77', T: 'top.18 v.27', Y: 'top.32 v.73', U: 'top.47 aSE', I: 'bot.52 aSW',
  O: 'bot.4 left.2+top.2', P: 'bot.3 right.22+top.2', A: 'cSE spade', S: 'cSW heart', D: 'qSE h.36', F: 'qSW h.66', G: 'left.16 v.36',
  H: 'left.3 v.66', J: 'left.42 aNE', K: 'left.52 aNW', L: 'right.45 left.18+bot.18', Z: 'cNE diam', X: 'cNW club', C: 'qNE h.5', V: 'qNW x',
  B: 'qNW+qSE v.5', N: 'right.33 up', M: 'right.18 dn',
};
const UPPER = '!"#$%&\'()';
export const letters = (signs: Record<string, string>, more: Partial<HomeKey> = {}) => Object.fromEntries(LETTER_ROWS.flat().map((id) => {
  const letter = id.slice(-1);
  return [id, { print: letter, signs: signs[letter], ...more, sent: char(letter.toLowerCase(), letter) }];
}));
const cursor = (one: string, other: string): HomeKey['print'] => [
  { glyph: one as 'up', x: 0.5, y: 0.17, size: 4 }, { text: 'CRSR', x: 0.5, y: 0.5, size: 9, anchor: 'middle' }, { glyph: other as 'up', x: 0.5, y: 0.83, size: 4 },
];

const COMMON: Record<string, KeyPrint> = {
  // VICE finds the left and the upward arrow under End and Page Down, with Shift as without.
  left: { print: '^left', name: 'Left arrow sign', sent: named(XK.End) },
  power: { print: '^up', name: 'Up arrow sign', sent: named(XK.PageDown) },
  ...Object.fromEntries(DIGITS.map((id, i) => [id, { print: UPPER[i] ? `${UPPER[i]}|${id.slice(-1)}` : '0', sent: char(id.slice(-1), UPPER[i]) }])),
  ...letters(SIGNS),
  // These have a second sign, with Shift, on the machine: VICE takes Shift away from the characters.
  plus: { print: '+', name: 'Plus', signs: 'chk', sent: char('+') },
  minus: { print: '-', name: 'Minus', signs: 'chkL', sent: char('-') },
  pound: { print: '£', signs: 'chkD triUL', sent: char('\\', '|') },
  at: { print: '@', signs: 'bot.18', sent: char('@') },
  asterisk: { print: '*', signs: 'triUR', sent: char('*') },
  colon: { print: '[|:', sent: char(':', '[') },
  semicolon: { print: ']|;', sent: char(';', ']') },
  equals: { print: '=', sent: char('=') },
  comma: { print: '<|,', sent: char(',', '<') },
  period: { print: '>|.', sent: char('.', '>') },
  slash: { print: '?|/', sent: char('/', '?') },
  home: { print: 'CLR\nHOME', sent: named(XK.Home) },
  del: { print: 'INST\nDEL', sent: named(XK.BackSpace) },
  restore: { print: 'RESTORE', sent: named(XK.PageUp) },
  stop: { print: 'RUN\nSTOP', sent: named(XK.Escape) },
  lock: { print: 'SHIFT\nLOCK', sent: named(XK.Caps) },
  return: { print: 'RETURN', sent: named(XK.Return) },
  Space: { print: '', sent: named(0x20) },
  ctrl: { print: 'CTRL', name: 'Control', sent: held(XK.Control) },
  cbm: { print: '^cbm', sent: held(XK.Tab) },
  'shift.l': { print: 'SHIFT', sent: held(0xffe1) },
  'shift.r': { print: 'SHIFT', sent: held(0xffe2) },
  down: { print: cursor('up', 'down'), name: 'Cursor up, down', sent: named(XK.Down) },
  right: { print: cursor('left', 'right'), name: 'Cursor left, right', sent: named(XK.Right) },
};
const fkeys = (upper: (n: number) => string): Record<string, KeyPrint> => Object.fromEntries([1, 3, 5, 7].map((n) => [`f${n}`, {
  print: upper(n), name: `f${n}, f${n + 1}`, front: upper(n + 1), sent: fkey(n),
}]));
/** The colour that Control and a figure make, on the fronts. */
const colours = (words: string[]): Record<string, KeyPrint> => Object.fromEntries(DIGITS.map((id, i) => [id, { ...(COMMON[id] as HomeKey), front: words[i] }]));

export const ARROW_KEYS: Record<string, KeyPrint> = {
  'a.up': { print: '^up', sent: named(XK.Up) }, 'a.down': { print: '^down', sent: named(XK.Down) },
  'a.left': { print: '^left', sent: named(XK.Left) }, 'a.right': { print: '^right', sent: named(XK.Right) },
};
const MODS = { 'shift.l': 'shift', 'shift.r': 'shift', ctrl: 'ctrl', cbm: 'chr' } as const;
const TYPE = { one: 17, pair: 13, word: 9.5 };
const FONT = '"Barlow Semi Condensed", "Arial Narrow", "Roboto Condensed", Helvetica, Arial, sans-serif';
const SLOPE = { side: 4, back: 2, front: 12 };

const [Q, A, Z] = LETTER_ROWS;
const FOUR: Row[] = [
  ['left', ...DIGITS, 'plus', 'minus', 'pound', 'home', 'del'],
  [['ctrl', 1.5], ...Q, 'at', 'asterisk', 'power', ['restore', 1.5]],
  ['stop', 'lock', ...A, 'colon', 'semicolon', 'equals', ['return', 2]],
  ['cbm', ['shift.l', 1.5], ...Z, 'comma', 'period', 'slash', ['shift.r', 1.5], 'down', 'right'],
];
const MAIN = typing('shift.l', 'del', [['cbm', 1.25], ['Space', 4.5], 'comma', 'period', ['return', 2.75]], 'at');
const SIGN_KEYS: Row = ['left', 'plus', 'minus', 'pound', 'asterisk', 'power', 'colon', 'semicolon', 'equals', 'slash'];
const OUT = 0.21;

/** The breadbox of 1980 and 1982: the two lower rows stand out to the left by a fifth of a key, the function keys apart on the right. */
const breadbox = (shell: string, dark: string, brown: string, keys: Record<string, KeyPrint> = {}): Board => homeBoard({
  look: { shell, well: '#211c18', tones: { dark, brown }, ink: '#f3f1e9', font: FONT, weight: 500, slope: SLOPE, round: 6 },
  type: TYPE, keys: { ...COMMON, ...fkeys((n) => `f ${n}`), ...keys }, mods: MODS, tone: (id) => (/^f\d/.test(id) ? 'brown' : undefined),
  blocks: [
    { at: [OUT, 0], rows: FOUR.slice(0, 2) }, { at: [0, 2], rows: FOUR.slice(2) }, { at: [2.84, 4], rows: [[['Space', 8.95]]] },
    { at: [17.4, 0], rows: [1, 3, 5, 7].map((n): Row => [[`f${n}`, 1.5]]) },
  ],
  main: MAIN,
  more: [
    [['f1', 2], ['f3', 2], ['f5', 2], ['f7', 2], ['restore', 2.5]], SIGN_KEYS, ['stop', 'lock', 'home', 'del', 'down', 'right'],
    [['shift.l', 2.5], ['ctrl', 2.5], ['cbm', 2.5], ['return', 3]],
  ],
});
export const VIC20 = breadbox('#cfc7b2', '#3b312c', '#ae825e');
export const C64 = breadbox('#c0b59f', '#3d342b', '#6a6558', colours(['BLK', 'WHT', 'RED', 'CYN', 'PUR', 'GRN', 'BLU', 'YEL', 'RVS ON', 'RVS OFF']));

export const C128: Board = homeBoard({
  look: { shell: '#cbc6ba', well: '#3b3833', tones: { light: '#d1cdc2', dark: '#928e87' }, ink: '#32302e', font: FONT, weight: 500, slope: SLOPE, round: 6 },
  type: TYPE, mods: MODS,
  tone: (id) => (/^(esc|tab|alt|caps|help|feed|wide|scroll|a\..*|f\d)$/.test(id) ? 'dark' : undefined),
  keys: {
    ...COMMON, ...fkeys((n) => `F${n}`), ...colours(['BLK', 'WHT', 'RED', 'CYN', 'PUR', 'GRN', 'BLU', 'YEL', 'RVS ON', 'RVS OFF']),
    left: { print: '^left', name: 'Left arrow sign', sent: char('~') }, power: { print: '^up', name: 'Up arrow sign', sent: char('^') },
    ctrl: { print: 'CONTROL', sent: held(XK.Control) },
    esc: { print: 'ESC', sent: fkey(9) }, tab: { print: 'TAB', sent: fkey(10) }, alt: { print: 'ALT', sent: fkey(11) }, caps: { print: 'CAPS\nLOCK', sent: fkey(12) },
    help: { print: 'HELP', sent: named(XK.End) }, feed: { print: 'LINE\nFEED', sent: named(XK.PageDown) },
    wide: { print: '40/80\nDISPLAY', sent: named(XK.KpDivide) }, scroll: { print: 'NO\nSCROLL', sent: named(XK.KpMultiply) },
    ...ARROW_KEYS,
    ...Object.fromEntries([...'0123456789'].map((n) => [`Numpad${n}`, { print: n, name: `${n} on the number pad`, sent: char(n) }])),
    'n.plus': { print: '+', sent: char('+') }, 'n.minus': { print: '-', sent: char('-') }, 'n.point': { print: '.', sent: char('.') },
    'n.enter': { print: 'ENTER', sent: named(XK.KpEnter) },
  },
  blocks: [
    { at: [0, 0], rows: [['esc', 'tab', 'alt', 'caps']] }, { at: [6.03, 0], rows: [['help', 'feed', 'wide', 'scroll']] },
    { at: [12, 0], rows: [['a.up', 'a.down', 'a.left', 'a.right']] }, { at: [16.8, 0], rows: [['f1', 'f3', 'f5', 'f7']] },
    { at: [0, 1.4], rows: FOUR }, { at: [3.5, 5.4], rows: [[['Space', 9]]] },
    { at: [16.8, 1.4], rows: [['Numpad7', 'Numpad8', 'Numpad9', 'n.plus'], ['Numpad4', 'Numpad5', 'Numpad6', 'n.minus'], ['Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'n.point']] },
  ],
  loose: [{ id: 'n.enter', x: 19.8, y: 3.4, w: 1, h: 2 }],
  main: MAIN,
  more: [
    ['esc', 'tab', 'alt', 'caps', 'f1', 'f3', 'f5', 'f7'], ['help', 'feed', 'wide', 'scroll', 'stop', 'restore', 'home'],
    SIGN_KEYS, ['ctrl', 'shift.l', 'lock', 'down', 'right', 0.5, 'a.up', 0.5], ['cbm', 'del', ['return', 1.5], 0.5, 'a.left', 'a.down', 'a.right'],
  ],
  pad: [['Numpad7', 'Numpad8', 'Numpad9', 'n.plus'], ['Numpad4', 'Numpad5', 'Numpad6', 'n.minus'], ['Numpad1', 'Numpad2', 'Numpad3', 'n.point'], [['Numpad0', 2], ['n.enter', 2]]],
  middle: [0, 16, 1.4],
});

export const PLUS4: Board = homeBoard({
  look: { shell: '#393837', well: '#1a1918', tones: { light: '#cfc8b6', dark: '#8a8b89' }, ink: '#24211e', font: FONT, weight: 500, slope: SLOPE, round: 6 },
  type: TYPE, mods: MODS, tone: (id) => (/^(f\d|a\..*)$/.test(id) ? 'dark' : undefined),
  keys: {
    ...COMMON, ...ARROW_KEYS, ...colours(['BLK', 'WHT', 'RED', 'CYN', 'PUR', 'GRN', 'BLU', 'YEL', 'RVS ON', 'RVS OFF']),
    esc: { print: 'Esc', sent: named(XK.Escape) }, stop: { print: 'Run\nStop', sent: named(XK.End) }, lock: { print: 'Shift\nLock', sent: named(XK.Caps) },
    home: { print: 'Clear\nHome', sent: named(XK.Home) }, del: { print: 'Inst\nDel', sent: named(XK.BackSpace) }, return: { print: 'Return', sent: named(XK.Return) },
    ctrl: { print: 'Control', sent: held(XK.Control) }, 'ctrl.r': { print: 'Control', sent: held(XK.Control) },
    'shift.l': { print: 'Shift', sent: held(0xffe1) }, 'shift.r': { print: 'Shift', sent: held(0xffe2) },
    ...Object.fromEntries(['F1/F4', 'F2/F5', 'F3/F6'].map((print, i) => [`f${i + 1}`, { print, sent: fkey(i + 1) }])), f8: { print: 'HELP/F7', sent: fkey(8) },
  },
  blocks: [
    { at: [1.2, 0], rows: [[['f1', 1.8], 0.2, ['f2', 1.8], 0.2, ['f3', 1.8], 0.2, ['f8', 1.8]]], h: 0.6 },
    { at: [0, 0.95], rows: [
      ['esc', ...DIGITS, 'plus', 'minus', 'equals', 'home', 'del'], [['ctrl', 1.5], ...Q, 'at', 'pound', 'asterisk', ['ctrl.r', 1.5]],
      ['stop', 'lock', ...A, 'colon', 'semicolon', ['return', 2]], ['cbm', ['shift.l', 1.5], ...Z, 'comma', 'period', 'slash', ['shift.r', 1.5]],
      [3, ['Space', 9]],
    ] },
  ],
  loose: [
    { id: 'a.up', x: 15.05, y: 3.95, w: 1, h: 1 }, { id: 'a.left', x: 14.05, y: 4.45, w: 1, h: 1 }, { id: 'a.right', x: 16.05, y: 4.45, w: 1, h: 1 }, { id: 'a.down', x: 15.05, y: 4.95, w: 1, h: 1 },
  ],
  main: MAIN,
  more: [
    [['f1', 1.5], ['f2', 1.5], ['f3', 1.5], ['f8', 1.5], 'esc', 'lock'], ['plus', 'minus', 'equals', 'pound', 'asterisk', 'colon', 'semicolon', 'slash'],
    ['stop', 'home', 'del', 1.35, 'a.up', 1], [['ctrl', 1.5], ['shift.l', 1.5], 0.35, 'a.left', 'a.down', 'a.right'],
  ],
});
