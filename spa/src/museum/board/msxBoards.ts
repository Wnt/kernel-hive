// The keyboards of the MSX machines, and of the Spectravideo before them (blender/hq/machines:
// nms8250_keys.py, svi728_art.py, svi738_art.py, sv328_art.py, fsa1gt_art.py).
import type { Codes } from './boardSender';
import { homeBoard, typing } from './homeBoard';
import { figures, US, type KeyPrint } from './homeKeys';
import { DIGITS, LETTER_ROWS } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
const F = ['F1', 'F2', 'F3', 'F4', 'F5'];
const ARROWS: Record<string, KeyPrint> = { ArrowUp: '^up', ArrowDown: '^down', ArrowLeft: '^left', ArrowRight: '^right' };
const NIMBUS = 'Helvetica, "Nimbus Sans", Arial, "Liberation Sans", sans-serif';
const DEAD: KeyPrint = { name: 'Accents', print: [{ text: '´', x: 0.3, y: 0.42, size: 14, anchor: 'middle' }, { text: '¨', x: 0.7, y: 0.42, size: 14, anchor: 'middle' }, { text: '`', x: 0.3, y: 0.86, size: 14, anchor: 'middle' }, { text: '^', x: 0.7, y: 0.86, size: 13, anchor: 'middle' }] };
/** Two functions on an F key, and what the others are called on all of these. */
const TWICE = Object.fromEntries(F.map((id, i) => [id, `F${i + 6}|${id}`]));
const PAD: Record<string, KeyPrint> = {
  NumpadDivide: '/', NumpadMultiply: '*', NumpadSubtract: '-', NumpadAdd: '+', NumpadDecimal: '.', 'pad.comma': ',', NumpadEnter: 'ENTER',
};
const MSX: Record<string, KeyPrint> = {
  ...US, ...ARROWS, ...TWICE, ...PAD, Bar: '¦|\\', Grave: '~|`', Dead: DEAD, Escape: 'ESC', Tab: 'TAB', Enter: 'ENTER', ControlLeft: 'CTRL', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', CapsLock: 'CAPS\nLOCK', PageUp: 'GRAPH', PageDown: 'CODE',
  End: 'SELECT', ControlRight: 'STOP', Home: { print: 'CLS/HM\nCOPY', name: 'Home' }, Insert: { print: 'INS\nPASTE', name: 'Insert' }, Delete: { print: 'DEL\nCUT', name: 'Delete' }, Backspace: { print: '^left', name: 'Backspace' }, Space: '',
};
const LATCHES = /^Shift|^ControlLeft$|^Page/;
const BOTTOM = typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['Escape', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]);
const MORE = [
  [...F.map((id): [string, number] => [id, 1.6]), ['ControlRight', 1.25], ['End', 1.25]] as (string | [string, number])[],
  ['Minus', 'Equal', 'Bar', 'BracketLeft', 'BracketRight', 'Grave', 'Dead', 'Semicolon', 'Quote', 'Slash'],
  ['Escape', 'Tab', 'CapsLock', 'Insert', 'ArrowUp', 'Home'], ['ShiftLeft', 'PageUp', 'PageDown', 'ArrowLeft', 'ArrowDown', 'ArrowRight', 'Delete'],
];
const FOUR = [['Numpad7', 'Numpad8', 'Numpad9'], ['Numpad4', 'Numpad5', 'Numpad6'], ['Numpad1', 'Numpad2', 'Numpad3'], ['Numpad0', 'pad.comma', 'NumpadDecimal']];
const pad = (last: string[]) => FOUR.map((row, i) => [...row, last[i]]);

