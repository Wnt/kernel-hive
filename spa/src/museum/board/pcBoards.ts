// The PC keyboards of the hall. Keys, their widths and their colours are those of the
// models (blender/hq/machines/*_modelm.py, *_kbd.py, *_desk.py), which were measured
// from photos of the real ones; the lengths are key pitches of 19.05 mm.
import type { Mark } from './boardTypes';
import { block, F, grey, HELVETICA, INK, NAV, PAD, PAIRED, pcBoard, SYSTEM } from './pcBoard';
import { LETTER_ROWS } from './pcKeys';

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
