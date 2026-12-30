// The keyboards of the Macintosh and the Lisa (blender/hq/machines: shared/apple_ext2_input.py, shared/apple_pro_input.py, lisa/layout.py).
import type { Board, BoardLook } from './boardTypes';
import { ARROWS, half, more, numbers } from './fullPages';
import { homeBoard, typing } from './homeBoard';
import { US, type HomeKey, type KeyPrint, type Type } from './homeKeys';
import { F } from './pcBoard';
import { DIGITS, LETTER_ROWS, type Row } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
export const SLANTED = '"Univers Condensed", "Barlow Semi Condensed", "Arial Narrow", "Roboto Condensed", Arial, sans-serif';
/** Command, Option and Control are the keys of a PC that a Mac's emulator takes for them. */
export const LATCHES = /^(Shift|Control|Alt|Meta)(Left|Right)$/;
export const command = (apple: 'apple' | 'appleOpen', y: number): HomeKey => ({ print: [{ sign: apple, x: 0.24, y, size: 6.5 }, { sign: 'command', x: 0.74, y, size: 6 }], name: 'Command' });
const small = (text: string, y = 0.2) => ({ text, x: 0.12, y, size: 6.5 });
/** A key of the Extended Keyboard that has a second name for a PC. */
export const both = (name: string, over: string, size: number): HomeKey => ({ name, print: [...over.split('\n').map((line, i) => small(line, 0.18 + i * 0.2)), { text: name, x: 0.12, y: 0.68, size }] });

const TYPING: Row[] = [
  ['Backquote', ...DIGITS, 'Minus', 'Equal', ['Backspace', 2]], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight', ['Backslash', 1.5]],
  [['CapsLock', 1.75], ...A, 'Semicolon', 'Quote', ['Enter', 2.25]], [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.75]],
  [['ControlLeft', 1.5], ['AltLeft', 1.25], ['MetaLeft', 1.5], ['Space', 6.5], ['MetaRight', 1.5], ['AltRight', 1.25], ['ControlRight', 1.5]],
];
export const COMMON: Record<string, KeyPrint> = {
  ...US, ...ARROWS, Minus: '—|-', Escape: 'esc', Backspace: 'delete', Tab: 'tab', CapsLock: 'caps lock', Enter: 'return', ShiftLeft: 'shift', ShiftRight: 'shift', ControlLeft: 'control', ControlRight: 'control',
  Space: '', Insert: 'help', Home: 'home', PageUp: 'page\nup', PageDown: 'page\ndown', End: 'end', Delete: { print: 'del', name: 'Forward delete' }, NumLock: 'clear',
  'pad.equals': '=', NumpadDivide: '/', NumpadMultiply: '*', NumpadSubtract: '-', NumpadAdd: '+', NumpadDecimal: '.', NumpadEnter: 'enter',
};

interface Extended {
  look: BoardLook;
  type: Type;
  keys: Record<string, KeyPrint>;
  /** Between Esc and F1, and between the fours of function keys. */
  gaps: [number, number];
  /** Where the row of figures, the keys beside it and the number pad begin. */
  figures: number;
  nav: number;
  pad: number;
  caps: number;
  /** Keys above the number pad: none of them is known to an emulator. */
  above: Row;
  /** The rows of function keys, if they do not stand in fours: over the letters, and over the keys beside them. */
  top?: [Row, Row];
}
export const extended = ({
  look, type, keys, gaps: [first, next], figures, nav, pad, caps, above,
  top = [['Escape', first, ...F(1, 4), next, ...F(5, 8), next, ...F(9, 12)], ['PrintScreen', 'ScrollLock', 'Pause']],
}: Extended): Board => homeBoard({
  look, type, keys: { ...COMMON, PrintScreen: 'F13', ScrollLock: 'F14', Pause: 'F15', ...keys }, latches: LATCHES,
  codes: { 'pad.equals': [], F16: [], ...Object.fromEntries(above.flatMap((one) => (typeof one === 'string' ? [[one, []]] : []))) },
  blocks: [
    { at: [0, 0], rows: [top[0]] }, { at: [nav, 0], rows: [top[1]] }, { at: [pad, 0], rows: [above] },
    { at: [0, figures], rows: TYPING.map((row, i) => (i === 2 ? [['CapsLock', caps], 1.75 - caps, ...row.slice(1)] : row)) },
    { at: [nav, figures], rows: [['Insert', 'Home', 'PageUp'], ['Delete', 'End', 'PageDown'], [], [1, 'ArrowUp'], ['ArrowLeft', 'ArrowDown', 'ArrowRight']] },
    { at: [pad, figures], rows: [
      ['NumLock', 'pad.equals', 'NumpadDivide', 'NumpadMultiply'], ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadAdd'], ['Numpad1', 'Numpad2', 'Numpad3'],
      [['Numpad0', 2], 'NumpadDecimal'],
    ] },
  ],
  loose: [{ id: 'NumpadEnter', x: pad + 3, y: figures + 3, w: 1, h: 2 }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['MetaLeft', 1.5], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.5]]),
  more: more('AltLeft'),
  pad: numbers(['NumLock', '', 'NumpadDivide', 'NumpadMultiply'], ['NumpadSubtract', 'NumpadAdd'], ['PrintScreen', 'ScrollLock', 'Pause', 'CapsLock', '', '', 'ShiftLeft', 'ControlLeft', 'AltLeft', 'MetaLeft']),
  middle: [0, 15, figures],
});

