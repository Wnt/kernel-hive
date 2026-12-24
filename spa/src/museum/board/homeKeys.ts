// The keys of the hall's home computers: what is printed on each, written down in
// short, and what it sends. The keyboards themselves are in the …Boards.ts files.
import type { DeviceKey, Glyph } from '../../ui/device/deviceTypes';
import type { BoardKey, Mark } from './boardTypes';
import { DIGITS, PAIRS } from './pcKeys';

/** How a maker prints: the sizes in pixels on a key as wide as a thumb needs, and where on the key. */
export interface Type {
  one: number;
  pair: number;
  word: number;
  /** In the upper left corner, not in the middle. */
  corner?: boolean;
  /** In the lower left corner. */
  low?: boolean;
}

/** What a key tells an emulator that wants characters and not keys (printedSender). */
export type Sent = Pick<DeviceKey, 'kind' | 'keysym'> & Partial<Pick<DeviceKey, 'base' | 'shift' | 'chord' | 'chrChord'>>;

export interface HomeKey {
  /**
   * What stands on it: 'A', '!|1' for one over the other, 'CLR\nHOME' for a word in
   * two lines, and '^left' for an arrow or another sign. Or marks of its own.
   */
  print: string | Mark[];
  /** What a screen reader says, if not the print. */
  name?: string;
  tone?: string;
  ink?: string;
  /** Graphic signs, one or two: see petscii.tsx. */
  signs?: string;
  /** What stands above it on the plate that the keys come through. */
  plate?: { text: string; ink?: string };
  /** A word on its front. */
  front?: string;
  sent?: Sent;
}
export type KeyPrint = string | HomeKey;

const SAID: Record<string, string> = {
  '^left': 'Left', '^right': 'Right', '^up': 'Up', '^down': 'Down', '^cbm': 'Commodore', '^shift': 'Shift', '^tab': 'Tab', '^backspace': 'Backspace',
  '^enter': 'Return', '': 'Space',
};
const SIGNED = new Set(['cbm', 'win', 'menu', 'amiga', 'amigaOpen', 'apple', 'appleOpen', 'command', 'upLeft', 'upRight', 'downLeft', 'downRight']);

const middle = (text: string, size: number, y = 0.5, x = 0.5): Mark => ({ text, x, y, size, anchor: 'middle' });

/** One thing printed on a key, with its middle at a height. */
function mark(text: string, y: number, size: number, { word, corner, low }: Type): Mark {
  if (/^\^[a-zA-Z]/.test(text)) {
    const name = text.slice(1);
    const sized = { x: corner || low ? 0.28 : 0.5, y, size: size * 0.5 };
    return SIGNED.has(name) ? { sign: name as Mark['sign'], ...sized } : { glyph: name as Glyph, ...sized };
  }
  const fits = /^[Ff]\d+$/.test(text) ? size : text.length > 2 ? Math.min(size, word) : /^[A-Za-z\u3040-\u9fff]{2}$/.test(text) ? Math.min(size, word * 1.25) : size;
  // A star stands high in its line.
  const at = text === '*' ? y + 0.08 : y;
  return corner || low ? { text, x: 0.14, y: at, size: fits } : middle(text, fits, at);
}

export function marksOf(key: KeyPrint, type: Type): Mark[] {
  if (typeof key === 'string') return marksOf({ print: key }, type);
  const { print, signs, front, ink, plate } = key;
  const marks: Mark[] = typeof print !== 'string' ? [...print]
    : print === '' ? []
      : /.\|.|.\|$/.test(print) && print !== '||' ? pair(print, type)
        : print.includes('\n') ? lines(print, type)
          : [mark(print, type.corner ? 0.36 : type.low ? 0.66 : 0.5, print.length > 2 && !/^\^|^[Ff]\d+$/.test(print) ? type.word * 1.15 : type.one, type)];
  if (signs) marks.push({ signs, x: 0.5, y: 0.5, size: 7 });
  if (front) marks.push({ ...middle(front, 7, 1), front: true });
  if (plate) marks.push({ ...middle(plate.text, 7.5), ink: plate.ink, plate: true });
  return ink ? marks.map((one) => ({ ink, ...one })) : marks;
}

function pair(print: string, type: Type): Mark[] {
  const cut = print.indexOf('|', 1);
  return [print.slice(0, cut), print.slice(cut + 1)].filter(Boolean).map((text, i) => mark(text, i ? 0.73 : 0.27, type.pair, type));
}

function lines(print: string, type: Type): Mark[] {
  const all = print.split('\n');
  const [from, step] = all.length > 2 ? [0.2, 0.3] : type.corner ? [0.3, 0.36] : type.low ? [0.34, 0.36] : [0.28, 0.44];
  return all.map((text, i) => mark(text, from + i * step, type.word, type));
}

/** What a screen reader says for a print. */
export function nameOf(key: KeyPrint): string {
  if (typeof key !== 'string') return key.name ?? (typeof key.print === 'string' ? nameOf(key.print) : '');
  if (SAID[key] !== undefined) return SAID[key];
  const lower = /.\|./.test(key) ? key.slice(key.indexOf('|', 1) + 1) : key;
  // A screen reader may spell what is all capitals.
  return SAID[lower] ?? lower.replace(/\n/g, ' ').replace(/[A-Z]{3,}/g, (word) => word[0] + word.slice(1).toLowerCase());
}

/** The signs of a US keyboard, where a machine has them on the same keys. */
export const US: Record<string, string> = Object.fromEntries(Object.entries(PAIRS).map(([id, [upper, lower]]) => [id, `${upper}|${lower}`]));
/** The figures with the Shift signs of the row, from 1 to 0. */
export const figures = (upper: string[]) => Object.fromEntries(DIGITS.map((id, i) => [id, upper[i] ? `${upper[i]}|${id.slice(-1)}` : id.slice(-1)]));

export type Placed = Pick<BoardKey, 'name' | 'tone' | 'marks'>;

/** Keys that send the character printed on them, a key by its keysym, and one that is held with another. */
export const char = (base: string, shift?: string): Sent => ({ kind: 'char', keysym: base.charCodeAt(0), base, shift });
export const named = (keysym: number): Sent => ({ kind: 'key', keysym });
export const held = (keysym: number): Sent => ({ kind: 'mod', keysym });
/** Several keys at once, by their keysyms. */
export const chord = (...keysyms: number[]): Sent => ({ kind: 'key', keysym: keysyms[keysyms.length - 1], chord: keysyms });