/** The Philips NMS 8250. What its emulator hears under the two keys of accents is not the same on both machines. */
const nms = (codes: Codes) => homeBoard({
  look: {
    shell: '#8b8d87', well: '#3a3b3e', tones: { light: '#9e9b8f', dark: '#3f4046' }, ink: '#f4f4f0', font: '"Helvetica Neue", Helvetica, "Nimbus Sans", Arial, sans-serif', weight: 500,
    slope: { side: 3, back: 2, front: 7 }, round: 3,
  },
  type: { one: 15, pair: 12, word: 9 },
  keys: {
    ...MSX, ...Object.fromEntries(F.map((id, i) => [id, `${id}-${i + 6}`])), Home: 'CLR\nHOME', Insert: 'INS', Delete: 'DEL', Backspace: { print: 'BS\n^left', name: 'Backspace' }, Enter: 'RETURN', ShiftLeft: { print: '^up', name: 'Shift' }, ShiftRight: { print: '^up', name: 'Shift' },
    CapsLock: { print: '⊕', name: 'Caps Lock' }, ArrowUp: { print: '△', name: 'Up' }, ArrowDown: { print: '▽', name: 'Down' }, ArrowLeft: { print: '◁', name: 'Left' }, ArrowRight: { print: '▷', name: 'Right' },
  },
  tone: (id) => (/^(F\d|End|Control|Home|Insert|Delete|Escape|Backspace|Tab|Enter|Shift|Caps|Page|Arrow)/.test(id) ? 'dark' : undefined),
  latches: LATCHES, codes: { 'pad.comma': ['Comma'], ...codes },
  blocks: [
    { at: [0, 0], rows: [[...F.map((id): [string, number] => [id, 1.5]), 2.5, 'End', 'ControlRight', 'Home', 'Insert', 'Delete']] },
    { at: [0, 1.15], rows: [
      ['Escape', ...DIGITS, 'Minus', 'Equal', 'Bar', 'Backspace'], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight'], [['ControlLeft', 1.75], ...A, 'Semicolon', 'Quote', 'Grave'],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', 'Dead', ['ShiftRight', 1.75]], [2.25, 'CapsLock', 'PageUp', ['Space', 8], 'PageDown'],
    ] },
    { at: [15.6, 0], rows: pad(['NumpadSubtract', 'NumpadDivide', 'NumpadMultiply', 'NumpadAdd']), h: 1.03 },
    { at: [17.1, 4.15], rows: [['ArrowUp'], ['ArrowDown']] },
  ],
  loose: [{ id: 'Enter', x: 13.75, y: 2.15, w: 1.25, h: 2, notch: { w: 0.05, h: 1 } }, { id: 'ArrowLeft', x: 16.1, y: 4.15, w: 1, h: 2 }, { id: 'ArrowRight', x: 18.1, y: 4.15, w: 1, h: 2 }],
  main: BOTTOM, more: MORE, pad: pad(['NumpadSubtract', 'NumpadDivide', 'NumpadMultiply', 'NumpadAdd']),
  middle: [0, 15, 1.15],
});
export const NMS8250 = nms({ Grave: ['Backslash'], Dead: ['Backquote'], Bar: [] });
export const NMS8250_SYMBOS = nms({ Grave: ['Backquote'], Dead: [], Bar: ['Backslash'] });

const PRESSED = /^(F\d|End|Control|Home|Insert|Delete|Escape|Backspace|Tab|Enter|Shift|Caps|Page|Arrow|Numpad[DMSAE])/;
/** The Spectravideo 728: its pad types what the figures above the letters do. */
export const SVI728 = homeBoard({
  look: {
    shell: '#c9c5b6', well: '#77766e', tones: { cream: '#d2cebf', grey: '#aeaca0' }, ink: '#1a1a1c', font: NIMBUS, weight: 500,
    slope: { side: 4, back: 2, front: 9 }, round: 3,
  },
  type: { one: 17, pair: 12.5, word: 8.5 },
  keys: MSX,
  tone: (id) => (PRESSED.test(id) && id !== 'NumpadDecimal' ? 'grey' : undefined),
  latches: LATCHES,
  codes: {
    Grave: ['Backslash'], Dead: ['Backquote'], Bar: [], 'pad.comma': ['Comma'], NumpadDecimal: ['Period'], NumpadEnter: ['Enter'],
    ...Object.fromEntries(DIGITS.map((id) => [id.replace('Digit', 'Numpad'), [id]])),
  },
  blocks: [
    { at: [0.05, 0], rows: [
      [['F1', 1.7], ...F.slice(1).map((id): [string, number] => [id, 1.75]), 0.8, 'ControlRight', 0.75, 'Bar', 'Dead', 'Delete'], [0.2, 'Escape', ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.5]],
      [['Tab', 1.7], ...Q, 'BracketLeft', 'BracketRight', 'Grave'], [0.95, 'ControlLeft', ...A, 'Semicolon', 'Quote', ['Enter', 1.75]], [0.95, ['ShiftLeft', 1.5], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5]],
      [2.45, 'PageUp', 'PageDown', ['Space', 8]],
    ] },
    { at: [15.1, 0], rows: [['Home', 'ArrowUp', 'Insert', 'End'], ['ArrowLeft', 'ArrowDown', 'ArrowRight', 'NumpadDivide'], ...pad(['NumpadMultiply', 'NumpadAdd', 'NumpadSubtract', 'NumpadEnter'])] },
  ],
  loose: [{ id: 'CapsLock', x: 0, y: 3.5, w: 0.98, h: 1 }],
  main: BOTTOM, more: MORE, pad: [['NumpadDivide', 'End', 'Home', 'NumpadMultiply'], ...pad(['NumpadSubtract', 'NumpadAdd', 'NumpadEnter', 'Insert'])],
  middle: [0, 14.8],
});

