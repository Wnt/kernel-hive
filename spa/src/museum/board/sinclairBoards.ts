// The keyboards of the Sinclairs (blender/hq/machines/spectrum_art.py, zx81_art.py, ql_art.py). On the
// ZX81 and the Spectrum a key types whole words of BASIC: they stand on the keys and above them.
import type { Mark } from './boardTypes';
import { homeBoard } from './homeBoard';
import { US, type HomeKey, type KeyPrint } from './homeKeys';
import { DIGITS, LETTER_ROWS } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
/** What each key of the four rows has, from its first to its last: one word for a key. */
const each = (words: string) => words.split(' ');
const LETTERS = [...Q, ...A, ...Z];
const STICK: Record<string, KeyPrint> = {
  ArrowUp: { print: '^up', name: 'Joystick up' }, ArrowDown: { print: '^down', name: 'Joystick down' }, ArrowLeft: { print: '^left', name: 'Joystick left' }, ArrowRight: { print: '^right', name: 'Joystick right' },
};

const [RED, GREEN, WHITE] = ['#f0563f', '#54cc3e', '#f2f2ee'];
const spectrum = (letter: string, sign: string, word: string, plate: HomeKey['plate']): HomeKey => ({
  name: letter, plate,
  print: [
    { text: letter, x: 0.07, y: 0.36, size: 13 }, { text: sign, x: 0.98, y: sign.length > 2 ? 0.16 : 0.26, size: [11, 7, 5.6, 5][sign.length - 1], anchor: 'end', ink: RED },
    ...(word ? [{ text: word, x: 0.5, y: 0.76, size: 8.5, anchor: 'middle' } satisfies Mark] : []),
  ],
});
const SPECTRUM_SIGNS = each('<= <> >= < > AND OR AT ; " STOP NOT STEP TO THEN ↑ - + = : £ ? / * , .');
const SPECTRUM_WORDS = each('PLOT DRAW REM RUN RAND RETURN IF INPUT POKE PRINT NEW SAVE DIM FOR GOTO GOSUB LOAD LIST LET COPY CLEAR CONT CLS BORDER NEXT PAUSE');
const SPECTRUM_PLATE = each('SIN COS TAN INT RND STR$ CHR$ CODE PEEK TAB READ RESTORE DATA SGN ABS SQR VAL LEN USR LN EXP LPRINT LLIST BIN INKEY$ PI');
const SPECTRUM_FIGURES = ['EDIT', 'CAPS LOCK', 'TRUE VID', 'INV. VID', '←', '↓', '↑', '→', 'GRAPHICS', 'DELETE'];

/** The first Spectrum with its rubber keys, and beside them the Kempston joystick its games ask for. */
export const SPECTRUM = homeBoard({
  look: {
    shell: '#1a1a1d', well: '#111113', tones: { rubber: '#4a5f6b', stick: '#2c2c30' }, ink: WHITE, font: '"Helvetica Neue", Helvetica, Arial, "Liberation Sans", sans-serif', weight: 700,
    slope: { side: 2, back: 1.5, front: 3 }, round: 3, gap: 5, plate: 8,
  },
  type: { one: 15, pair: 11, word: 8 },
  keys: {
    ...Object.fromEntries(DIGITS.map((id, i) => [id, spectrum(id.slice(-1), "!@#$%&'()_"[i], '', { text: SPECTRUM_FIGURES[i] })])),
    ...Object.fromEntries(LETTERS.map((id, i) => [id, spectrum(id.slice(-1), SPECTRUM_SIGNS[i], SPECTRUM_WORDS[i], { text: SPECTRUM_PLATE[i], ink: GREEN })])),
    Enter: 'ENTER', ShiftLeft: { print: 'CAPS\nSHIFT', name: 'Caps Shift' }, ShiftRight: { print: 'SYMBOL\nSHIFT', name: 'Symbol Shift', ink: RED }, Space: { print: 'BREAK\nSPACE', name: 'Space' },
    ...STICK, ControlLeft: { print: 'FIRE', name: 'Joystick button' },
  },
  tone: (id) => (/^(Arrow|Control)/.test(id) ? 'stick' : undefined),
  latches: /^Shift/,
  blocks: [
    { at: [0, 0], rows: [DIGITS, [0.5, ...Q], [0.75, ...A, 'Enter'], ['ShiftLeft', 0.25, ...Z, 'ShiftRight', ['Space', 1.5]]] },
    { at: [11.25, 1], rows: [[1, 'ArrowUp'], ['ArrowLeft', 'ControlLeft', 'ArrowRight'], [1, 'ArrowDown']] },
  ],
  main: [[0.1, ...DIGITS], [0.5, ...Q], [0.35, ...A, ['Enter', 1.15]], [['ShiftLeft', 1.1], ...Z, ['ShiftRight', 1.1], ['Space', 1.3]]],
  more: [[1.5, 'ArrowUp', 1.5], ['ArrowLeft', ['ControlLeft', 2], 'ArrowRight'], [1.5, 'ArrowDown', 1.5]],
  middle: [0, 10.75],
});

