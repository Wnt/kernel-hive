import type { Board, BoardKey, BoardPage } from './boardTypes';

/** The narrowest key that a thumb finds without looking twice. The figures of a phone's own keyboard are no wider. */
const THUMB = 40;
const WIDEST = 72;
/** A key is this high at least, and at most: in a tall page there is room to spare. */
const LOW = 34;
const HIGH = 50;
/** The whole keyboard may have rows this low before its middle block takes over. */
const LEAST = 30;
/** The strip with the pages, above the keys (board.css). */
const STRIP = 40;
/** A phone on its side has little height, and Safari takes some of that: there the strip stands beside the keys. */
const LOW_PAGE = 500;
/** What the whole keyboard may take of such a page. The hall keeps 35 parts in 100 for the machine (hall/seat.ts). */
const LOW_SHARE = 0.61;
/** A touch this near a key is meant for it: nothing between the keys is dead. */
const SLACK = 20;

interface Layout {
  pages: BoardPage[];
  /** Pixels from one key to the next, and from row to row, on the page of that number. */
  size: (page: BoardPage) => { pitch: number; row: number };
}

/** The page, and what lies under the keys: the rim of the case, or a phone's home bar. */
export interface Room { wide: number; high: number; below?: number }

/**
 * The keyboard for a page: the whole of it as it really is where its keys are wide
 * enough for a thumb, then its middle block, and else the same keys closed up.
 * `wide` is what the keys may take, the rest is the whole page.
 */
export function layoutOf(board: Board, wide: number, page: Room): Layout {
  const tall = page.high > page.wide;
  const low = !tall && page.high < LOW_PAGE;
  const middle = board.middle?.(tall);
  const [first, ...rest] = board.narrow;
  const room = low ? page.high * LOW_SHARE - (page.below ?? 0) : page.high * (tall ? 0.45 : 0.56) - STRIP;
  const pages = wide / board.full.w >= THUMB && room / board.full.h >= LEAST ? [board.full, ...(board.beyond ? [board.beyond] : [])]
    : middle && wide / middle.w >= THUMB ? [middle, ...rest] : [first, ...rest];
  // The pages are equally high, so that the machine above stands still.
  const rows = Math.max(...pages.map(({ h }) => h));
  const row = Math.max(low ? 0 : LOW, Math.min(HIGH, room / rows));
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
