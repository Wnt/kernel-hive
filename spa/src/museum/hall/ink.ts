// What a visitor writes on printed sheets. It is kept as strokes, so that the
// scanner can draw the same marks on its own picture of the page: the nibs here and
// those of the printer's front end (markup.py, scripts/provision/hpm477) are alike.
import { fetchTexture } from './files';
import { TIGHT } from './lean';
import { printedPage, type Drawn, type Page, type Pages } from './pages';

export type PenName = 'ball' | 'marker';
/** Points x, y after each other, each 0 to 10000 from the top left of the page's picture. */
export interface Stroke { pen: PenName; at: number[] }
/** What is written on a page of the printer, by the name of its picture. */
export interface Marked { page: string; marks: Stroke[] }

export const WHOLE = 10000;
/** The size of an A4 page's picture as the printer draws it (Letter's is a little wider), which the nibs are measured on. */
const [WIDE, HIGH] = [1216, 1712];
const PENS: Record<PenName, { nib: number; color: string; cost: number; step: number }> = {
  ball: { nib: 2.8, color: 'rgb(28 52 148)', cost: 1, step: 1 },
  marker: { nib: 13, color: 'rgb(24 24 28)', cost: 4, step: 3 },
};
/** The printer takes no more than this on one side; the pen writes no more before that. */
const MOST = { ink: 38000, strokes: 1900, points: 15000 };
/** How far a point may be off the line without which the line looks the same, in pixels of the picture. */
const FINE = 0.3;

const far = (at: readonly number[], i: number, j: number) => Math.hypot(((at[j] - at[i]) * WIDE) / WHOLE, ((at[j + 1] - at[i + 1]) * HIGH) / WHOLE);

/** The line without the points it can do without. */
export function thin(at: readonly number[]): number[] {
  const last = at.length - 2;
  if (last < 4) return [...at];
  const keep = new Set([0, last]);
  const spans: [number, number][] = [[0, last]];
  for (let span = spans.pop(); span; span = spans.pop()) {
    const [from, to] = span;
    const [bx, by] = [((at[to] - at[from]) * WIDE) / WHOLE, ((at[to + 1] - at[from + 1]) * HIGH) / WHOLE];
    const long = bx * bx + by * by;
    let [most, split] = [FINE, -1];
    for (let i = from + 2; i < to; i += 2) {
      const [px, py] = [((at[i] - at[from]) * WIDE) / WHOLE, ((at[i + 1] - at[from + 1]) * HIGH) / WHOLE];
      const along = long ? Math.min(1, Math.max(0, (px * bx + py * by) / long)) : 0;
      const off = Math.hypot(px - bx * along, py - by * along);
      if (off > most) [most, split] = [off, i];
    }
    if (split < 0) continue;
    keep.add(split);
    spans.push([from, split], [split, to]);
  }
  return [...keep].sort((a, b) => a - b).flatMap((i) => [at[i], at[i + 1]]);
}

const costOf = ({ pen, at }: Stroke) => {
  const { step, cost } = PENS[pen];
  let sum = cost;
  for (let i = 2; i < at.length; i += 2) sum += Math.max(1, Math.ceil(far(at, i - 2, i) / step)) * cost;
  return sum;
};

type Context = Pick<CanvasRenderingContext2D, 'canvas' | 'setTransform' | 'beginPath' | 'moveTo' | 'lineTo' | 'stroke' | 'save' | 'restore'>
  & { lineWidth: number; strokeStyle: unknown; lineCap: string; lineJoin: string; globalCompositeOperation: string };

/** Draws a stroke, or what of it comes after its point `from`. */
function paint(context: Context, { pen, at }: Stroke, from = 0) {
  const { width, height } = context.canvas;
  const { nib, color } = PENS[pen];
  context.save();
  // Whoever drew the paper may have left it measured in its own way.
  context.setTransform(1, 0, 0, 1, 0, 0);
  // Ink never makes the print under it lighter.
  Object.assign(context, {
    globalCompositeOperation: 'darken', lineWidth: (nib * width) / WIDE, strokeStyle: color, lineCap: 'round', lineJoin: 'round',
  });
  const [first, ...rest] = Array.from({ length: at.length / 2 - from }, (_, i) => [(at[(from + i) * 2] * width) / WHOLE, (at[(from + i) * 2 + 1] * height) / WHOLE] as const);
  context.beginPath();
  context.moveTo(...first);
  // A dot is a line that goes nowhere; without any length some browsers leave it out.
  if (!rest.length) context.lineTo(first[0] + 0.01, first[1]);
  for (const point of rest) context.lineTo(...point);
  context.stroke();
  context.restore();
}

interface Written { page: Drawn; strokes: Stroke[]; spent: number }

