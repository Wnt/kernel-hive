// The keyboards of the Alto, the Star, the 6085 and the PERQ (blender/hq/machines: alto_art.py, star8010_art.py, xdr6085_kbd.py, perq_desk.py).
// Their own keys ride the keys of a PC that each emulator has for them.
import type { Board, BoardLook } from './boardTypes';
import { ARROWS, half, SIGN_ROW } from './fullPages';
import { homeBoard, typing } from './homeBoard';
import { US, type KeyPrint } from './homeKeys';
import { HELVETICA } from './pcBoard';
import { DIGITS, LETTER_ROWS, type Row } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
const wide = (w: number, ...ids: string[]): Row => ids.map((id) => [id, w]);

/** The Alto of 1973. Its rows stand a quarter of a key apart, and three keys have no print. */
export const ALTO = homeBoard({
  look: {
    shell: '#cfc7b5', well: '#2b2927', tones: { light: '#a0978b', dark: '#3f3c38' }, ink: '#1c1b19', font: HELVETICA, weight: 500, slope: { side: 5, back: 3, front: 9 }, round: 4,
  },
  type: { one: 16, pair: 12.5, word: 9.5 },
  keys: {
    ...US, Digit6: '~|6', Minus: '—|-', ArrowDown: { print: 'LF', name: 'Line feed', ink: '#e8e6de' }, ArrowLeft: { print: '^up\n^left', name: 'Arrows' },
    F1: { print: '', name: 'Upper blank key' }, F2: { print: '', name: 'Middle blank key' }, F3: { print: '', name: 'Lower blank key' }, Space: '',
    ...Object.fromEntries(Object.entries({ Escape: 'ESC', F4: 'LOCK', Delete: 'DEL', Backspace: 'BS', Tab: 'TAB', ControlLeft: 'CTRL', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', Enter: 'RETURN' }).map(([id, print]) => [id, { print, ink: '#e8e6de' }])),
  },
  tone: (id) => (/^(Escape|F4|ArrowDown|Delete|Backspace|Tab|Control|Shift|Enter)/.test(id) ? 'dark' : undefined),
  blocks: [
    { at: [0.75, 0], rows: [['Escape', ...DIGITS, 'Minus', 'Equal', 'Backslash', 'ArrowDown', 'Delete']] },
    { at: [0.25, 1], rows: [[['Tab', 2], ...Q, 'BracketLeft', 'BracketRight', 'ArrowLeft', 'Backspace', 'F1']] },
    { at: [0.5, 2], rows: [[['ControlLeft', 2], ...A, 'Semicolon', 'Quote', ['Enter', 2], 'F2']] },
    { at: [0, 3], rows: [['F4', ['ShiftLeft', 2], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2], 'F3']] }, { at: [3.5, 4], rows: [[['Space', 8.8]]] },
  ],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['ArrowLeft', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['Escape', 'Tab', 'F4', 'ArrowDown', 'Delete', 'Backspace'], ['Minus', 'Equal', 'BracketLeft', 'BracketRight', 'Backslash', 'Semicolon', 'Quote', 'Slash'],
    [['ShiftLeft', 1.5], ['ControlLeft', 1.5], 'F1', 'F2', 'F3', ['Enter', 1.5]],
  ],
});

/** The keys on both sides of a Star name what is done to the thing that is chosen. */
const STAR_LEFT: Row[] = [['F1', ['F2', 1.5]], ['F3', ['F4', 1.5]], ['F5', ['F6', 1.5]], ['F7', ['F8', 1.5]]];
const STAR_KEYS: Record<string, KeyPrint> = {
  F1: 'AGAIN', F2: 'DELETE', F3: 'FIND', F4: 'COPY', F5: 'SAME', F6: 'MOVE', F7: 'OPEN', F8: "PROP'S", F9: 'CENTER', F10: 'BOLD', F11: 'ITALICS', F12: 'UNDER-\nLINE', PrintScreen: 'SUPER-\nSCRIPT', ScrollLock: 'SUB-\nSCRIPT',
  Pause: 'LARGER\nSMALLER', NumLock: 'DEFAULTS', Home: 'SKIP\nNEXT', End: "DEF'N\nEXPAND", ArrowUp: 'HELP', ArrowLeft: 'MARGINS', Backslash: 'FONT', ArrowDown: 'KEYBOARD', PageUp: 'UNDO', PageDown: { print: 'STOP', tone: 'red' },
};
/** The Xerox 8010 of 1981. */
export const STAR: Board = homeBoard({
  look: {
    shell: '#d6ccb8', well: '#232220', tones: { black: '#343332', dark: '#4a4744', red: '#a83a30' }, ink: '#e8e5d7', font: HELVETICA, weight: 500, slope: { side: 4, back: 2, front: 8 }, round: 5,
  },
  type: { one: 16, pair: 12.5, word: 9 },
  keys: {
    ...US, ...STAR_KEYS, Digit6: '¢|6', Minus: '—', Quote: '”|’', Backquote: { print: '“|‘', name: 'Opening quote' }, ArrowRight: { print: '^tab', name: 'Tab' }, Backspace: '^backspace', Tab: { print: '¶ →', name: 'Paragraph tab' },
    Enter: '^enter', CapsLock: 'LOCK', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', Space: '',
  },
  tone: (id) => (id in STAR_KEYS ? 'dark' : undefined), latches: /^Shift(Left|Right)$/,
  blocks: [
    { at: [4.38, 0], rows: [wide(1.5, 'F9', 'F10', 'F11', 'F12', 'PrintScreen', 'ScrollLock', 'Pause', 'NumLock')] }, { at: [0, 2], rows: STAR_LEFT },
    { at: [3, 2], rows: [
      ['ArrowRight', ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.5]], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight'], [['CapsLock', 1.75], ...A, 'Semicolon', 'Quote', 'Backquote'],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.25]], [2.68, ['Space', 9]],
    ] },
    { at: [19.1, 2], rows: wide(1.5, 'ArrowUp', 'ArrowLeft', 'Backslash', 'ArrowDown').map((key) => [key]) },
  ],
  loose: [
    { id: 'Enter', x: 16.5, y: 3, w: 1, h: 2, notch: { w: 0.25, h: 1 } }, { id: 'Home', x: 18.1, y: 2, w: 1, h: 2 }, { id: 'End', x: 18.1, y: 4, w: 1, h: 2 }, { id: 'PageUp', x: 20.6, y: 2, w: 1, h: 2 },
    { id: 'PageDown', x: 20.6, y: 4, w: 1, h: 2 },
  ],
  main: typing('ShiftLeft', 'Backspace', [['F2', 1.5], ['PageDown', 1.25], ['Space', 3.5], 'Comma', 'Period', ['Enter', 2.25]]),
  more: [
    ['F1', 'F3', 'F5', 'F7', 'Home', 'PageUp'], ['F2', 'F4', 'F6', 'F8', 'End', 'PageDown'], ['ArrowUp', 'ArrowLeft', 'Backslash', 'ArrowDown', 'CapsLock', 'ShiftLeft'], ['F9', 'F10', 'F11', 'F12', 'PrintScreen', 'ScrollLock', 'Pause', 'NumLock'],
    ['ArrowRight', 'Tab', 'Minus', 'Equal', 'BracketLeft', 'BracketRight', 'Semicolon', 'Quote', 'Backquote', 'Slash'],
  ],
  middle: [3, 17.5, 2],
});

/** The 6085 of 1985, here with two emulators that have a different key for almost everything beside the letters. */
const LEFT = ['stop', 'del', 'undo', 'again', 'find', 'copy', 'same', 'move', 'help', 'edit'];
const STRIP = ['center', 'bold', 'italic', 'case', 'strikeout', 'underline', 'super', 'larger', 'margins', 'looks'];
const XDR: Record<string, KeyPrint> = {
  ...US, Minus: '—|-', Escape: 'ESC', Backspace: 'BKSP', Tab: 'TAB', Enter: 'RETURN', CapsLock: 'LOCK', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', AltLeft: 'META\n(ALT)', AltRight: 'EXPAND', Space: '',
  ...Object.fromEntries(LEFT.map((id) => [id, id.toUpperCase()])), next: 'NEXT', print: 'PrtSc',
  center: 'CENTER', bold: 'BOLD', italic: 'ITALIC', case: 'CASE', strikeout: 'STRIKE\nOUT', underline: 'UNDER\nLINE', super: 'SUPER\nSUB', larger: 'LARGER\nSMALLER', margins: 'MARGINS', looks: 'LOOKS',
  NumpadAdd: '+', NumpadSubtract: '-', NumpadMultiply: '×', NumpadDivide: '/', NumpadDecimal: '.', 'pad.comma': ',',
};
const xdr = (keys: Record<string, KeyPrint>, codes: Record<string, string[]>, dead: string[], pad: boolean): Board => {
  const lives = (row: Row) => row.filter((one) => typeof one === 'number' || !dead.includes(typeof one === 'string' ? one : one[0]));
  return homeBoard({
    look: {
      shell: '#d3ccb9', well: '#3b3836', tones: { light: '#d8d3c6', dark: '#827977' }, ink: '#18182e', font: HELVETICA, weight: 500, slope: { side: 4, back: 2, front: 7 }, round: 4,
    },
    type: { one: 16, pair: 12.5, word: 9 },
    keys: { ...XDR, ...keys }, codes: { ...codes, ...Object.fromEntries(dead.map((id) => [id, []])) }, latches: /^(Shift|Alt)(Left|Right)$/,
    tone: (id) => (/^(Key|Digit|Escape|Minus|Equal|Bracket|Semi|Quote|Backquote|Comma|Period|Slash|Space|Numpad[\d]|NumpadDecimal|pad)/.test(id) ? undefined : 'dark'),
    blocks: [
      { at: [3.25, 0], rows: [[...wide(1.34, ...STRIP.slice(0, 4)), 0.71, ...wide(1.34, ...STRIP.slice(4, 8)), 0.71, ...wide(1.34, ...STRIP.slice(8))]] },
      { at: [0, 1.6], rows: [0, 2, 4, 6, 8].map((i): Row => [LEFT[i], [LEFT[i + 1], 1.5]]) },
      { at: [3.25, 1.6], rows: [
        ['Escape', ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.75]], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight'], [['CapsLock', 1.75], ...A, 'Semicolon', 'Quote', 'Backquote'],
        [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.5]], [['AltLeft', 1.5], 1.3, ['Space', 9], 1.2, ['AltRight', 1.75]],
      ] },
      { at: [18.8, 1.6], rows: [
        ['NumpadAdd', 'NumpadSubtract', 'NumpadMultiply', 'NumpadDivide'], ['print', 'Numpad7', 'Numpad8', 'Numpad9'], [1, 'Numpad4', 'Numpad5', 'Numpad6'], [1, 'Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'NumpadDecimal', 'pad.comma'],
      ] },
    ],
    loose: [{ id: 'Enter', x: 17, y: 2.6, w: 1, h: 2 }, { id: 'next', x: 18.8, y: 3.6, w: 1, h: 2 }],
    main: typing('ShiftLeft', 'Backspace', [['AltLeft', 1.25], ['del', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
    more: [
      lives(wide(1.5, 'Escape', 'stop', 'undo', 'find', 'same', 'help', 'AltRight')), lives(wide(1.5, 'Tab', 'del', 'again', 'copy', 'move', 'edit', 'next')), lives(wide(1.5, ...STRIP.slice(0, 5), 'CapsLock')), lives(wide(1.5, ...STRIP.slice(5), 'ShiftLeft')),
      SIGN_ROW.filter((id) => id !== 'Backslash'),
    ],
    pad: pad ? [
      ['print', 'Numpad7', 'Numpad8', 'Numpad9', 'NumpadAdd'], ['ShiftLeft', 'Numpad4', 'Numpad5', 'Numpad6', 'NumpadSubtract'], ['next', 'Numpad1', 'Numpad2', 'Numpad3', 'NumpadMultiply'], [1, ['Numpad0', 3], 'NumpadDivide'],
    ] : undefined,
    middle: [3.25, 18, 1.6],
  });
};
const PAD_KEYS = ['NumpadAdd', 'NumpadSubtract', 'NumpadMultiply', 'NumpadDivide', 'print', ...[...'7894561230'].map((n) => `Numpad${n}`), 'NumpadDecimal', 'pad.comma'];
const withControl = (letters: Record<string, string>) => Object.fromEntries(Object.entries(letters).map(([id, letter]) => [id, ['ControlLeft', `Key${letter}`]]));

/** With ViewPoint: Dwarf takes the keys at the side as Ctrl and a letter. */
export const XEROX_6085 = xdr(
  { Escape: { print: '•|ESC', name: 'Bullet' }, edit: { print: "OPEN", name: 'Open' }, Backquote: '“|„' },
  {
    stop: ['Escape'], del: ['Delete'], ...withControl({ undo: 'U', again: 'A', find: 'F', copy: 'C', same: 'S', move: 'M', help: 'H', next: 'N', edit: 'O' }), ...Object.fromEntries(STRIP.map((id, i) => [id, [`F${i + 2}`]])),
    Escape: ['Backquote'], Backquote: ['Backslash'],
  },
  PAD_KEYS, false,
);
/** With Medley, the Lisp of the same machine. */
export const XEROX_1186 = xdr(
  { edit: { print: 'EDIT', name: 'Edit' } },
  {
    del: ['Delete'], again: ['PageDown'], undo: ['PageUp'], find: ['End'], move: ['Home'], copy: ['Insert'], same: ['ScrollLock'], help: ['PrintScreen'], next: ['ControlRight'], edit: ['ControlLeft'],
    ...Object.fromEntries(STRIP.map((id, i) => [id, [`F${i + 1}`]])),
  },
  ['stop', 'center', 'print', 'NumpadDecimal', 'pad.comma'], true,
);

const PERQ_LOOK: BoardLook = {
  shell: '#d9d0bd', well: '#24282a', tones: { key: '#4b5252' }, ink: '#e8e9e4', font: HELVETICA, weight: 500, slope: { side: 5, back: 3, front: 8 }, round: 5,
};
/** The PERQ of 1980, with OOPS for a line that went wrong. */
export const PERQ = homeBoard({
  look: PERQ_LOOK, type: { one: 16, pair: 12.5, word: 9.5 },
  keys: {
    ...US, ...ARROWS, Insert: 'INS', Delete: 'DEL', F1: 'HELP', F2: 'OOPS', F3: { print: 'LF', name: 'Line feed' }, Backspace: 'BACK\nSPACE', Tab: 'TAB', Enter: 'RETURN', CapsLock: 'SHIFT\nLOCK', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT',
    ControlLeft: 'CTRL', Space: '',
  },
  blocks: [
    { at: [0, 0], rows: [
      ['Insert', 1, ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.5], 'F2'], ['Delete', 1.5, ...Q, 'BracketLeft', 'BracketRight', 1, 'Backslash'], ['F1', ['CapsLock', 1.75], ...A, 'Semicolon', 'Quote', 1.75, 'Backquote'],
      ['ControlLeft', ['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.25], 'F3'], [3.75, ['Space', 9.25]],
    ] },
  ],
  loose: [{ id: 'Tab', x: 1, y: 1, w: 1.5, h: 1 }, { id: 'Enter', x: 13.75, y: 1, w: 1.75, h: 2, notch: { w: 0.75, h: 1 } }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['F2', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [['Insert', 'Delete', 'F1', 'F2', 'F3', ['Backspace', 1.5]], SIGN_ROW, [half('ShiftLeft'), half('ControlLeft'), half('CapsLock'), half('Tab'), half('Enter')]],
});
