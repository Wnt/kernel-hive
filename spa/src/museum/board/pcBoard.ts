// What makes a PC keyboard of the hall out of its measures (pcBoards.ts, morePcBoards.ts).
import type { Board, BoardKey, BoardLook, BoardPage, Mark } from './boardTypes';
import { pcSender } from './boardSender';
import { DIGITS, LETTER_ROWS, narrowPc, PAD_FIGURES, pcMarks, pcName, rows, wordMarks, type Print, type Row } from './pcKeys';

export interface Made {
  look: BoardLook;
  print: Print;
  /** The tone of a key, if not the first. */
  tone?: (id: string) => string;
  /** Print of its own. */
  marks?: Record<string, Mark[]>;
  /** Words of its own, printed in the board's way. */
  words?: Record<string, string>;
  /** Blocks of keys and the corner each starts from; `h` is how high their rows are. */
  blocks: { at: [number, number]; rows: Row[]; h?: number }[];
  /** Where the row of figures begins, below the function keys. */
  figures: number;
  /** Where the block to type on begins. */
  left?: number;
  /** Two keys high, or more. */
  tall?: { id: string; at: [number, number]; h?: number }[];
  /** An Enter key that is an L. */
  enter?: Pick<BoardKey, 'x' | 'y' | 'w' | 'h' | 'notch'>;
  codes?: Record<string, string[]>;
  /** Keys that a phone does without too, because the machine knows none such. */
  lacks?: RegExp;
}

export const F = (from: number, to: number, after = '') => Array.from({ length: to - from + 1 }, (_, i) => `F${from + i}${after}`);
export const PAIRED = ['Backquote', ...DIGITS, 'Minus', 'Equal'];
export const PAD: Row[] = [
  ['NumLock', 'NumpadDivide', 'NumpadMultiply', 'NumpadSubtract'], ['Numpad7', 'Numpad8', 'Numpad9'], ['Numpad4', 'Numpad5', 'Numpad6'],
  ['Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'NumpadDecimal'],
];
export const NAV: Row[] = [['Insert', 'Home', 'PageUp'], ['Delete', 'End', 'PageDown'], [], [1, 'ArrowUp'], ['ArrowLeft', 'ArrowDown', 'ArrowRight']];
export const SYSTEM: Row[] = [['PrintScreen', 'ScrollLock', 'Pause']];
/** Five rows to type on, 15 pitches wide. */
export const block = (bottom: Row, caps = 1.75): Row[] => [
  [...PAIRED, ['Backspace', 2]],
  [['Tab', 1.5], ...LETTER_ROWS[0], 'BracketLeft', 'BracketRight', ['Backslash', 1.5]],
  [['CapsLock', caps], 1.75 - caps, ...LETTER_ROWS[1], 'Semicolon', 'Quote', ['Enter', 2.25]],
  [['ShiftLeft', 2.25], ...LETTER_ROWS[2], 'Comma', 'Period', 'Slash', ['ShiftRight', 2.75]],
  bottom,
];

export function pcBoard({ look, print, tone = () => 'light', marks = {}, words = {}, blocks, figures, left = 0, tall = [], enter, codes, lacks = /^Meta|^ContextMenu$/ }: Made): Board {
  const place = (id: string) => ({ name: pcName(id), tone: tone(id), marks: marks[id] ?? (words[id] ? wordMarks(words[id], print.word) : pcMarks(id, print)) });
  const keys = [
    ...blocks.flatMap(({ at: [x, y], rows: all, h }) => rows(all, place, x, y, h)),
    ...tall.map(({ id, at: [x, y], h = 2 }) => ({ ...place(id), id, x, y, w: 1, h })),
    ...(enter ? [{ ...place('Enter'), id: 'Enter', ...enter }] : []),
  ];
  const end = (of: BoardKey[]): Pick<BoardPage, 'w' | 'h'> => ({ w: Math.max(...of.map(({ x, w }) => x + w)), h: Math.max(...of.map(({ y, h }) => y + h)) });
  const full: BoardPage = { id: 'all', ...end(keys), keys };
  return {
    look, full, narrow: narrowPc(full, (id) => (lacks.test(id) ? null : place(id))),
    middle: (high) => {
      const from = high ? 0 : figures;
      const mine = keys.filter(({ x, y, w }) => x >= left - 0.01 && x + w <= left + 15.05 && y >= from - 0.01).map((key) => ({ ...key, x: key.x - left, y: key.y - from }));
      return { id: 'main', ...end(mine), w: 15, keys: mine };
    },
    sender: (control) => pcSender(control, keys.some(({ id }) => id === 'Home') ? { ...PAD_FIGURES, ...codes } : codes),
  };
}

export const HELVETICA = 'Helvetica, Arial, "Liberation Sans", sans-serif';
export const INK = '#2b2c33';
const LETTERS = new Set([...LETTER_ROWS.flat(), ...PAIRED, 'BracketLeft', 'BracketRight', 'Backslash', 'Semicolon', 'Quote', 'Comma', 'Period', 'Slash', 'Space']);
/** The pad's figures and most function keys are as light as the letters. */
export const grey = (id: string) => (LETTERS.has(id) || /^Numpad[\dD](?!iv)/.test(id) || /^F([1-4]|9|1[0-2])$/.test(id) ? 'light' : 'dark');
