// The PC keyboards of the hall. Keys, their widths and their colours are those of the
// models (blender/hq/machines/*_modelm.py, *_kbd.py, *_desk.py), which were measured
// from photos of the real ones; the lengths are key pitches of 19.05 mm.
import type { Board, BoardKey, BoardLook, BoardPage, Mark } from './boardTypes';
import { pcSender } from './boardSender';
import { DIGITS, LETTER_ROWS, narrowPc, pcMarks, pcName, rows, type Print, type Row } from './pcKeys';

interface Made {
  look: BoardLook;
  print: Print;
  /** The tone of a key, if not the first. */
  tone?: (id: string) => string;
  /** Print of its own. */
  marks?: Record<string, Mark[]>;
  /** Blocks of keys and the corner each starts from. */
  blocks: { at: [number, number]; rows: Row[] }[];
  /** Where the row of figures begins, below the function keys. */
  figures: number;
  /** Where the block to type on begins. */
  left?: number;
  /** Two keys high. */
  tall: { id: string; at: [number, number] }[];
  /** An Enter key that is an L. */
  enter?: Pick<BoardKey, 'x' | 'y' | 'w' | 'h' | 'notch'>;
  codes?: Record<string, string[]>;
}

const F = (from: number, to: number, after = '') => Array.from({ length: to - from + 1 }, (_, i) => `F${from + i}${after}`);
const PAIRED = ['Backquote', ...DIGITS, 'Minus', 'Equal'];
const PAD: Row[] = [
  ['NumLock', 'NumpadDivide', 'NumpadMultiply', 'NumpadSubtract'], ['Numpad7', 'Numpad8', 'Numpad9'], ['Numpad4', 'Numpad5', 'Numpad6'],
  ['Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'NumpadDecimal'],
];
const NAV: Row[] = [['Insert', 'Home', 'PageUp'], ['Delete', 'End', 'PageDown'], [], [1, 'ArrowUp'], ['ArrowLeft', 'ArrowDown', 'ArrowRight']];
const SYSTEM: Row[] = [['PrintScreen', 'ScrollLock', 'Pause']];
/** Five rows to type on, 15 pitches wide. */
const block = (bottom: Row, caps = 1.75): Row[] => [
  [...PAIRED, ['Backspace', 2]],
  [['Tab', 1.5], ...LETTER_ROWS[0], 'BracketLeft', 'BracketRight', ['Backslash', 1.5]],
  [['CapsLock', caps], 1.75 - caps, ...LETTER_ROWS[1], 'Semicolon', 'Quote', ['Enter', 2.25]],
  [['ShiftLeft', 2.25], ...LETTER_ROWS[2], 'Comma', 'Period', 'Slash', ['ShiftRight', 2.75]],
  bottom,
];

function pcBoard({ look, print, tone = () => 'light', marks = {}, blocks, figures, left = 0, tall, enter, codes }: Made): Board {
  const place = (id: string) => ({ name: pcName(id), tone: tone(id), marks: marks[id] ?? pcMarks(id, print) });
  const keys = [
    ...blocks.flatMap(({ at: [x, y], rows: all }) => rows(all, place, x, y)),
    ...tall.map(({ id, at: [x, y] }) => ({ ...place(id), id, x, y, w: 1, h: 2 })),
    ...(enter ? [{ ...place('Enter'), id: 'Enter', ...enter }] : []),
  ];
  const end = (of: BoardKey[]): Pick<BoardPage, 'w' | 'h'> => ({ w: Math.max(...of.map(({ x, w }) => x + w)), h: Math.max(...of.map(({ y, h }) => y + h)) });
  const full: BoardPage = { id: 'all', ...end(keys), keys };
  return {
    look, full, narrow: narrowPc(full),
    middle: (high) => {
      const from = high ? 0 : figures;
      const mine = keys.filter(({ x, y, w }) => x >= left - 0.01 && x + w <= left + 15.05 && y >= from - 0.01).map((key) => ({ ...key, x: key.x - left, y: key.y - from }));
      return { id: 'main', ...end(mine), w: 15, keys: mine };
    },
    sender: (control) => pcSender(control, codes),
  };
}

const HELVETICA = 'Helvetica, Arial, "Liberation Sans", sans-serif';
const INK = '#2b2c33';
const LETTERS = new Set([...LETTER_ROWS.flat(), ...PAIRED, 'BracketLeft', 'BracketRight', 'Backslash', 'Semicolon', 'Quote', 'Comma', 'Period', 'Slash', 'Space']);
/** The pad's figures and most function keys are as light as the letters. */
const grey = (id: string) => (LETTERS.has(id) || /^Numpad[\dD](?!iv)/.test(id) || /^F([1-4]|9|1[0-2])$/.test(id) ? 'light' : 'dark');

export const MODEL_M = pcBoard({
  look: {
    shell: '#c5c0af', well: '#3a3a3c', tones: { light: '#d6d4c9', dark: '#a5a396' }, ink: INK, font: HELVETICA, weight: 400,
    slope: { side: 4, back: 2, front: 8 }, round: 5,
  },
  print: { letter: 17, pair: 13.5, word: 10 },
  tone: grey,
  figures: 2.18,
  blocks: [
    { at: [0, 0], rows: [['Escape', 1, ...F(1, 4), 0.5, ...F(5, 8), 0.5, ...F(9, 12)]] },
    { at: [15.5, 0], rows: SYSTEM },
    { at: [0, 2.18], rows: block([['ControlLeft', 1.5], 1, ['AltLeft', 1.5], ['Space', 7], ['AltRight', 1.5], 1, ['ControlRight', 1.5]]) },
    { at: [15.5, 2.18], rows: NAV },
    { at: [19, 2.18], rows: PAD },
  ],
  tall: [{ id: 'NumpadAdd', at: [22, 3.18] }, { id: 'NumpadEnter', at: [22, 5.18] }],
});

const macro = (text: string): Mark[] => text.split('\n').map((line, i) => ({ text: line, x: 0.1, y: 0.3 + i * 0.36, size: 9 }));
const G = 2.42;
/** Function keys on the left as well, and arrows for eight ways. The keys for macros are there, but no machine here hears them. */
export const GATEWAY = pcBoard({
  look: {
    shell: '#d0ccbe', well: '#6f6b61', tones: { light: '#dbd7ca', dark: '#a09f96' }, ink: '#2d2d30', font: HELVETICA, weight: 500,
    slope: { side: 4, back: 2, front: 7 }, round: 5,
  },
  print: { letter: 18, pair: 14, word: 9.5 },
  tone: (id) => (/\.left$/.test(id) || id === 'NumpadAdd' ? 'dark' : grey(id)),
  marks: {
    'way.7': [{ sign: 'upLeft', x: 0.5, y: 0.46, size: 8 }], 'way.9': [{ sign: 'upRight', x: 0.5, y: 0.46, size: 8 }],
    'way.1': [{ sign: 'downLeft', x: 0.5, y: 0.46, size: 8 }], 'way.3': [{ sign: 'downRight', x: 0.5, y: 0.46, size: 8 }], 'way.5': [], Backspace: [{ glyph: 'backspace', x: 0.5, y: 0.46, size: 10 }],
    'macro.program': macro('Progrm\nMacro'), 'macro.suspend': macro('Suspnd\nMacro'), 'macro.rate': macro('Repeat\nRate'), 'macro.remap': macro('Remap'),
  },
  codes: {
    ...Object.fromEntries(F(1, 12, '.left').map((id) => [id, [id.split('.')[0]]])),
    'way.7': ['ArrowUp', 'ArrowLeft'], 'way.9': ['ArrowUp', 'ArrowRight'], 'way.1': ['ArrowDown', 'ArrowLeft'], 'way.3': ['ArrowDown', 'ArrowRight'],
    'way.5': [], 'macro.program': [], 'macro.suspend': [], 'macro.rate': [], 'macro.remap': [],
  },
  figures: 1.54,
  left: G,
  blocks: [
    { at: [0, 0], rows: [F(11, 12, '.left')] },
    { at: [0, 1.54], rows: [1, 3, 5, 7, 9].map((from) => F(from, from + 1, '.left')) },
    { at: [G, 0], rows: [['Escape', 1.05, ...F(1, 4), 0.48, ...F(5, 8), 0.47, ...F(9, 12)]] },
    { at: [G + 15.6, 0], rows: SYSTEM },
    { at: [G + 19.2, 0], rows: [['macro.program', 'macro.suspend', 'macro.rate', 'macro.remap']] },
    {
      at: [G, 1.54],
      rows: [
        [...PAIRED, 'Backslash', 'Backspace'],
        [['Tab', 1.5], ...LETTER_ROWS[0], 'BracketLeft', 'BracketRight'],
        [['CapsLock', 1.75], ...LETTER_ROWS[1], 'Semicolon', 'Quote'],
        [['ShiftLeft', 2.25], ...LETTER_ROWS[2], 'Comma', 'Period', 'Slash', ['ShiftRight', 2.75]],
        [['ControlLeft', 1.5], 'MetaLeft', ['AltLeft', 1.5], ['Space', 7], ['AltRight', 1.5], 'MetaRight', ['ContextMenu', 1.5]],
      ],
    },
    { at: [G + 15.6, 1.54], rows: [...NAV.slice(0, 2), ['way.7', 'ArrowUp', 'way.9'], ['ArrowLeft', 'way.5', 'ArrowRight'], ['way.1', 'ArrowDown', 'way.3']] },
    { at: [G + 19.2, 1.54], rows: PAD },
  ],
  enter: { x: G + 12.75, y: 2.54, w: 2.25, h: 2, notch: { w: 0.75, h: 1 } },
  tall: [{ id: 'NumpadAdd', at: [G + 22.2, 2.54] }, { id: 'NumpadEnter', at: [G + 22.2, 4.54] }],
});

export const COMPAQ = pcBoard({
  look: {
    shell: '#d5d3c8', well: '#2a2b2d', tones: { light: '#dfddd3' }, ink: '#3a3b3f', font: HELVETICA, weight: 400,
    slope: { side: 4, back: 3, front: 6 }, round: 4,
  },
  print: { letter: 17, pair: 13.5, word: 10 },
  figures: 1.36,
  blocks: [
    { at: [0, 0], rows: [['Escape', 1, ...F(1, 4), 0.5, ...F(5, 8), 0.5, ...F(9, 12)]] },
    { at: [15.38, 0], rows: SYSTEM },
    {
      at: [0, 1.36],
      rows: block([['ControlLeft', 1.5], ['MetaLeft', 1.25], ['AltLeft', 1.25], ['Space', 5.75], ['AltRight', 1.25], ['MetaRight', 1.25], ['ContextMenu', 1.25], ['ControlRight', 1.5]], 1.46),
    },
    { at: [15.38, 1.36], rows: NAV },
    { at: [18.76, 1.36], rows: PAD },
  ],
  tall: [{ id: 'NumpadAdd', at: [21.76, 2.36] }, { id: 'NumpadEnter', at: [21.76, 4.36] }],
});

export const QUIETKEY = pcBoard({
  look: {
    shell: '#26282d', well: '#0b0c0e', tones: { light: '#33363d' }, ink: '#dfe0e3', font: `"Helvetica Neue", ${HELVETICA}`, weight: 400,
    slope: { side: 4, back: 2, front: 6 }, round: 4,
  },
  print: { letter: 16, pair: 13, word: 10 },
  figures: 1.5,
  blocks: [
    { at: [0, 0], rows: [['Escape', 0.4, ...F(1, 4), 0.28, ...F(5, 8), 0.28, ...F(9, 12)]] },
    { at: [15.25, 0], rows: SYSTEM },
    {
      at: [0, 1.5],
      rows: block([['ControlLeft', 1.25], ['MetaLeft', 1.25], ['AltLeft', 1.25], ['Space', 6.25], ['AltRight', 1.25], ['MetaRight', 1.25], ['ContextMenu', 1.25], ['ControlRight', 1.25]], 1.4),
    },
    { at: [15.25, 1.5], rows: NAV },
    { at: [18.5, 1.5], rows: PAD },
  ],
  tall: [{ id: 'NumpadAdd', at: [21.5, 2.5] }, { id: 'NumpadEnter', at: [21.5, 4.5] }],
});
