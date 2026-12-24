// The keyboards of the SAM Coupé, the KC 85/4, the Kaypro and the MPF-II (blender/hq/machines:
// sam_art.py, kc85_art.py, kaypro_keys.py, mpf2_art.py).
import { homeBoard, typing } from './homeBoard';
import { figures, type HomeKey, type KeyPrint } from './homeKeys';
import { DIGITS, LETTER_ROWS } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
const ARROWS: Record<string, KeyPrint> = { ArrowUp: '^up', ArrowDown: '^down', ArrowLeft: '^left', ArrowRight: '^right' };
const F = Array.from({ length: 10 }, (_, i) => `F${i + 1}`);

/** The SAM Coupé; its f keys stand like a number pad, and F0 is the tenth. */
export const SAM = homeBoard({
  look: {
    shell: '#d9d6cd', well: '#514d47', tones: { light: '#a59f8e', dark: '#716c63' }, ink: '#0c0c0c', font: '"Helvetica Neue", Helvetica, Arial, "Liberation Sans", sans-serif', weight: 500,
    slope: { side: 3, back: 2, front: 7 }, round: 3,
  },
  type: { one: 14.5, pair: 12.5, word: 8.5, corner: true },
  keys: {
    ...ARROWS, ...figures(['!', '@', '#', '$', '%', '&', "'", '(', ')', '~']), Escape: 'ESC', Minus: '/|-', Equal: '*|+', Backspace: 'DELETE', Tab: 'TAB', KeyQ: '<|Q', KeyW: '>|W', KeyR: '[|R', KeyT: ']|T', BracketLeft: '_|=', BracketRight: '©|"',
    Enter: 'RETURN', CapsLock: 'CAPS', KeyF: '{|F', KeyG: '}|G', KeyH: '↑|H', KeyL: '£|L', Semicolon: ';', Quote: ':', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', KeyX: '?|X', Comma: ',', Period: '.', Slash: { print: '\\|INV', name: 'Inverse' },
    ControlLeft: 'SYMBOL', AltLeft: 'CNTRL', AltRight: 'EDIT', Space: '', F10: 'F0', 'symbol.r': 'SYMBOL', 'pad.dot': '.',
  },
  tone: (id) => (/^(Escape|Backspace|Tab|Enter|Caps|Shift|Control|Alt|symbol)/.test(id) ? 'dark' : undefined),
  latches: /^(Shift|Control|Alt)Left$|^ShiftRight$|^symbol/, codes: { 'symbol.r': ['ControlLeft'], 'pad.dot': [] },
  blocks: [
    { at: [0, 0], rows: [
      ['Escape', ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.5]], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight'], [['CapsLock', 1.75], ...A, 'Semicolon', 'Quote'],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.25]], [['ControlLeft', 1.75], ['AltLeft', 1.5], ['Space', 8], ['AltRight', 1.5], ['symbol.r', 1.75]],
    ] },
    { at: [14.8, 0], rows: [['F7', 'F8', 'F9'], ['F4', 'F5', 'F6'], ['F1', 'F2', 'F3'], ['F10', 'ArrowUp', 'pad.dot'], ['ArrowLeft', 'ArrowDown', 'ArrowRight']] },
  ],
  loose: [{ id: 'Enter', x: 12.75, y: 1, w: 1.75, h: 2, notch: { w: 0.75, h: 1 } }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.4], ['Escape', 1.1], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['Minus', 'Equal', 'BracketLeft', 'BracketRight', 'Semicolon', 'Quote', 'Slash', 'pad.dot'], ['Escape', 'Tab', 'F7', 'F8', 'F9', 'F10'], ['CapsLock', 'AltRight', 'F4', 'F5', 'F6', 'Backspace'],
    ['ShiftLeft', 'F1', 'F2', 'F3', 'ArrowUp', 'Enter'], ['ControlLeft', 'AltLeft', 'Space', 'ArrowLeft', 'ArrowDown', 'ArrowRight'],
  ],
  middle: [0, 14.5],
});

