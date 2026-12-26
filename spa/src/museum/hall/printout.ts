// What the CRAY sent its printer, as pages: lines of up to 132 characters, form feeds, and rows
// of 1,056 dots for the drawing on the banner. The Gould put down 100 dots to the inch, and all
// lengths here are its dots.

/** The width of a line, and of the roll it is printed on. */
export const LINE = 1056;
export const ROLL = 1100;
const CELL = LINE / 132;
/** Six lines to the inch. */
const PITCH = 100 / 6;
/** So many lines are a full page, give or take a blank one: the operating system feeds the form after 50. */
const FULL = 48;
/** A sheet to hold, cut from the roll in the proportions of the hall's paper. */
export const SHEET: [number, number] = [ROLL + 20, Math.round((ROLL + 20) * Math.SQRT2)];
const [EDGE, TOP] = [(SHEET[0] - LINE) / 2, 50];
const FONT = '13px Menlo, Consolas, "DejaVu Sans Mono", "Liberation Mono", "Courier New", monospace';

interface Row { y: number; text?: string; /** Where each black stretch begins, and how long it is. */ dots?: [number, number][] }
export interface Block { rows: Row[]; high: number }

function dotsOf(line: string): [number, number][] {
  return [...line.slice(0, LINE).matchAll(/\S+/g)].map((run) => [run.index ?? 0, run[0].length]);
}

/** The pages with something on them, from the top of the paper down. A page the system filled goes on
 *  in the next one, as the picture of a job does that is longer than 50 lines: on a roll that is one piece. */
export function blocksOf(text: string): Block[] {
  const blocks: Block[] = [];
  const room = SHEET[1] - 2 * TOP;
  let goesOn = false;
  for (const page of text.replace(/\r/g, '').split('\f')) {
    const lines = page.split('\n').filter((line) => line.trim() !== '/EOF');
    while (lines.length && !lines[lines.length - 1].trim()) lines.pop();
    if (!lines.length) continue;
    // What goes on does so in the next line, without the blank one the new form began with.
    while (goesOn && !lines[0].trim()) lines.shift();
    const last = blocks[blocks.length - 1];
    let block: Block = goesOn && last.high + lines.length * PITCH <= room ? last : { rows: [], high: 0 };
    if (block !== last) blocks.push(block);
    for (const line of lines) {
      const drawn = line.length > 132;
      const step = drawn ? 1 : PITCH;
      if (block.high + step > room) blocks.push(block = { rows: [], high: 0 });
      if (line.trim()) block.rows.push(drawn ? { y: block.high, dots: dotsOf(line) } : { y: block.high, text: line.trimEnd() });
      block.high += step;
    }
    goesOn = lines.length >= FULL && lines.every((line) => line.length <= 132);
  }
  return blocks;
}

/** The words of a page, for whoever cannot see it; a page of a picture has none worth reading out. */
export function wordsOf({ rows }: Block): string {
  return rows.map(({ text }) => text?.trim().replace(/\s+/g, ' ') ?? '')
    .filter((line) => (line.match(/[A-Za-z]/g)?.length ?? 0) > line.length / 3).join('. ');
}

function drawBlock(pen: CanvasRenderingContext2D, { rows }: Block, scale: number, x: number, y: number, bold = 0) {
  pen.fillStyle = '#25232b';
  [pen.strokeStyle, pen.lineWidth] = [pen.fillStyle, bold];
  pen.textBaseline = 'top';
  pen.font = FONT;
  const wide = CELL / pen.measureText('M').width;
  for (const row of rows) {
    if (row.text) {
      pen.setTransform(scale * wide, 0, 0, scale, x * scale, (y + row.y) * scale);
      pen.fillText(row.text, 0, 1);
      if (bold) pen.strokeText(row.text, 0, 1);
    }
    pen.setTransform(scale, 0, 0, scale, x * scale, (y + row.y) * scale);
    for (const [from, long] of row.dots ?? []) pen.fillRect(from, 0, long, 1.15);
  }
}

function paper(wide: number, high: number) {
  const canvas = document.createElement('canvas');
  Object.assign(canvas, { width: wide, height: high });
  const pen = canvas.getContext('2d')!;
  pen.fillStyle = '#f7f4ea';
  pen.fillRect(0, 0, wide, high);
  return pen;
}

/** One sheet to hold, so many pixels wide. */
export function drawSheet(block: Block, pixels: number): HTMLCanvasElement {
  const scale = pixels / SHEET[0];
  const pen = paper(pixels, Math.round(SHEET[1] * scale));
  drawBlock(pen, block, scale, EDGE, TOP);
  return pen.canvas;
}

/** Everything one below the other as it comes out of the printer, after `before` dots of the paper that was out already. */
export function drawRoll(blocks: Block[], pixels: number, before: number, old: CanvasImageSource | null): HTMLCanvasElement {
  const scale = pixels / ROLL;
  const long = blocks.reduce((sum, { high }) => sum + high + TOP, before);
  const pen = paper(pixels, Math.round(long * scale));
  if (old) pen.drawImage(old, 0, 0, pixels, Math.round(before * scale));
  let y = before + TOP / 2;
  for (const block of blocks) {
    // Seen from where one stands thin strokes would be gone.
    drawBlock(pen, block, scale, (ROLL - LINE) / 2, y, 1.3);
    y += block.high + TOP;
  }
  return pen.canvas;
}
