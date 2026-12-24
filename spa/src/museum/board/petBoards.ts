// The keyboards of the Commodore PETs and the CBM 610 (MAIN and PAD in
// blender/hq/machines/pet2001_art.py, ROWS in cbm8032_art.py and cbm610_keys.py).
import { ARROW_KEYS, fkey, letters, padFigure, XK } from './commodoreBoards';
import { homeBoard, typing } from './homeBoard';
import { char, held, named, type HomeKey, type KeyPrint } from './homeKeys';
import { DIGITS, LETTER_ROWS, type Row } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
const SHIFTS: Record<string, KeyPrint> = {
  'shift.l': { print: 'SHIFT', sent: held(0xffe1) }, 'shift.r': { print: 'SHIFT', sent: held(0xffe2) }, Space: { print: '', name: 'Space', sent: named(0x20) },
  return: { print: 'RETURN', sent: named(XK.Return) }, home: { print: 'CLR\nHOME', sent: named(XK.Home) }, del: { print: 'INST\nDEL', sent: named(XK.BackSpace) },
  stop: { print: 'RUN\nSTOP', sent: named(XK.Escape) },
};
const cursor = (one: 'up' | 'left', other: 'down' | 'right', size: number): HomeKey['print'] => [
  { glyph: one, x: 0.5, y: 0.17, size: 4 }, { text: 'CRSR', x: 0.5, y: 0.5, size, anchor: 'middle' }, { glyph: other, x: 0.5, y: 0.83, size: 4 },
];
const CURSORS: Record<string, KeyPrint> = {
  down: { print: cursor('up', 'down', 9), name: 'Cursor up, down', sent: named(XK.Down) }, right: { print: cursor('left', 'right', 9), name: 'Cursor left, right', sent: named(XK.Right) },
};
const WIDE = 'Michroma, "Eurostile Extended", "Microgramma", "Helvetica Neue", Helvetica, Arial, sans-serif';

/** On the PET's flat keys the sign that comes with Shift stands above the character. The keys without one have it on the machine, but no way leads to it through VICE. */
const chiclet = (text: string, sign: string | undefined, sent = char(/[A-Z]/.test(text) ? text.toLowerCase() : text, /[A-Z]/.test(text) ? text : undefined)): KeyPrint => ({
  name: text, print: [...(sign ? [{ signs: sign, top: true, x: 0.5, y: 0.25, size: 11 }] : []), { text, x: 0.5, y: sign ? 0.7 : 0.5, size: 14, anchor: 'middle' }], sent,
});
const PET_SIGNS: Record<string, string> = {
  Q: 'disc', W: 'ring', E: 'h.2', R: 'h.8', T: 'v.2', Y: 'v.8', U: 'aSE', I: 'aSW', O: 'left.13+top.13', P: 'right.13+top.13', A: 'spade', S: 'heart', D: 'h.35', F: 'h.65',
  G: 'v.35', H: 'v.65', J: 'aNE', K: 'aNW', L: 'left.13+bot.13', Z: 'diam', X: 'club', C: 'h.5', V: 'x', B: 'v.5', N: 'up', M: 'dn',
};
const PET_ROW: [string, string, string?, number?][] = [
  ['excl', '!'], ['quote', '"'], ['number', '#'], ['dollar', '$'], ['percent', '%'], ['tick', "'"], ['and', '&'], ['back', '\\'], ['open', '('], ['close', ')'], ['colon', ':'], ['comma', ','],
  ['semicolon', ';'], ['question', '?'], ['at', '@'], ['less', '<'], ['more', '>'], ['bracket.l', '[', 'plus', 0x5b], ['bracket.r', ']', 'v.5', 0x5d],
  ['slash', '/', 'bot.22', XK.KpDivide], ['star', '*', 'right.22', XK.KpMultiply], ['plus', '+', 'teeR', XK.KpPlus], ['minus', '-', 'cNE', XK.KpMinus], ['equals', '='], ['point', '.', 'cSW', XK.KpPoint],
];
const PET_PAD = ['cSE', 'teeU', 'teeD', 'teeL', 'left.25', 'left.38', 'right.38', 'top.25', 'top.38', 'bot.38'];