/** The KC writes what a key does first at the lower left, and what it does with Shift at the upper right. */
const kc = (both: string): HomeKey => ({ name: both[0], print: [{ text: both[0], x: 0.34, y: 0.56, size: 14, anchor: 'middle' }, { text: both[1], x: 0.74, y: 0.36, size: 11, anchor: 'middle' }] });
const QWERTZ = Q.map((id) => (id === 'KeyY' ? 'KeyZ' : id));
const YX = Z.map((id) => (id === 'KeyZ' ? 'KeyY' : id));
/** The KC 85/4 of the GDR: capitals without Shift, small letters with it. */
export const KC85 = homeBoard({
  look: {
    shell: '#acb1b2', well: '#7c8182', tones: { key: '#d2cebe' }, ink: '#47443c', font: '"Eurostile", "Microgramma", "Bank Gothic", "Barlow", Helvetica, Arial, sans-serif', weight: 500,
    slope: { side: 5, back: 4, front: 8 }, round: 2, gap: 3,
  },
  type: { one: 17, pair: 13, word: 9 },
  keys: {
    ...ARROWS, ...Object.fromEntries(DIGITS.map((id, i) => [id, kc(['1!', '2"', '3#', '4$', '5%', '6&', "7'", '8(', '9)', '0@'][i])])), Minus: kc(':*'), Equal: kc('-='), BracketLeft: kc('^¬'), Semicolon: kc('+;'), Quote: kc('_|'), Comma: kc(',<'), Period: kc('.>'), Slash: kc('/?'),
    Escape: 'BRK', End: 'STOP', Insert: 'INS', Delete: 'DEL', Backspace: 'CLR', Home: 'HOME', Lock: { name: 'Shift Lock', print: [{ glyph: 'up', x: 0.32, y: 0.5, size: 6 }, { glyph: 'down', x: 0.68, y: 0.5, size: 6 }] },
    ShiftLeft: { print: '↕', name: 'Shift' }, Enter: '^enter', Space: '',
  },
  codes: { Lock: [] },
  blocks: [{ at: [0, 0], rows: [
    [0.25, ...F.slice(0, 6), 'Escape', 'End', 'Insert', 'Delete', 'Backspace', 'Home'], [0.25, ...DIGITS, 'Minus', 'Equal', 0.8, 'ArrowUp'], [0.75, ...QWERTZ, 'BracketLeft', 0.8, 'ArrowLeft', 'ArrowRight'],
    ['Lock', ...A, 'Semicolon', 'Quote', 1.05, 'ArrowDown'], [0.5, 'ShiftLeft', ...YX, 'Comma', 'Period', 'Slash', 1.5, 'Enter'], [2.5, ['Space', 7]],
  ] }],
  main: [DIGITS, [0.5, ...QWERTZ], [0.75, ...A], [['ShiftLeft', 1.25], ...YX, ['Backspace', 2.25]], [['Escape', 1.25], ['Space', 4.5], 'Comma', 'Period', ['Enter', 2.75]]],
  more: [
    F.slice(0, 6), ['Escape', 'End', 'Insert', 'Delete', 'Backspace', 'Home'], ['Minus', 'Equal', 'BracketLeft', 'Semicolon', 'Quote', 'Slash'], ['Lock', 'ShiftLeft', 1, 'ArrowUp', 1, 'Enter'], [2, 'ArrowLeft', 'ArrowDown', 'ArrowRight', 1],
  ],
});