const ZX81_WORDS = each('PLOT UNPLOT REM RUN RAND RETURN IF INPUT POKE PRINT NEW SAVE DIM FOR GOTO GOSUB LOAD LIST LET COPY CLEAR CONT CLS SCROLL NEXT PAUSE');
const ZX81_SIGNS = each('"" OR STEP <= <> >= $ ( ) " STOP LPRINT SLOW FAST LLIST ** - + = : ; ? / * < >');
const ZX81_FIGURES = ['EDIT', 'AND', 'THEN', 'TO', '←', '↓', '↑', '→', 'GRAPHICS', 'RUBOUT'];
const zx81 = (letter: string, sign: string, plate?: string): HomeKey => ({
  name: letter, plate: plate ? { text: plate, ink: WHITE } : undefined,
  print: [{ text: sign, x: 0.5, y: 0.24, size: sign.length > 1 ? 7.5 : 11, anchor: 'middle', ink: '#c42c2e' }, { text: letter, x: 0.5, y: 0.68, size: 15, anchor: 'middle' }],
});
/** The ZX81: forty fields on a film that hardly moves. */
export const ZX81 = homeBoard({
  look: {
    shell: '#1b1b1d', well: '#131315', tones: { film: '#cdd0cd' }, ink: '#161618', font: '"Helvetica Neue", Helvetica, Arial, "Liberation Sans", sans-serif', weight: 500,
    slope: { side: 0, back: 0, front: 0 }, foot: 1, round: 1, gap: 4, plate: 8,
  },
  type: { one: 15, pair: 11, word: 8 },
  keys: {
    ...Object.fromEntries(DIGITS.map((id, i) => [id, zx81(id.slice(-1), ZX81_FIGURES[i])])),
    ...Object.fromEntries(LETTERS.map((id, i) => [id, zx81(id.slice(-1), ZX81_SIGNS[i], ZX81_WORDS[i])])),
    Enter: { print: [{ text: 'FUNCTION', x: 0.5, y: 0.24, size: 7.5, anchor: 'middle', ink: '#c42c2e' }, { text: 'NEW', x: 0.5, y: 0.55, size: 8, anchor: 'middle' }, { text: 'LINE', x: 0.5, y: 0.8, size: 8, anchor: 'middle' }], name: 'New Line' },
    ShiftLeft: { print: 'SHIFT', ink: '#c42c2e' }, Period: zx81('.', ','), Space: { ...zx81('SPACE', '£', 'BREAK'), print: 'SPACE' },
  },
  latches: /^Shift/,
  blocks: [{ at: [0, 0], rows: [DIGITS, [0.5, ...Q], [0.75, ...A, 'Enter'], [['ShiftLeft', 1.25], ...Z, 'Period', ['Space', 1.5]]] }],
  main: [[0.1, ...DIGITS], [0.5, ...Q], [0.35, ...A, ['Enter', 1.15]], [['ShiftLeft', 1.1], ...Z, 'Period', ['Space', 1.4]]],
});

/** The QL. It has no key that deletes: Control and the arrow to the left do it. */
export const QL = homeBoard({
  look: {
    shell: '#1d1e20', well: '#0c0c0d', tones: { black: '#26282b' }, ink: '#e8e7e0', font: '"Helvetica Neue", Helvetica, Arial, "Liberation Sans", sans-serif', weight: 500,
    slope: { side: 3, back: 3, front: 6 }, round: 3, gap: 2,
  },
  type: { one: 17, pair: 11.5, word: 8.5 },
  keys: {
    ...US, Backquote: '~|£', Escape: '©|ESC', Tab: 'TABULATE', CapsLock: 'CAPS\nLOCK', Enter: 'ENTER', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', ControlLeft: 'CTRL', AltLeft: 'ALT', Space: '',
    ArrowUp: '^up', ArrowDown: '^down', ArrowLeft: '^left', ArrowRight: '^right',
  },
  blocks: [
    { at: [0, 0], rows: ['F1', 'F2', 'F3', 'F4', 'F5'].map((id) => [[id, 1.1]]) },
    { at: [1.36, 0], rows: [
      ['Escape', ...DIGITS, 'Minus', 'Equal', 'Backquote', 'Backslash'], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight'], [['CapsLock', 1.75], ...A, 'Semicolon', 'Quote'],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.75]], [['ControlLeft', 1.75], 'ArrowLeft', 'ArrowRight', ['Space', 7.5], 'ArrowUp', 'ArrowDown', ['AltLeft', 1.75]],
    ] },
  ],
  loose: [{ id: 'Enter', x: 14.11, y: 1, w: 2.25, h: 2, notch: { w: 0.75, h: 1 } }],
  main: [
    DIGITS, [0.5, ...Q], [0.25, ...A, ['Semicolon', 1.25]], [['ShiftLeft', 1.25], ...Z, 'Comma', ['Period', 1.25]],
    [['ControlLeft', 1.25], 'ArrowLeft', 'ArrowRight', ['Space', 4], 'Slash', ['Enter', 2.25]],
  ],
  more: [
    ['Escape', 'F1', 'F2', 'F3', 'F4', 'F5'], ['Backquote', 'Minus', 'Equal', 'Backslash', 'BracketLeft', 'BracketRight', 'Quote'],
    [['Tab', 1.5], ['CapsLock', 1.5], 1, 'ArrowUp', 1], ['ShiftLeft', 'ControlLeft', 'AltLeft', 'ArrowLeft', 'ArrowDown', 'ArrowRight'],
  ],
  middle: [1.36, 16.36],
});
