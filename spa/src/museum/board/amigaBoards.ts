// The keyboards of the Amigas (key_list in blender/hq/machines/a500_keys.py and
// a1000_keys.py, layout in a3000_kbd.py). The station's keymap makes PC keys of theirs.
import type { BoardLook } from './boardTypes';
import { homeBoard, typing } from './homeBoard';
import { figures, US, type KeyPrint } from './homeKeys';
import { DIGITS, LETTER_ROWS, type Row } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
const HELVETICA = 'Helvetica, Arial, "Liberation Sans", sans-serif';
const LATCHES = /^(Shift|Control|Alt|Meta)(Left|Right)$/;
const F = Array.from({ length: 10 }, (_, i) => `F${i + 1}`);
/** Hardly slanted at the sides, with the print in the corner. */
const SLOPE = { side: 4, back: 2, front: 8 };
const TYPE = { one: 14.5, pair: 11, word: 8, corner: true };

const KEYS: Record<string, KeyPrint> = {
  ...US, Backslash: '¦|\\', Minus: '—|-', Escape: 'Esc', Backspace: { print: '^backspace', name: 'Backspace' }, Tab: '^tab', Enter: '^enter', ControlLeft: 'Ctrl', CapsLock: 'Caps\nLock',
  ShiftLeft: '^shift', ShiftRight: '^shift', AltLeft: 'Alt', AltRight: 'Alt', MetaLeft: { print: '^amiga', name: 'Left Amiga' }, MetaRight: { print: '^amigaOpen', name: 'Right Amiga' },
  Space: '', Delete: 'Del', Home: 'Help', ArrowUp: '^up', ArrowDown: '^down', ArrowLeft: '^left', ArrowRight: '^right',
  'pad.open': '(', 'pad.close': ')', NumpadDivide: '/', NumpadMultiply: '*', NumpadSubtract: '-', NumpadAdd: '+', NumpadDecimal: '.', NumpadEnter: 'Enter',
};
/** The disk of this machine is Danish. */
const DANISH: Record<string, KeyPrint> = {
  ...figures(['!', '"', '#', '¤', '%', '&', '/', '(', ')', '=']), Minus: '?|+', Equal: '`|´', Backslash: '||\\', BracketLeft: 'Å', BracketRight: '^|¨',
  Semicolon: 'Æ', Quote: 'Ø', Comma: ';|,', Period: ':|.', Slash: '_|-',
};
const GREYS = /^(Escape|F\d+|Backquote|Backspace|Tab|Control.*|CapsLock|Enter|Shift.*|Alt.*|Meta.*|Delete|Home|pad\..*|Numpad(Divide|Multiply|Subtract|Add|Enter))$/;

const MAIN = typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['MetaLeft', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]);
const MORE: Row[] = [
  F, ['Escape', 'Backquote', 'Minus', 'Equal', 'Backslash', 'BracketLeft', 'BracketRight', 'Semicolon', 'Quote', 'Slash'],
  ['Tab', 'CapsLock', 'Delete', 'Home', 'Backspace', 1, 'ArrowUp', 1], ['ShiftLeft', 'ControlLeft', 'AltLeft', 'MetaLeft', 'MetaRight', 'ArrowLeft', 'ArrowDown', 'ArrowRight'],
];