/** The Extended Keyboard II of 1990. */
export const EXTENDED_II = extended({
  look: {
    shell: '#cfcbc1', well: '#4c4a46', tones: { key: '#dad8d1' }, ink: '#424452', slanted: true, font: SLANTED, weight: 500, slope: { side: 3, back: 2, front: 7 }, round: 4,
  },
  type: { one: 15, pair: 12.5, word: 10.5, low: true },
  keys: {
    AltLeft: both('option', 'alt', 10.5), AltRight: both('option', 'alt', 10.5), MetaLeft: command('appleOpen', 0.6), MetaRight: command('appleOpen', 0.6),
    PrintScreen: both('F13', 'print\nscreen', 10.5), ScrollLock: both('F14', 'scroll\nlock', 10.5), Pause: both('F15', 'pause', 10.5), Insert: both('help', 'ins', 10.5), NumLock: both('clear', 'num\nlock', 10.5),
    CapsLock: 'caps\nlock', power: { print: [{ text: '◁', x: 0.5, y: 0.5, size: 15, anchor: 'middle' }], name: 'Power' },
  },
  gaps: [1, 0.5], figures: 1.96, nav: 15.45, pad: 18.98, caps: 1.75, above: [3, 'power'],
});

/** The Pro Keyboard of 2000: black keys in a clear case. */
export const APPLE_PRO = extended({
  look: {
    shell: '#b9bec4', well: '#0d0e10', tones: { key: '#212327' }, ink: '#eceef0', slanted: true, font: SLANTED, weight: 500, slope: { side: 3, back: 2, front: 5 }, round: 5,
  },
  type: { one: 15.5, pair: 13, word: 10.5, low: true },
  keys: {
    AltLeft: both('option', 'alt', 10.5), AltRight: both('option', 'alt', 10.5), MetaLeft: command('appleOpen', 0.6), MetaRight: command('appleOpen', 0.6), NumLock: both('clear', 'num\nlock', 10.5),
    'vol.down': { print: 'vol\n-', name: 'Volume down' }, 'vol.up': { print: 'vol\n+', name: 'Volume up' }, mute: 'mute', eject: 'eject',
  },
  gaps: [0.667, 0.667], figures: 1, nav: 15.565, pad: 19.13, caps: 1.5, above: ['vol.down', 'vol.up', 'mute', 'eject'],
});

/** The first Macintosh's block of 58 keys, which the Lisa has as well. */
const compact = (bottom: Row): Row[] => [
  ['Backquote', ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.5]], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight', 'Backslash'], [['CapsLock', 1.75], ...A, 'Semicolon', 'Quote', ['Enter', 1.75]],
  [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.25]], bottom,
];
const HELVETICA = '"Nimbus Sans", Helvetica, Arial, "Liberation Sans", sans-serif';
const FIRST: Record<string, KeyPrint> = {
  ...US, Minus: '—|-', Backspace: 'Backspace', Tab: 'Tab', CapsLock: 'Caps\nLock', Enter: 'Return', ShiftLeft: 'Shift', ShiftRight: 'Shift', AltLeft: 'Option', 'option.right': 'Option', Space: '',
};
const SHORT: Row[] = [['Backquote', 'Minus', 'Equal', 'BracketLeft', 'BracketRight', 'Backslash'], ['Semicolon', 'Quote', 'Slash', ['Tab', 1.5], ['CapsLock', 1.5]]];

