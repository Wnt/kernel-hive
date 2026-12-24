import type { Board, BoardKey, BoardPage } from './boardTypes';

/** The narrowest key that a thumb finds without looking twice. The figures of a phone's own keyboard are no wider. */
const THUMB = 40;
const WIDEST = 72;
/** A key is this high at least, and at most: in a tall page there is room to spare. */
const LOW = 34;
const HIGH = 50;
/** The whole keyboard may have rows this low before its middle block takes over. */
const LEAST = 30;
/** The strip with the pages, above the keys, is lower in a low page (board.css). */
const STRIP = { low: 32, other: 40 };
const LOW_PAGE = 500;
/** A touch this near a key is meant for it: nothing between the keys is dead. */
const SLACK = 20;

interface Layout {
  pages: BoardPage[];
  /** Pixels from one key to the next, and from row to row, on the page of that number. */
  size: (page: BoardPage) => { pitch: number; row: number };
}

/**
 * The keyboard for a page: the whole of it as it really is where its keys are wide
 * enough for a thumb, then its middle block, and else the same keys closed up.
 * `wide` is what the keys may take, the rest is the whole page.
 */
export function layoutOf(board: Board, wide: number, page: { wide: number; high: number }): Layout {
  const tall = page.high > page.wide;
  const middle = board.middle?.(tall);
  const [first, ...rest] = board.narrow;
  const room = page.high * (tall ? 0.45 : 0.56) - (page.high < LOW_PAGE ? STRIP.low : STRIP.other);
  const pages = wide / board.full.w >= THUMB && room / board.full.h >= LEAST ? [board.full]
    : middle && wide / middle.w >= THUMB ? [middle, ...rest] : [first, ...rest];
  // The pages are equally high, so that the machine above stands still.
  const rows = Math.max(...pages.map(({ h }) => h));
  const row = Math.max(LOW, Math.min(HIGH, room / rows));
  return { pages, size: ({ w, h }) => ({ pitch: Math.min(WIDEST, wide / w), row: Math.min(HIGH * 1.2, (row * rows) / h) }) };
}

/** The key under a point, or the nearest one to it. */
export function keyAt(keys: BoardKey[], [x, y]: [number, number], { pitch, row }: { pitch: number; row: number }): string | null {
  let [found, nearest]: [string | null, number] = [null, SLACK];
  for (const key of keys) {
    const outside = (at: number, from: number, long: number) => Math.max(from - at, at - from - long, 0);
    let away = Math.hypot(outside(x, key.x * pitch, key.w * pitch), outside(y, key.y * row, key.h * row));
    if (key.notch) {
      const missing = Math.min((key.x + key.notch.w) * pitch - x, (key.y + key.notch.h) * row - y);
      away = Math.max(away, Math.min(missing, SLACK));
    }
    if (away < nearest) [found, nearest] = [key.id, away];
  }
  return found;
}