/** The Spectravideo 738. This one types Finnish and Swedish, and the keys say so. */
export const SVI738 = homeBoard({
  look: {
    shell: '#b9bbb7', well: '#5c5e5b', tones: { light: '#b8bab6', dark: '#8f938f' }, ink: '#17242a', font: NIMBUS, weight: 600,
    slope: { side: 4, back: 2, front: 9 }, round: 3,
  },
  type: { one: 17, pair: 12.5, word: 8.5 },
  keys: {
    ...MSX, ...figures(['!', '"', '#', '$', '%', '&', '/', '(', ')', '=']), Minus: '?|+', Equal: '´|É', BracketLeft: 'Å', BracketRight: 'Ü', Grave: "*|'", Semicolon: 'Ö', Quote: 'Ä', Comma: ';|,', Period: ':|.', Slash: '_|-',
  },
  tone: (id) => (PRESSED.test(id) ? 'dark' : undefined),
  latches: LATCHES, codes: { Grave: ['Backslash'], Dead: ['Backquote'], Bar: [] },
  blocks: [
    { at: [0, 0], rows: [
      [...F.map((id): [string, number] => [id, 1.75]), 'Bar', 'Dead', 'ControlRight', 'Home', 'Insert', 'Delete'], [0.25, 'Escape', ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.5]],
      [['Tab', 1.75], ...Q, 'BracketLeft', 'BracketRight', 'Grave'], [1, 'ControlLeft', ...A, 'Semicolon', 'Quote', ['Enter', 1.75]], [1, ['ShiftLeft', 1.5], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5]],
      [2.5, 'PageUp', 'PageDown', ['Space', 8], 'End'],
    ] },
    { at: [15.1, 3], rows: [[1, 'ArrowUp'], ['ArrowLeft', 1, 'ArrowRight'], [1, 'ArrowDown']] },
  ],
  loose: [{ id: 'CapsLock', x: 0, y: 3.5, w: 0.98, h: 1 }],
  main: BOTTOM, more: MORE,
  middle: [0, 14.8],
});