/** The M0110 of 1984, without arrows and without a Control key. */
export const M0110: Board = homeBoard({
  look: { shell: '#c9bf9f', well: '#3f3b33', tones: { key: '#928a7a' }, ink: '#2e2e34', font: HELVETICA, weight: 700, slope: { side: 5, back: 3, front: 9 }, round: 5 },
  type: { one: 14, pair: 12, word: 9.5, corner: true },
  keys: { ...FIRST, ControlLeft: { print: '^command', name: 'Command' }, ControlRight: 'Enter' },
  codes: { 'option.right': ['AltLeft'] }, latches: /^(Shift|Alt)(Left|Right)$|^ControlLeft$|^option/,
  blocks: [{ at: [0, 0], rows: compact([1, 'AltLeft', ['ControlLeft', 1.5], ['Space', 7.5], ['ControlRight', 1.5], 'option.right']) }],
  main: typing('ShiftLeft', 'Backspace', [['AltLeft', 1.25], ['ControlLeft', 1.25], ['Space', 3.5], 'Comma', 'Period', ['Enter', 2.5]]),
  more: [...SHORT, [half('ShiftLeft'), half('AltLeft'), half('ControlLeft'), ['ControlRight', 2]]],
});

/** The Lisa's keyboard, in the same case as its pad. The pad's upper right keys are arrows with Shift. */
export const LISA: Board = homeBoard({
  look: { shell: '#cbc2aa', well: '#3c3933', tones: { key: '#918773' }, ink: '#262523', font: HELVETICA, weight: 700, slope: { side: 5, back: 3, front: 9 }, round: 5 },
  type: { one: 14, pair: 12, word: 9.5, corner: true },
  keys: {
    ...FIRST, AltLeft: { print: '^apple', name: 'Apple' }, option: 'Option', 'option.right': 'Option', enter: 'Enter', clear: 'Clear', NumpadEnter: 'Enter',
    NumpadSubtract: '-', NumpadAdd: '^left|+', NumpadMultiply: '^right|*', NumpadDivide: '^up|/', 'pad.comma': '^down|,', NumpadDecimal: '.',
  },
  codes: {
    option: [], 'option.right': [], enter: ['NumpadEnter'], clear: ['Escape'], 'pad.comma': ['Comma'], NumpadDecimal: ['Period'],
    ...Object.fromEntries([...'0123456789'].map((n) => [`Numpad${n}`, [`Digit${n}`]])),
  },
  blocks: [
    { at: [0, 0], rows: compact([1, 'option', ['AltLeft', 1.5], ['Space', 7.5], ['enter', 1.5], 'option.right']) },
    { at: [16.5, 0], rows: [
      ['clear', 'NumpadSubtract', 'NumpadAdd', 'NumpadMultiply'], ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadDivide'], ['Numpad4', 'Numpad5', 'Numpad6', 'pad.comma'], ['Numpad1', 'Numpad2', 'Numpad3'],
      [['Numpad0', 2], 'NumpadDecimal'],
    ] },
  ],
  loose: [{ id: 'NumpadEnter', x: 19.5, y: 3, w: 1, h: 2 }],
  main: typing('ShiftLeft', 'Backspace', [['AltLeft', 1.5], ['Space', 4], 'Comma', 'Period', ['Enter', 3]]),
  more: [...SHORT, [half('ShiftLeft'), half('AltLeft'), ['enter', 2], half('clear')]],
  pad: [
    ['clear', 'NumpadSubtract', 'NumpadAdd', 'NumpadMultiply'], ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadDivide'], ['Numpad4', 'Numpad5', 'Numpad6', 'pad.comma'], ['Numpad1', 'Numpad2', 'Numpad3', 'NumpadDecimal'],
    ['ShiftLeft', ['Numpad0', 2], 'NumpadEnter'],
  ],
  middle: [0, 14.5],
});