/** The PET 2001: all keys the same size and close together, the figures only on the right. */
export const PET2001 = homeBoard({
  look: {
    shell: '#d9d5c6', well: '#1b1b1f', tones: { grey: '#a8a6b2', blue: '#92afc1', sand: '#bebbaf', red: '#8e0e20', teal: '#085488' }, ink: '#161618', font: WIDE, weight: 500,
    slope: { side: 2, back: 1.5, front: 4 }, round: 2, foot: 2, gap: 3,
  },
  type: { one: 14, pair: 12, word: 8 },
  mods: { 'shift.l': 'shift', 'shift.r': 'shift' },
  tone: (id) => (/^(down|right|rvs|stop)$/.test(id) ? 'teal' : /^(shift\..|return|home|del|Space)$/.test(id) ? 'red' : /^Digit|^point$/.test(id) ? 'sand' : /^Key|^colon$/.test(id) ? 'grey' : 'blue'),
  keys: {
    ...Object.fromEntries(Object.entries({ ...SHIFTS, ...CURSORS, rvs: { print: 'OFF\nRVS', sent: named(XK.Tab) } }).map(([id, key]) => [id, { ...(key as HomeKey), ink: '#f0efe9' }])),
    ...Object.fromEntries(LETTER_ROWS.flat().map((id) => [id, chiclet(id.slice(-1), PET_SIGNS[id.slice(-1)])])),
    ...Object.fromEntries(PET_ROW.map(([id, text, sign, keysym]) => [id, chiclet(text, sign, keysym ? named(keysym) : undefined)])),
    ...Object.fromEntries(DIGITS.map((id) => [id, chiclet(id.slice(-1), PET_PAD[Number(id.slice(-1))], padFigure(id.slice(-1)))])),
    left: { name: 'Left arrow sign', print: [{ signs: 'triUR', top: true, x: 0.5, y: 0.25, size: 11 }, { glyph: 'left', x: 0.5, y: 0.7, size: 6 }], sent: named(XK.End) },
    power: { name: 'Up arrow sign', print: [{ signs: 'pi', top: true, x: 0.5, y: 0.25, size: 11 }, { glyph: 'up', x: 0.5, y: 0.7, size: 6 }], sent: named(XK.PageDown) },
  },
  blocks: [
    { at: [0, 0], rows: [
      ['excl', 'quote', 'number', 'dollar', 'percent', 'tick', 'and', 'back', 'open', 'close', 'left'], [...Q, 'power'], [...A, 'colon'],
      [...Z, 'comma', 'semicolon', 'question'], ['shift.l', 'rvs', 'at', 'bracket.l', 'bracket.r', ['Space', 2], 'less', 'more', 'stop', 'shift.r'],
    ] },
    { at: [11.7, 0], rows: [
      ['home', 'down', 'right', 'del'], ['Digit7', 'Digit8', 'Digit9', 'slash'], ['Digit4', 'Digit5', 'Digit6', 'star'], ['Digit1', 'Digit2', 'Digit3', 'plus'],
      ['Digit0', 'point', 'minus', 'equals'],
    ] },
  ],
  loose: [{ id: 'return', x: 10, y: 2, w: 1, h: 2 }],
  main: typing('shift.l', 'del', [['stop', 1.25], ['quote', 1.25], ['Space', 3.25], 'comma', 'point', ['return', 2.75]], 'question'),
  more: [
    ['excl', 'quote', 'number', 'dollar', 'percent', 'tick', 'and', 'back', 'open', 'close'],
    ['at', 'bracket.l', 'bracket.r', 'less', 'more', 'left', 'power', 'colon', 'semicolon', 'question'],
    ['plus', 'minus', 'star', 'slash', 'equals', 'point', 'comma'],
    [['shift.l', 1.3], 'rvs', 'stop', 'home', 'del', 'down', 'right', ['return', 1.3]],
  ],
});

const BUSINESS: Record<string, KeyPrint> = Object.fromEntries(['!', '"', '#', '$', '%', '&', "'", '(', ')', ''].map((upper, i) => {
  const digit = DIGITS[i].slice(-1);
  return [DIGITS[i], { print: upper ? `${upper}|${digit}` : digit, sent: char(digit, upper || undefined) }];
}));