/** The Spectravideo 328, before MSX: its colon needs no Shift. */
export const SV328 = homeBoard({
  look: {
    shell: '#d6d1c4', well: '#262626', tones: { light: '#96968f', dark: '#4e4d4d' }, ink: '#f0eee6', font: NIMBUS, weight: 600,
    slope: { side: 4, back: 2, front: 9 }, round: 3,
  },
  type: { one: 17, pair: 12, word: 8.5 },
  keys: {
    ...MSX, Backslash: '~|\\', Semicolon: ';|:', AltLeft: 'LEFT\nGRPH', AltRight: 'RIGHT\nGRPH', End: 'STOP', Select: 'SELECT', Print: 'PRINT',
  },
  tone: (id) => (/^(F\d|End|Select|Print|Control|Home|Insert|Delete|Escape|Backspace|Tab|Enter|Shift|Caps|Alt|Arrow|Numpad[MSAE]|NumpadDivide)/.test(id) ? 'dark' : undefined),
  codes: { Select: [], Print: [], 'pad.comma': ['Comma'], NumpadEnter: ['Enter'] },
  blocks: [
    { at: [0, 0], rows: [
      [...F.map((id): [string, number] => [id, 1.75]), 0.75, 'End', 0.75, 'Home', 'Insert', 'Delete'], [0.23, 'Escape', ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.5]],
      [['Tab', 1.73], ...Q, 'BracketLeft', 'BracketRight', 'Backslash'], [0.96, 'ControlLeft', ...A, 'Semicolon', 'Quote', ['Enter', 1.77]], [0.98, ['ShiftLeft', 1.48], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5]],
      [2.46, 'AltLeft', 'AltRight', ['Space', 8]],
    ] },
    { at: [15.17, 0], rows: [['Select', 'ArrowUp', 'Print', 'NumpadDivide'], ['ArrowLeft', 'ArrowDown', 'ArrowRight', 'NumpadMultiply'], [...FOUR[0], 'NumpadAdd'], [...FOUR[1], 'NumpadSubtract'], FOUR[2], FOUR[3]] },
  ],
  loose: [{ id: 'CapsLock', x: 0, y: 3.5, w: 0.94, h: 1 }, { id: 'NumpadEnter', x: 18.17, y: 4, w: 1, h: 2 }],
  main: BOTTOM,
  more: [
    [...F.map((id): [string, number] => [id, 1.6]), ['End', 1.25], ['Select', 1.25]], ['Minus', 'Equal', 'Backslash', 'BracketLeft', 'BracketRight', 'Semicolon', 'Quote', 'Slash'],
    ['Escape', 'Tab', 'CapsLock', 'Insert', 'ArrowUp', 'Home'], ['ShiftLeft', 'AltLeft', 'AltRight', 'ArrowLeft', 'ArrowDown', 'ArrowRight', 'Delete'],
  ],
  pad: [['Print', 'NumpadDivide', 'NumpadMultiply', 'NumpadSubtract'], [...FOUR[0], 'NumpadAdd'], [...FOUR[1], 'NumpadEnter'], [...FOUR[2], 1], [...FOUR[3], 1]],
  middle: [0, 14.8],
});

