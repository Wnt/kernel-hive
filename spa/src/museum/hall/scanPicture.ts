// A sheet as the office printer's scanner takes it from the hall: the picture of an A4 page, 150 dots to
// the inch, row by row and compressed (markup.py `picture`, scripts/provision/hpm477). A page of other
// paper lies in the middle of it, as large as goes: two folded forms fill a sheet almost to its edges.
import type { Page } from './pages';

export const [WIDE, HIGH] = [1240, 1754];

/** Where a picture lies on the sheet, no larger than it is wide or high. */
export function placeOf(wide: number, high: number): [x: number, y: number, wide: number, high: number] {
  const by = Math.min(WIDE / wide, HIGH / high);
  const [w, h] = [Math.round(wide * by), Math.round(high * by)];
  return [Math.floor((WIDE - w) / 2), Math.floor((HIGH - h) / 2), w, h];
}

/** The three colours of each dot, with 32 steps of each: more only makes a photograph longer. White stays white. */
export function rowsOf(dots: Uint8ClampedArray): Uint8Array<ArrayBuffer> {
  const rows = new Uint8Array((dots.length / 4) * 3);
  for (let from = 0, to = 0; from < dots.length; from += 4) {
    for (let i = 0; i < 3; i += 1, to += 1) rows[to] = (dots[from + i] & 0xf8) | (dots[from + i] >> 5);
  }
  return rows;
}

async function drawn(page: Page): Promise<Uint8Array<ArrayBuffer>> {
  if (typeof page === 'string') throw new Error(`${page} is not in hand`);
  const picture = await page(WIDE);
  const canvas = Object.assign(document.createElement('canvas'), { width: WIDE, height: HIGH });
  const pen = canvas.getContext('2d', { willReadFrequently: true })!;
  pen.fillStyle = '#fff';
  pen.fillRect(0, 0, WIDE, HIGH);
  pen.imageSmoothingQuality = 'high';
  pen.drawImage(picture, ...placeOf(picture.width, picture.height));
  return rowsOf(pen.getImageData(0, 0, WIDE, HIGH).data);
}

/** One sheet, with its back if it has one. */
export async function scanPicture(sides: readonly Page[]): Promise<Blob> {
  const rows: Uint8Array<ArrayBuffer>[] = [];
  for (const side of sides) rows.push(await drawn(side));
  return new Response(new Blob(rows).stream().pipeThrough(new CompressionStream('deflate'))).blob();
}
