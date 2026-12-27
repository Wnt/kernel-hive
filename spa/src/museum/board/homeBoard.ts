// What makes a keyboard of the hall out of the measures and prints of a home computer.
import type { ModRole } from '../../ui/device/deviceTypes';
import { pcSender, printedSender, type Codes } from './boardSender';
import type { Board, BoardKey, BoardLook, BoardPage } from './boardTypes';
import { marksOf, nameOf, type HomeKey, type KeyPrint, type Placed, type Type } from './homeKeys';
import { DIGITS, LETTER_ROWS, NARROW, rows, type Row } from './pcKeys';

interface Home {
  look: BoardLook;
  type: Type;
  /** What stands on each key. A letter needs no line of its own. */
  keys: Record<string, KeyPrint>;
  /** The tone of a key, if not the first. */
  tone?: (id: string) => string | undefined;
  /** Blocks of keys and the corner each starts from; `h` is how high their rows are. */
  blocks: { at: [number, number]; rows: Row[]; h?: number }[];
  /** Keys that are no part of a row: two rows high, or without a corner. */
  loose?: (Pick<BoardKey, 'id' | 'x' | 'y' | 'w' | 'h' | 'notch'>)[];
  /** The first page of a phone, and the others: their rows are drawn out to its width. */
  main: Row[];
  more?: Row[];
  pad?: Row[];
  /** The part to type on, from one key pitch to another, for a page that is wide but not wide enough. */
  middle?: [from: number, to: number, top?: number];
  /** What its keys send as a PC's, if not the code that is their id. */
  codes?: Codes;
  /** Keys that wait for the next one when they are tapped, if not Shift, Ctrl and Alt. */
  latches?: RegExp;
  /** For an emulator that wants characters: the keys that are held with others. */
  mods?: Record<string, ModRole>;
  /** For such an emulator, the keys that may be down at the same time. */
  together?: RegExp;
  /** The second page of a phone has keys that the real keyboard lacks: it stays beside the whole keyboard too. */
  beyond?: boolean;
}

const [Q, A, Z] = LETTER_ROWS;

/** The page to type on, as wide as ten figures; `last` stands at the end of the middle row. */
export const typing = (shift: string, del: string, bottom: Row, last?: string): Row[] => [
  DIGITS, [0.5, ...Q], last ? [0.25, ...A, [last, 1.25]] : [0.75, ...A], [[shift, 1.25], ...Z, [del, 2.25]], bottom,
];

const long = (row: Row) => row.reduce<number>((sum, one) => sum + (typeof one === 'number' ? one : typeof one === 'string' ? 1 : one[1]), 0);
const drawnOut = (row: Row): Row => {
  const by = NARROW / long(row);
  return row.map((one) => (typeof one === 'number' ? one * by : typeof one === 'string' ? [one, by] : [one[0], one[1] * by]));
};

export function homeBoard({ look, type, keys, tone = () => undefined, blocks, loose = [], main, more = [], pad, middle, codes, latches, mods, together, beyond }: Home): Board {
  const [plain] = Object.keys(look.tones);
  const printed = (id: string): HomeKey => {
    const key = keys[id] ?? /^(?:Key|Digit|Numpad)(.)$/.exec(id)?.[1] ?? /^F\d+$/.exec(id)?.[0];
    if (key === undefined) throw new Error(`no print for ${id}`);
    return typeof key === 'string' ? { print: key } : key;
  };
  const place = (id: string): Placed => {
    const key = printed(id);
    return { name: nameOf(key), tone: key.tone ?? tone(id) ?? plain, marks: marksOf(key, type) };
  };
  const all = [...blocks.flatMap(({ at: [x, y], rows: some, h }) => rows(some, place, x, y, h)), ...loose.map((key) => ({ ...place(key.id), ...key }))];
  const end = (of: BoardKey[]) => ({ w: Math.max(...of.map(({ x, w }) => x + w)), h: Math.max(...of.map(({ y, h }) => y + h)) });
  const page = (id: BoardPage['id'], some: Row[]): BoardPage => ({ id, w: NARROW, h: some.length, keys: rows(some, place) });
  const drawing = mods && {
    keys: [...new Set([...all.map(({ id }) => id), ...[...main, ...more].flat().flatMap((one) => (typeof one === 'number' ? [] : typeof one === 'string' ? [one] : [one[0]]))])].map((id) => {
      const { sent } = printed(id);
      const letter = id.slice(-1);
      return { ...(sent ?? { kind: 'char' as const, keysym: letter.toLowerCase().charCodeAt(0), base: letter.toLowerCase(), shift: letter }), id, hint: id, box: { x: 0, y: 0, w: 1, h: 1 } };
    }),
    mods,
  };
  return {
    look,
    full: { id: 'all', ...end(all), keys: all },
    narrow: [page('main', main), ...(more.length ? [page('more', more.map(drawnOut))] : []), ...(pad ? [page('pad', pad.map(drawnOut))] : [])],
    beyond: beyond ? page('more', more.map(drawnOut)) : undefined,
    middle: middle && ((high) => {
      const [from, to, top = 0] = middle;
      const above = high ? 0 : top;
      const mine = all.filter(({ x, y, w }) => x >= from - 0.01 && x + w <= to + 0.01 && y >= above - 0.01).map((key) => ({ ...key, x: key.x - from, y: key.y - above }));
      return { id: 'main', ...end(mine), w: to - from, keys: mine };
    }),
    // Neither kind starts a held key over: these machines, and the emulators, do that themselves.
    sender: (control) => (drawing ? printedSender(drawing, control, 0, together) : pcSender(control, codes, { latches, repeats: false })),
  };
}