/** The CBM 8032: dark keys, and the arrow signs, the brackets and ESC where a typist looks for them. */
export const CBM8032 = homeBoard({
  look: { shell: '#d9d5c6', well: '#17181c', tones: { dark: '#25262b' }, ink: '#e2e2e0', font: WIDE, weight: 400, slope: { side: 4, back: 2, front: 11 }, round: 6 },
  type: { one: 15, pair: 12, word: 8 },
  mods: { 'shift.l': 'shift', 'shift.r': 'shift' },
  keys: {
    ...SHIFTS, ...CURSORS, ...letters({}), ...BUSINESS,
    left: { print: '^left', name: 'Left arrow sign', sent: char('~') }, power: { print: '^up', name: 'Up arrow sign', sent: char('^') },
    colon: { print: '*|:', sent: char(':', '*') }, minus: { print: '=|-', sent: char('-', '=') }, tab: { print: 'TAB', sent: named(XK.Tab) }, esc: { print: 'ESC', sent: fkey(1) },
    lock: { print: 'SHIFT\nLOCK', sent: named(XK.Caps) }, semicolon: { print: '+|;', sent: char(';', '+') }, at: { print: '@', sent: char('@') },
    'bracket.l': { print: '[', sent: char('[') }, 'bracket.r': { print: ']', sent: char(']') }, back: { print: '\\', sent: char('\\') },
    comma: { print: '<|,', sent: char(',', '<') }, period: { print: '>|.', sent: char('.', '>') }, slash: { print: '?|/', sent: char('/', '?') },
    rvs: { print: 'OFF\nRVS', sent: fkey(2) }, repeat: { print: 'REPEAT', sent: named(XK.PageDown) },
    ...Object.fromEntries([...'0123456789'].map((n) => [`Numpad${n}`, { print: n, name: `${n} on the number pad`, sent: char(n) }])), 'n.point': { print: '.', sent: char('.') },
  },
  blocks: [
    { at: [0.25, 0], rows: [['left', ...DIGITS, 'colon', 'minus', 'power', 'right', 'stop'], [['tab', 1.5], ...Q, 'bracket.l', 'back', 'down', 'del']] },
    { at: [0, 2], rows: [['esc', 'lock', ...A, 'semicolon', 'at', 'bracket.r', ['return', 2]], ['rvs', ['shift.l', 1.5], ...Z, 'comma', 'period', 'slash', ['shift.r', 1.5], 'repeat', 'home']] },
    { at: [3.4, 4], rows: [[['Space', 9]]] },
    { at: [16.94, 0], rows: [['Numpad7', 'Numpad8', 'Numpad9'], ['Numpad4', 'Numpad5', 'Numpad6'], ['Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'n.point']] },
  ],
  main: typing('shift.l', 'del', [['stop', 1.25], ['esc', 1.25], ['Space', 3.25], 'comma', 'period', ['return', 2.75]], 'semicolon'),
  more: [
    [['tab', 1.4], 'esc', 'rvs', 'repeat', 'lock', 'stop', 'home', 'del'], ['left', 'power', 'colon', 'minus', 'at', 'bracket.l', 'bracket.r', 'back', 'semicolon', 'slash'],
    [['shift.l', 1.5], 'down', 'right', ['return', 2]],
  ],
  pad: [['Numpad7', 'Numpad8', 'Numpad9'], ['Numpad4', 'Numpad5', 'Numpad6'], ['Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'n.point']],
  middle: [0, 16.25],
});

const CBM610_SIGNS: Record<string, string> = {
  ...PET_SIGNS, O: 'left.13+top.13', P: 'right.13+top.13', D: 'h.4', F: 'h.6', G: 'v.4', H: 'v.6', L: 'x', V: 'h.55', N: 'v.55', M: 'dn',
};
/** The CBM 610 of 1982: ten function keys in a row of their own, and a pad with an ENTER key. */
export const CBM610 = homeBoard({
  look: { shell: '#d6d1c4', well: '#2a2523', tones: { light: '#aca596', dark: '#7a7268' }, ink: '#1e1b20', font: WIDE, weight: 400, slope: { side: 4, back: 2, front: 12 }, round: 6 },
  type: { one: 15, pair: 12, word: 8 },
  mods: { 'shift.l': 'shift', 'shift.r': 'shift', ctrl: 'ctrl', cbm: 'chr' },
  tone: (id) => (/^(esc|tab|lock|shift\..|cbm|ctrl|f\d+|home|rvs|norm|stop|del|return)$/.test(id) ? 'dark' : undefined),
  keys: {
    ...SHIFTS, ...letters(CBM610_SIGNS),
    ...Object.fromEntries(['!', '@', '#', '$', '%', '^up', '&', '*', '(', ')'].map((upper, i) => {
      const digit = DIGITS[i].slice(-1);
      return [DIGITS[i], { print: `${upper}|${digit}`, signs: ['left.5', 'bot.5', 'top.14', 'bot.14', 'left.14', 'right.14', 'qNW', 'qSW', 'qNW+qSE', 'qSE'][i], sent: char(digit, upper === '^up' ? '^' : upper) }];
    })),
    stop: { print: 'RUN\nSTOP', sent: named(XK.PageUp) }, esc: { print: 'ESC', sent: named(XK.Escape) }, tab: { print: 'TAB', sent: named(XK.Tab) },
    lock: { print: 'SHIFT\nLOCK', sent: named(XK.Caps) }, ctrl: { print: 'CTRL', sent: held(XK.Control) }, cbm: { print: '^cbm', sent: held(XK.ControlR) },
    minus: { print: '–', name: 'Minus', signs: 'qNE', sent: char('-') }, equals: { print: '+|=', signs: 'triUL', sent: char('=', '+') },
    left: { print: '£|^left', name: 'Left arrow sign', signs: 'triUR', sent: char('\\', '|') }, 'bracket.l': { print: '[', signs: 'left.13+bot.13', sent: char('[') },
    'bracket.r': { print: ']', signs: 'right.13+bot.13', sent: char(']') }, semicolon: { print: ':|;', signs: 'chkL', sent: char(';', ':') }, quote: { print: '”|’', name: 'Quotation mark', signs: 'chkD', sent: char("'", '"') },
    pi: { print: 'π', signs: 'chk', sent: fkey(11) }, comma: { print: '<|,', signs: 'up', sent: char(',', '<') }, period: { print: '>|.', sent: char('.', '>') }, slash: { print: '?|/', sent: char('/', '?') },
    ...Object.fromEntries(Array.from({ length: 10 }, (_, i) => [`f${i + 1}`, { print: `F${i + 1}`, sent: fkey(i + 1) }])),
    ...ARROW_KEYS,
    rvs: { print: 'OFF\nRVS', sent: named(XK.End) }, norm: { print: 'NORM\nGRAPH', sent: named(XK.PageDown) },
    ...Object.fromEntries([...'0123456789'].map((n, i) => [`Numpad${n}`, { print: n, name: `${n} on the number pad`, signs: ['cNE', 'cSE', 'cSW', 'plus', 'teeU', 'teeD', 'teeL', 'left.14', 'left.38', 'right.25'][i], sent: padFigure(n) }])),
    'n.question': { print: '?', signs: 'top.14', sent: char('?') }, 'n.ce': { print: 'CE', signs: 'top.38', sent: named(XK.Delete) }, 'n.star': { print: '*', signs: 'bot.22', sent: named(XK.KpMultiply) },
    'n.slash': { print: '/', signs: 'bot.14', sent: named(XK.KpDivide) }, 'n.minus': { print: '–', name: 'Minus', signs: 'right.14', sent: named(XK.KpMinus) }, 'n.plus': { print: '+', signs: 'teeR', sent: named(XK.KpPlus) },
    'n.point': { print: '.', signs: 'cNW', sent: named(XK.KpPoint) }, 'n.double': { print: '00', sent: named(XK.Insert) }, 'n.enter': { print: 'ENTER', sent: named(XK.KpEnter) },
  },
  blocks: [
    { at: [0, 0], rows: [Array.from({ length: 10 }, (_, i) => `f${i + 1}`)] }, { at: [11, 0], rows: [['a.down', 'a.up', 'a.left', 'a.right']] },
    { at: [15.7, 0], rows: [['home', 'rvs', 'norm', 'stop']] },
    { at: [0, 1.6], rows: [['esc', ...DIGITS, 'minus', 'equals', 'left', 'del'], [['tab', 1.5], ...Q, 'bracket.l', 'bracket.r']] },
    { at: [0.25, 3.6], rows: [[['lock', 1.5], ...A, 'semicolon', 'quote', 'pi'], [['shift.l', 2], ...Z, 'comma', 'period', 'slash', ['shift.r', 1.5], 'cbm'], [1.25, ['ctrl', 1.5], ['Space', 9]]] },
    { at: [15.7, 1.6], rows: [['n.question', 'n.ce', 'n.star', 'n.slash'], ['Numpad7', 'Numpad8', 'Numpad9', 'n.minus'], ['Numpad4', 'Numpad5', 'Numpad6', 'n.plus'], ['Numpad1', 'Numpad2', 'Numpad3']] },
    { at: [15.2, 5.6], rows: [[['Numpad0', 1.5], 'n.point', 'n.double']] },
  ],
  loose: [{ id: 'return', x: 13.75, y: 2.6, w: 1.25, h: 2 }, { id: 'n.enter', x: 18.7, y: 4.6, w: 1, h: 2 }],
  main: typing('shift.l', 'del', [['ctrl', 1.25], ['cbm', 1.25], ['Space', 3.25], 'comma', 'period', ['return', 2.75]], 'quote'),
  more: [
    Array.from({ length: 10 }, (_, i) => `f${i + 1}`), ['esc', 'minus', 'equals', 'left', 'bracket.l', 'bracket.r', 'semicolon', 'quote', 'pi', 'slash'],
    ['tab', 'lock', 'home', 'rvs', 'norm', 'stop', 'a.up'], ['shift.l', 'ctrl', 'cbm', 'del', 'a.left', 'a.down', 'a.right'],
  ],
  pad: [
    ['n.question', 'n.ce', 'n.star', 'n.slash'], ['Numpad7', 'Numpad8', 'Numpad9', 'n.minus'], ['Numpad4', 'Numpad5', 'Numpad6', 'n.plus'], ['Numpad1', 'Numpad2', 'Numpad3', 'n.point'],
    ['Numpad0', 'n.double', ['n.enter', 2]],
  ] as Row[],
  middle: [0, 15, 1.6],
});
