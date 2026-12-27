// What a machine sent its printer, as pages: lines of text, form feeds, rows of dots for the drawing
// on the CRAY's banner, and whole pages as pictures. All lengths are those of forms.ts.
import { drawForm, STEP, type Form } from './forms';

/** Six lines to the inch. */
export const PITCH = 100 / 6;
/** So many lines are a full page, give or take a blank one: the CRAY's system feeds the form after 50. */
const FULL = 48;
const TOP = 50;
/** A character is 13 high in a cell of 8 on the Gould, and as much larger as its cell is. */
const FONT = 'Menlo, Consolas, "DejaVu Sans Mono", "Liberation Mono", "Courier New", monospace';

interface Row { y: number; text?: string; /** Where each black stretch begins, and how long it is. */ dots?: [number, number][] }
export interface Block { rows: Row[]; high: number; picture?: ImageBitmap }

/** A sheet to hold, in the proportions of the hall's: cut from the paper, or two folded forms with
 *  the fold between them, which are almost as high for their width. */
export const sheetOf = ({ roll, page }: Form): [number, number] => (
  page ? [Math.round(2 * page / Math.SQRT2), 2 * page] : [roll + 20, Math.round((roll + 20) * Math.SQRT2)]);
/** Forms of one printout that can be looked at: a job may print thousands. */
const MOST_FORMS = 80;

function dotsOf(line: string, most: number): [number, number][] {
  return [...line.slice(0, most).matchAll(/\S+/g)].map((run) => [run.index ?? 0, run[0].length]);
}

/** Pages on folded forms, two in a block. The first line is half an inch under the fold; a page with more
 *  lines than its form has goes on over the fold, as the printer would. */
function formsOf(text: string, form: Form, high: number): Block[] {
  const blocks: Block[] = [];
  let used = 0;
  for (const page of text.replace(/\r/g, '').split('\f')) {
    const lines = page.trimEnd().split('\n');
    if (!page.trim()) continue;
    const begins = used;
    for (const [i, line] of lines.entries()) {
      const at = TOP + i * PITCH;
      const on = begins + Math.floor((at + 1) / high);
      if (on >= MOST_FORMS) return blocks;
      const half = on % 2;
      if (on >= used) {
        if (!half) blocks.push({ rows: [], high: 0 });
        blocks[blocks.length - 1].high = (half + 1) * high;
        used = on + 1;
      }
      if (line.trim()) blocks[blocks.length - 1].rows.push({ y: half * high + at - (on - begins) * high, text: line.trimEnd().slice(0, form.columns) });
    }
  }
  return blocks;
}

/** The pages with something on them, from the top of the paper down. A page the system filled goes on
 *  in the next one, as the picture of a job does that is longer than 50 lines: on a roll that is one piece. */
export function blocksOf(text: string, form: Form): Block[] {
  if (form.page) return formsOf(text, form, form.page);
  const blocks: Block[] = [];
  const room = sheetOf(form)[1] - 2 * TOP;
  const isDrawn = (line: string) => form.raster !== undefined && line.length > form.columns;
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
      const drawn = isDrawn(line);
      const step = drawn ? 1 : PITCH;
      if (block.high + step > room) blocks.push(block = { rows: [], high: 0 });
      if (line.trim()) block.rows.push(drawn ? { y: block.high, dots: dotsOf(line, form.line) } : { y: block.high, text: line.trimEnd().slice(0, form.columns) });
      block.high += step;
    }
    goesOn = lines.length >= FULL && !lines.some(isDrawn);
  }
  return blocks;
}

/** Pages that came as pictures, each as wide as the paper. */
export const blocksFrom = (pictures: ImageBitmap[], { roll }: Form): Block[] => (
  pictures.map((picture) => ({ rows: [], high: (roll * picture.height) / picture.width, picture })));

/** How many rows of a picture there are down to the last with ink in it: `dots` has one byte of four that tells. */
export function inkedRows(dots: Uint8ClampedArray, wide: number): number {
  for (let i = dots.length - 4; i >= 0; i -= 4) if (dots[i] < 200) return Math.floor(i / 4 / wide) + 1;
  return 0;
}

/** The page as far as it is printed, and `clear` more. The rest of its form is still in the printer: fed out too, it
 *  would push a few lines at the top of the page out of sight, and the paper that one sees would be blank. */
export function asFarAsPrinted(block: Block, form: Form, clear: number): Block {
  const { picture, high } = block;
  if (!picture) return block;
  const { width, height } = picture;
  const pen = penFor(width, height);
  pen.fillStyle = '#fff';
  pen.fillRect(0, 0, width, height);
  pen.drawImage(picture, 0, 0);
  const inked = inkedRows(pen.getImageData(0, 0, width, height).data, width);
  return inked ? { ...block, high: (inked / height) * high + clear - between(form) / 2 } : block;
}