/** The 94 keys of the A500, the A2000 and the A3000. */
const amiga = (look: Pick<BoardLook, 'shell' | 'tones' | 'ink'>, keys: Record<string, KeyPrint> = {}) => homeBoard({
  look: { well: '#35322d', font: HELVETICA, weight: 700, slope: SLOPE, round: 4, ...look },
  type: TYPE, keys: { ...KEYS, ...keys }, latches: LATCHES, codes: { 'pad.open': [], 'pad.close': [] },
  tone: (id) => (GREYS.test(id) ? 'grey' : undefined),
  blocks: [
    { at: [0, 0], rows: [['Escape', 0.55, ...F.slice(0, 5).map((id): [string, number] => [id, 1.25]), 0.6, ...F.slice(5).map((id): [string, number] => [id, 1.25])]] },
    { at: [0, 1.4], rows: [
      [['Backquote', 1.5], ...DIGITS, 'Minus', 'Equal', 'Backslash', 'Backspace'], [['Tab', 2], ...Q, 'BracketLeft', 'BracketRight'],
      [['ControlLeft', 1.25], 'CapsLock', ...A, 'Semicolon', 'Quote'], [['ShiftLeft', 2.75], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.75]],
      [0.75, ['AltLeft', 1.25], ['MetaLeft', 1.25], ['Space', 9], ['MetaRight', 1.25], ['AltRight', 1.25]],
    ] },
    { at: [16, 1.4], rows: [[['Delete', 1.5], ['Home', 1.5]], [], [1, 'ArrowUp'], ['ArrowLeft', 'ArrowDown', 'ArrowRight']] },
    { at: [19.5, 1.4], rows: [
      ['pad.open', 'pad.close', 'NumpadDivide', 'NumpadMultiply'], ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadAdd'],
      ['Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'NumpadDecimal'],
    ] },
  ],
  loose: [{ id: 'Enter', x: 13.25, y: 2.4, w: 2.25, h: 2, notch: { w: 0.75, h: 1 } }, { id: 'NumpadEnter', x: 22.5, y: 4.4, w: 1, h: 2 }],
  main: MAIN, more: MORE,
  pad: [
    ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadAdd'], ['Numpad1', 'Numpad2', 'Numpad3', 'NumpadMultiply'],
    ['Numpad0', 'NumpadDecimal', 'NumpadDivide', 'NumpadEnter'],
  ],
  middle: [0, 15.5, 1.4],
});
export const A500 = amiga({ shell: '#cbc2ae', tones: { light: '#d5ccba', grey: '#8f887e' }, ink: '#232629' }, DANISH);
export const A3000 = amiga({ shell: '#d6d1c4', tones: { light: '#dedbd1', grey: '#908e8a' }, ink: '#222427' });

/** The keyboard that slides under the A1000: the arrows round its Return key, and the Amiga keys in red. */
export const A1000 = homeBoard({
  look: { shell: '#c9c3b4', well: '#3a372f', tones: { light: '#cbc8c0', grey: '#8f8c86' }, ink: '#26324e', font: HELVETICA, weight: 700, slope: SLOPE, round: 4 },
  type: { ...TYPE, word: 7.5 }, latches: LATCHES,
  keys: {
    ...KEYS, Escape: 'ESC', Delete: 'DEL', Home: 'HELP', ControlLeft: 'CTRL', CapsLock: 'CAPS\nLOCK', AltLeft: 'ALT', AltRight: 'ALT', NumpadEnter: 'ENTER',
    MetaLeft: { print: '^amiga', name: 'Left Amiga', ink: '#b8303a' }, MetaRight: { print: '^amigaOpen', name: 'Right Amiga', ink: '#b8303a' },
  },
  tone: (id) => (/^(Escape|F\d+|Delete)$/.test(id) ? 'grey' : undefined),
  blocks: [
    { at: [0, 0], rows: [
      ['Escape', 0.5, ...F.slice(0, 5).map((id): [string, number] => [id, 1.25]), 0.5, ...F.slice(5).map((id): [string, number] => [id, 1.25]), 0.5, 'Delete'],
      [['Backquote', 1.25], ...DIGITS, 'Minus', 'Equal', 'Backslash', ['Backspace', 1.75]], [['Tab', 1.75], ...Q, 'BracketLeft', 'BracketRight', 1.25, 'Home'],
      ['ControlLeft', 'CapsLock', ...A, 'Semicolon', 'Quote', 2, 'ArrowUp'], [['ShiftLeft', 2.5], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5], 'ArrowLeft', 'ArrowRight'],
      [1.25, ['AltLeft', 1.25], ['MetaLeft', 1.25], ['Space', 7.5], ['MetaRight', 1.25], ['AltRight', 1.25], 1.25, 'ArrowDown'],
    ] },
    { at: [17.3, 1], rows: [['Numpad7', 'Numpad8', 'Numpad9'], ['Numpad4', 'Numpad5', 'Numpad6'], ['Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'NumpadDecimal'], ['NumpadSubtract', ['NumpadEnter', 2]]] },
  ],
  loose: [{ id: 'Enter', x: 13, y: 2, w: 2, h: 2, notch: { w: 0.75, h: 1 } }],
  main: MAIN, more: MORE,
  pad: [['Numpad7', 'Numpad8', 'Numpad9'], ['Numpad4', 'Numpad5', 'Numpad6'], ['Numpad1', 'Numpad2', 'Numpad3'], ['Numpad0', 'NumpadDecimal', 'NumpadSubtract', 'NumpadEnter']],
  middle: [0, 16, 1],
});