/** Kana in the corner of a key, beside what it types otherwise. */
const KANA: [string[], string][] = [
  [[...DIGITS, 'Minus', 'Equal', 'Backquote'], 'ぬふあうえおやゆよわほへー'], [[...Q, 'BracketLeft', 'BracketRight'], 'たていすかんなにらせ゛゜'],
  [[...A, 'Semicolon', 'Quote', 'Backslash'], 'ちとしはきくまのりれけむ'], [[...Z, 'Comma', 'Period', 'Slash', 'Under'], 'つさそひこみもねるめろ'],
];
const JIS: Record<string, string> = {
  Digit1: '!1', Digit2: '"2', Digit3: '#3', Digit4: '$4', Digit5: '%5', Digit6: '&6', Digit7: "'7", Digit8: '(8', Digit9: ')9', Digit0: '0', Minus: '=-', Equal: '~^', Backquote: '|¥', BracketLeft: '`@', BracketRight: '{[',
  Semicolon: '+;', Quote: '*:', Backslash: '}]', Comma: '<,', Period: '>.', Slash: '?/', Under: '_',
};
const kana = (id: string, sign: string): KeyPrint => {
  const own = JIS[id] ?? id.slice(-1);
  const [upper, lower] = own.length > 1 ? [own[0], own.slice(1)] : ['', own];
  return {
    name: lower,
    print: [
      ...(upper ? [{ text: upper, x: 0.14, y: 0.26, size: 12 }] : []), { text: lower, x: 0.14, y: upper ? 0.72 : 0.34, size: upper ? 13 : 15 }, { text: sign, x: 0.9, y: 0.74, size: 10, anchor: 'end' as const },
    ],
  };
};
/** The Panasonic FS-A1GT, the last MSX: the only one here with kana. */
export const TURBO_R = homeBoard({
  look: {
    shell: '#81878c', well: '#4a4e52', tones: { white: '#dfdacb', grey: '#a5a8a9', dark: '#6f7478' }, ink: '#424962', font: '"Helvetica Neue", Helvetica, Arial, "Hiragino Sans", "Yu Gothic", "Noto Sans CJK JP", "Noto Sans JP", sans-serif', weight: 600,
    slope: { side: 3, back: 2, front: 7 }, round: 4,
  },
  type: { one: 15, pair: 12, word: 9 },
  keys: {
    ...ARROWS, ...TWICE, ...PAD, ...Object.fromEntries(KANA.flatMap(([ids, signs]) => ids.map((id, i) => [id, kana(id, signs[i])]))),
    Escape: { print: 'ESC\n中断', name: 'Esc' }, Backspace: { print: 'BS\n後退', name: 'Backspace' }, Tab: 'TAB', Enter: { print: '^enter', name: 'Return' }, ControlLeft: 'CTRL', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', CapsLock: { print: 'CAPS\n英数', name: 'Caps' },
    AltLeft: 'GRAPH', Cancel: { print: '取消', name: 'Cancel' }, Space: '', Do: { print: '実 行', name: 'Execute' }, AltRight: { print: 'かな', name: 'Kana' }, Pause: 'PAUSE', F10: 'STOP', Home: 'CLS\nHOME', Select: 'SELECT', Insert: 'INS', Delete: 'DEL',
  },
  tone: (id) => (id === 'Pause' ? 'dark' : /^(Key|Digit|Minus|Equal|Back(quote|slash)|Bracket|Semi|Quote|Comma|Period|Slash|Under|Space)/.test(id) ? undefined : 'grey'),
  latches: /^Shift|^Control|^AltLeft$/,
  codes: {
    Under: [], Cancel: [], Do: [], Pause: [], Select: [], 'pad.comma': ['Comma'], NumpadDecimal: ['Period'], NumpadDivide: ['Slash'], NumpadSubtract: ['Minus'], NumpadMultiply: [], NumpadAdd: [],
    ...Object.fromEntries(DIGITS.map((id) => [id.replace('Digit', 'Numpad'), [id]])),
  },
  blocks: [
    { at: [0, 0], rows: [[...F.map((id): [string, number] => [id, 1.3]), 0.35, ['F10', 1.3], ['Home', 1.3], 0.3, ['Select', 1.3], ['Insert', 1.3], ['Delete', 1.3]]], h: 0.8 },
    { at: [0, 1], rows: [
      ['Escape', ...DIGITS, 'Minus', 'Equal', 'Backquote', 'Backspace'], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight'], [['ControlLeft', 1.75], ...A, 'Semicolon', 'Quote', 'Backslash'],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', 'Under', ['ShiftRight', 1.75]], [2.25, 'CapsLock', 'AltLeft', 'Cancel', ['Space', 5], ['Do', 2], 'AltRight', ['Pause', 1.75]],
    ] },
    { at: [15.38, 0], rows: [['Numpad7', 'Numpad8', 'Numpad9', 'NumpadDivide'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadMultiply'], ['Numpad1', 'Numpad2', 'Numpad3', 'NumpadSubtract'], ['Numpad0', 'NumpadDecimal', 'pad.comma', 'NumpadAdd']] },
    { at: [15.88, 4], rows: [[1, 'ArrowUp'], ['ArrowLeft', 'ArrowDown', 'ArrowRight']] },
  ],
  loose: [{ id: 'Enter', x: 13.75, y: 2, w: 1.25, h: 2, notch: { w: 0.05, h: 1 } }],
  main: BOTTOM,
  more: [
    [...F, 'F10', 'Select', 'Pause'], ['Minus', 'Equal', 'Backquote', 'BracketLeft', 'BracketRight', 'Semicolon', 'Quote', 'Backslash', 'Slash', 'Under'],
    ['Escape', 'Tab', 'Cancel', 'Do', 'Insert', 'ArrowUp', 'Home'], ['CapsLock', 'AltLeft', 'AltRight', 'ArrowLeft', 'ArrowDown', 'ArrowRight', 'Delete'],
  ],
  pad: [['Numpad7', 'Numpad8', 'Numpad9', 'NumpadDivide'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadMultiply'], ['Numpad1', 'Numpad2', 'Numpad3', 'NumpadSubtract'], ['Numpad0', 'NumpadDecimal', 'pad.comma', 'NumpadAdd']],
  middle: [0, 15, 1],
});