/** The words of a page, for whoever cannot see it; a page of a picture has none worth reading out. */
export function wordsOf({ rows }: Block): string {
  return rows.map(({ text }) => text?.trim().replace(/\s+/g, ' ') ?? '')
    // Nor has a line of a job's name in letters a hand high, or a row of dots.
    .filter((line) => (line.match(/\p{L}/gu)?.length ?? 0) > line.length / 3 && !/(\S)\1{5}|^(\S)\2( \2\2)*$/.test(line)).join('. ');
}

/** Everything of a block at a place on the paper, on a pen whose unit is that of forms.ts. */
export function drawBlock(pen: CanvasRenderingContext2D, { rows, high, picture }: Block, form: Form, x: number, y: number, bold = 0) {
  pen.save();
  // Paper shows through what is white in a picture.
  pen.globalCompositeOperation = 'multiply';
  if (picture) {
    // What is below the block of it is blank, and may be another's place.
    const whole = (form.roll * picture.height) / picture.width;
    const rows = Math.min(picture.height, (high / whole) * picture.height);
    pen.drawImage(picture, 0, 0, picture.width, rows, x - (form.roll - form.line) / 2, y, form.roll, (rows / picture.height) * whole);
  }
  pen.fillStyle = form.ink;
  [pen.strokeStyle, pen.lineWidth] = [pen.fillStyle, bold];
  pen.textBaseline = 'top';
  const cell = form.line / form.columns;
  pen.font = `${(13 * cell) / 8}px ${FONT}`;
  const wide = cell / pen.measureText('M').width;
  for (const row of rows) {
    if (row.text) {
      pen.save();
      pen.translate(x, y + row.y);
      pen.scale(wide, 1);
      pen.fillText(row.text, 0, 1);
      if (bold) pen.strokeText(row.text, 0, 1);
      pen.restore();
    }
    for (const [from, long] of row.dots ?? []) pen.fillRect(x + from, y + row.y, long, 1.15);
  }
  pen.restore();
}

/** A pen for paper so many pixels wide and high. The graphics card would take over half a second for the outlined
 *  letters of a long printout, and the hall stands still meanwhile; the processor draws them in a few milliseconds. */
export function penFor(width: number, height: number) {
  return Object.assign(document.createElement('canvas'), { width, height }).getContext('2d', { willReadFrequently: true })!;
}

/** What is left blank between two blocks: the rows of folded forms have it in their places. */
const between = ({ page }: Form) => (page ? 0 : TOP);

/** One sheet to hold, so many pixels wide. */
export function drawSheet(block: Block, form: Form, pixels: number): HTMLCanvasElement {
  const [wide, high] = sheetOf(form);
  const scale = pixels / wide;
  const pen = penFor(pixels, Math.round(high * scale));
  pen.fillStyle = form.paper;
  pen.fillRect(0, 0, pen.canvas.width, pen.canvas.height);
  pen.scale(scale, scale);
  pen.translate((wide - form.roll) / 2, 0);
  drawForm(pen, form, 0, high);
  drawBlock(pen, block, form, (form.roll - form.line) / 2, block.picture ? Math.max(0, (high - block.high) / 2) : between(form));
  return pen.canvas;
}

const heightOf = (blocks: Block[], form: Form) => blocks.reduce((sum, { high }) => sum + high + between(form), 0);

/** How much paper the blocks take, one below the other: always from hole to hole. */
export const lengthOf = (blocks: Block[], form: Form) => Math.ceil(heightOf(blocks, form) / (2 * STEP)) * 2 * STEP;

/** Where on that the first begins. What is over goes under text; pictures end where they were told to. */
export const leadOf = (blocks: Block[], form: Form) => (
  between(form) / 2 + (blocks[blocks.length - 1]?.picture ? lengthOf(blocks, form) - heightOf(blocks, form) : 0));

/** Everything one below the other as it comes out of the printer, after `before` of the paper that was out
 *  already, or above it where the paper comes out `down`. */
export function drawRoll(blocks: Block[], form: Form, pixels: number, before: number, old: CanvasImageSource | null, down = false): HTMLCanvasElement {
  const scale = pixels / form.roll;
  const fresh = lengthOf(blocks, form);
  const long = before + fresh;
  const [first, was] = down ? [0, fresh] : [before, 0];
  const pen = penFor(pixels, Math.round(long * scale));
  pen.scale(scale, scale);
  if (old) pen.drawImage(old, 0, was, form.roll, before);
  else drawForm(pen, form, was, was + before, down ? 0 : before);
  drawForm(pen, form, first, first + fresh);
  let y = first + leadOf(blocks, form);
  for (const block of blocks) {
    // Seen from where one stands thin strokes would be gone.
    drawBlock(pen, block, form, (form.roll - form.line) / 2, y, 1.3);
    y += block.high + between(form);
  }
  return pen.canvas;
}