async function pictureOf(page: Page, wide?: number): Promise<HTMLCanvasElement> {
  if (typeof page !== 'string') return page(wide);
  const picture = await fetchTexture(page, { repeat: false, mipmaps: false, most: TIGHT ? 1200 : 2048 });
  const image = picture.image as ImageBitmap;
  const canvas = document.createElement('canvas');
  [canvas.width, canvas.height] = [image.width, image.height];
  canvas.getContext('2d')!.drawImage(image, 0, 0);
  picture.dispose();
  image.close();
  return canvas;
}

export class Ink {
  /** By the address of the printer's page, or by what draws the page of another. */
  private written = new Map<string, Written>();
  private others = new WeakMap<Drawn, Written>();
  private stroke: { on: Written; now: Stroke; spent: number } | null = null;

  private of(page: Page) {
    const bare = printedPage(page);
    return typeof bare === 'string' ? this.written.get(bare) : this.others.get(bare);
  }

  private sheet(page: Page): Written {
    const known = this.of(page);
    if (known) return known;
    const bare = printedPage(page);
    const strokes: Stroke[] = [];
    const drawn: Drawn = Object.assign(async (wide?: number) => {
      const canvas = await pictureOf(bare, wide);
      const context = canvas.getContext('2d')!;
      for (const stroke of strokes) paint(context, stroke);
      return canvas;
    }, { of: bare });
    const made = { page: drawn, strokes, spent: 0 };
    if (typeof bare === 'string') this.written.set(bare, made);
    else this.others.set(bare, made);
    return made;
  }

  /** A page as it looks now: as it was printed until something is written on it. */
  pageOf(page: Page): Page {
    const known = this.of(page);
    return known?.strokes.length ? known.page : page;
  }

  /** The same page, to write on. */
  toWrite(page: Page): Page { return this.sheet(page).page; }

  /** Told what was written on, as it was printed. */
  onWritten: (page: Page) => void = () => {};

  /** What is written on a page of any paper. */
  strokesOn(page: Page): Stroke[] { return (this.of(page)?.strokes ?? []).map(({ pen, at }) => ({ pen, at: [...at] })); }

  /** Has this written on a page, and nothing else. */
  put(page: Page, strokes: readonly Stroke[]) {
    const on = this.sheet(page);
    on.strokes.splice(0, Infinity, ...strokes.map(({ pen, at }) => ({ pen, at: [...at] })));
    on.spent = strokes.reduce((sum, stroke) => sum + costOf(stroke), 0);
  }

  /** Two names of one sheet: what is written on it goes from one to the other, and nothing else is there. */
  copy(from: Page, to: Page) {
    this.put(to, this.strokesOn(from));
    this.onWritten(printedPage(to));
  }

  /** What is written on a page. */
  marksOn(url: string): Marked {
    const name = decodeURIComponent(url.slice(url.lastIndexOf('/') + 1));
    return { page: name, marks: this.strokesOn(url) };
  }

  /** A pen is put on a page. */
  begin(pages: Pages, page: Page, pen: PenName, x: number, y: number) {
    this.end();
    const on = this.sheet(page);
    const points = on.strokes.reduce((sum, { at }) => sum + at.length / 2, 0);
    if (on.spent >= MOST.ink || on.strokes.length >= MOST.strokes || points >= MOST.points) return;
    const now: Stroke = { pen, at: [Math.round(x), Math.round(y)] };
    on.strokes.push(now);
    this.stroke = { on, now, spent: PENS[pen].cost };
    this.draw(pages, 0);
  }

  /** And goes on there. */
  go(pages: Pages, x: number, y: number) {
    const { stroke } = this;
    if (!stroke) return;
    const { now: { at, pen }, on } = stroke;
    const next = [Math.round(x), Math.round(y)];
    if (next[0] === at[at.length - 2] && next[1] === at[at.length - 1]) return;
    const cost = costOf({ pen, at: [...at.slice(-2), ...next] }) - PENS[pen].cost;
    // Dry.
    if (on.spent + stroke.spent + cost > MOST.ink) return;
    stroke.spent += cost;
    at.push(...next);
    this.draw(pages, at.length / 2 - 2);
  }

  private draw(pages: Pages, from: number) {
    const { on: { page }, now } = this.stroke!;
    pages.write(page, (context) => paint(context, now, from));
  }

  /** The pen is lifted. */
  end() {
    if (!this.stroke) return;
    const { on, now } = this.stroke;
    this.stroke = null;
    now.at = thin(now.at);
    on.spent += costOf(now);
    this.onWritten(printedPage(on.page));
  }

  /** It was no stroke after all, as when a second finger comes to zoom. */
  undo(pages: Pages) {
    if (!this.stroke) return;
    const { on, now } = this.stroke;
    this.stroke = null;
    on.strokes.splice(on.strokes.indexOf(now), 1);
    pages.redo(on.page);
  }

  /** Forgets what was written on sheets that are gone: the printer uses the names of its pages again. */
  keep(urls: ReadonlySet<string>) {
    for (const url of this.written.keys()) if (!urls.has(url)) this.written.delete(url);
  }
}