/** The Kaypro II. Its CP/M here is a German one, and the keys say what that types. */
export const KAYPRO = homeBoard({
  look: {
    shell: '#a2a6a6', well: '#111214', tones: { black: '#27282b', blue: '#2f6ea3' }, ink: '#ecebe0', font: '"Gorton", "Nunito Sans", "Varela Round", "Helvetica Neue", Arial, sans-serif', weight: 600,
    slope: { side: 4, back: 2, front: 9 }, round: 4,
  },
  type: { one: 17, pair: 12.5, word: 8.5 },
  keys: {
    ...figures(['!', '"', '§', '$', '%', '&', '/', '(', ')', '=']), ...ARROWS, Escape: 'ESC', Minus: '?|ß', Equal: '`|´', Backslash: "~|'", Backspace: 'BACK\nSPACE', Tab: 'TAB', KeyY: 'Z', KeyZ: 'Y', BracketLeft: 'Ü', BracketRight: '*|+', Enter: 'RETURN', Delete: 'DEL',
    ControlLeft: 'CTRL', CapsLock: 'CAPS\nLOCK', Semicolon: 'Ö', Quote: 'Ä', PageUp: '>|<', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', Comma: ';|,', Period: ':|.', Slash: '_|-', PageDown: 'LINE\nFEED', Space: '',
    KeyG: { print: [{ text: 'BELL', x: 0.5, y: 0.2, size: 7, anchor: 'middle' }, { text: 'G', x: 0.5, y: 0.62, size: 16, anchor: 'middle' }], name: 'G' },
    NumpadSubtract: '-', 'pad.comma': ',', NumpadDecimal: '.', NumpadEnter: 'ENTER',
  },
  tone: (id) => (/^Numpad|^pad/.test(id) ? 'blue' : undefined),
  codes: { 'pad.comma': ['Comma'] },
  blocks: [
    { at: [0.75, 0], rows: [
      [11, 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'], ['Escape', ...DIGITS, 'Minus', 'Equal', 'Backslash', 'Backspace'], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight', 1, 'Delete'],
    ] },
    { at: [0, 3], rows: [
      ['ControlLeft', 'CapsLock', 0.5, ...A, 'Semicolon', 'Quote', 1.75, 'PageUp'], [1.37, ['ShiftLeft', 1.63], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2], 'PageDown'], [3.25, ['Space', 9]],
    ] },
    { at: [17.4, 1], rows: [['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'pad.comma'], ['Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'NumpadDecimal']] },
  ],
  loose: [{ id: 'Enter', x: 13.5, y: 2, w: 1.75, h: 2, notch: { w: 0.75, h: 1 } }, { id: 'NumpadEnter', x: 20.4, y: 3, w: 1, h: 2 }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['Escape', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['Minus', 'Equal', 'Backslash', 'BracketLeft', 'BracketRight', 'Semicolon', 'Quote', 'Slash', 'PageUp'], [['Escape', 1.5], ['Tab', 1.5], ['CapsLock', 1.5], 'ArrowUp', ['PageDown', 1.5], ['Delete', 1.5]],
    ['ShiftLeft', 'ControlLeft', 'ArrowLeft', 'ArrowDown', 'ArrowRight', ['Enter', 1.5]],
  ],
  pad: [['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'pad.comma'], ['Numpad1', 'Numpad2', 'Numpad3', 'NumpadDecimal'], ['Numpad0', 'NumpadEnter']],
  middle: [0, 16.75, 1],
});

/** The words of BASIC stand on a red bar at the front of each key. */
const MPF_WORDS: [string[], string][] = [
  [DIGITS, 'STOP CONT SAVE LOAD RUN LIST PR# HC DEL NEW'], [Q, 'INVERSE RESTORE REM READ TO STEP RETURN INPUT ON PRINT'],
  [[...A, 'Semicolon'], 'AT DIM DATA FOR GOTO HOME HPLOT HCOLOR HGR PEEK'], [[...Z, 'Comma', 'Period', 'Slash'], 'DEF FN IF THEN GOSUB NEXT PLOT COLOR GR POKE'],
];
const MPF_PRINTS: Record<string, string> = {
  ...Object.fromEntries(DIGITS.map((id, i) => [id, `${'!"#$%&\'()*'[i]}|${id.slice(-1)}`])), KeyI: '-|I', KeyO: '=|O', KeyP: '+|P', KeyK: '^|K', KeyL: '@|L', Semicolon: ';|:', Slash: '/|?', Comma: '<|,', Period: '>|.',
};
/** The big keyboard of the MPF-II, an Apple II of sorts with its signs on the letters. */
export const MPF2 = homeBoard({
  look: {
    shell: '#c3bfaa', well: '#3b3c45', tones: { cream: '#ebe6d4' }, ink: '#26262a', font: '"Helvetica Neue", Helvetica, Arial, "Liberation Sans", sans-serif', weight: 500,
    slope: { side: 4, back: 2, front: 11 }, round: 4,
  },
  type: { one: 16, pair: 12, word: 8.5 },
  keys: {
    ...Object.fromEntries(MPF_WORDS.flatMap(([ids, words]) => ids.map((id, i) => [id, { print: MPF_PRINTS[id] ?? id.slice(-1), front: words.split(' ')[i], name: (MPF_PRINTS[id] ?? id).slice(-1) }]))),
    Logo: { print: 'MPF', name: 'Multitech' }, Reset: 'RESET', ArrowUp: '^up', ArrowDown: '^down', ArrowLeft: '^left', ArrowRight: '^right', ControlLeft: 'CTRL', Enter: 'RETURN', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', 'fire.l': 'FIRE', 'fire.r': 'FIRE', Space: '',
    'way.left': '^left', 'way.right': '^right',
  },
  codes: { Logo: [], Reset: [], 'fire.l': [], 'fire.r': [], 'way.left': ['ArrowLeft'], 'way.right': ['ArrowRight'] },
  blocks: [{ at: [0, 0], rows: [
    [0.3, ...DIGITS, 'Logo', 'Reset'], [0.8, ...Q, 'ArrowLeft', 'ArrowRight'], ['ControlLeft', ...A, 'Semicolon', ['Enter', 1.6]], [['ShiftLeft', 1.5], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.6]],
    [['fire.l', 1.5], 'way.left', 'way.right', ['Space', 5.5], 'ArrowDown', 'ArrowUp', ['fire.r', 1.6]],
  ] }],
  main: typing('ShiftLeft', 'ArrowLeft', [['ControlLeft', 1.25], ['Space', 4.5], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [['Semicolon', 'Slash', 'Logo', 'Reset'], ['fire.l', 'ArrowUp', 'fire.r'], ['ArrowLeft', 'ArrowDown', 'ArrowRight']],
});
