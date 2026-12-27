// The pages of the paper guides that lie beside machines with nothing but a
// prompt, or with a desktop unlike today's. A guide is ../manuals/<station>.json.
import { INK, SOFT, font, sheet, write } from './paper';

/** One piece of a page; `task` heads a second thing on it, `done` is how one knows that it worked, `type` is
 *  what one types in, `keys` a key and what it does. docs/lab/PAPER-GUIDES.md says how to write them. */
type Block = { p: string } | { task: string } | { steps: string[] } | { done: string } | { type: string[] }
  | { keys: [key: string, does: string][] } | { note: string };
/** A page with `line` tells of telephoning, which the copy of a machine that a stranger uses cannot do. */
interface ManualPage { heading: string; line?: boolean; blocks: Block[] }
export interface Manual { title: string; subtitle: string; pages: ManualPage[] }

const [WIDE, HIGH, EDGE] = [1000, 1414, 76];
const FOOT = HIGH - 64;
const SIZES = [42, 40, 38, 36, 34, 32, 30, 28, 26, 24, 22];
const KEYS = '#ece5d8';
const mono = (size: number) => `600 ${size}px ui-monospace, Menlo, Consolas, "DejaVu Sans Mono", monospace`;

/** A guide as one reads it who has a telephone line, or none. */
export const forLine = (manual: Manual, line: boolean): Manual => (
  line ? manual : { ...manual, pages: manual.pages.filter((page) => !page.line) });

/** A page in plain words, for those who hear it. */
export const wordsOf = ({ title }: Manual, { heading, blocks }: ManualPage) => [title, heading, ...blocks.flatMap((block) => {
  if ('p' in block) return [block.p];
  if ('note' in block) return [block.note];
  if ('task' in block) return [block.task];
  if ('done' in block) return [block.done];
  if ('steps' in block) return block.steps;
  return 'type' in block ? block.type : block.keys.map(([key, does]) => `${key}: ${does}`);
})].join('\n');

function box(pen: CanvasRenderingContext2D, x: number, y: number, wide: number, high: number, color: string) {
  pen.fillStyle = color;
  pen.beginPath();
  pen.roundRect(x, y, wide, high, 9);
  pen.fill();
}

/** The number of a list's first step: a list goes on where only lines to type have come between. */
export function firstStep(blocks: Block[], at: number): number {
  const [list, typed] = [blocks[at - 2], blocks[at - 1]];
  return list && typed && 'steps' in list && 'type' in typed ? firstStep(blocks, at - 2) + list.steps.length : 1;
}

/** Writes a block from `y` down and says where it ends. */
function put(pen: CanvasRenderingContext2D, block: Block, y: number, size: number, color: string, first: number): number {
  const width = WIDE - EDGE * 2;
  const text = (words: string, x: number, top: number, wide: number, ink = INK, weight = 500, by = 1) => (
    write(pen, words, { x, y: top, width: wide, most: 99, weight, size: size * by, color: ink, leading: 1.36 }));
  if ('p' in block) return text(block.p, EDGE, y, width);
  if ('task' in block) return text(block.task, EDGE, y + size * 0.3, width, INK, 700, 1.15) - size * 0.2;
  if ('done' in block) {
    pen.beginPath();
    pen.moveTo(EDGE + size * 0.08, y + size * 0.5);
    pen.lineTo(EDGE + size * 0.36, y + size * 0.78);
    pen.lineTo(EDGE + size * 0.88, y + size * 0.12);
    Object.assign(pen, { strokeStyle: color, lineWidth: size * 0.15, lineCap: 'round', lineJoin: 'round' });
    pen.stroke();
    return text(block.done, EDGE + size * 1.5, y, width - size * 1.5);
  }
  if ('note' in block) {
    const end = text(block.note, EDGE + 26, y, width - 26, SOFT);
    pen.fillStyle = color;
    pen.fillRect(EDGE, y - 4, 6, end - y);
    return end;
  }
  if ('steps' in block) {
    return block.steps.reduce((top, step, i) => {
      text(`${first + i}`, EDGE, top, size * 2, color, 700);
      return text(step, EDGE + size * 1.5, top, width - size * 1.5) + size * 0.3;
    }, y);
  }
  if ('type' in block) {
    // Lines to type are never broken: a long one is set smaller.
    pen.font = mono(size);
    const small = Math.min(size, Math.floor((size * (width - 48)) / Math.max(...block.type.map((line) => pen.measureText(line).width))));
    const high = small * 1.45;
    box(pen, EDGE, y, width, block.type.length * high + 32, KEYS);
    pen.font = mono(small);
    pen.fillStyle = INK;
    block.type.forEach((line, i) => pen.fillText(line, EDGE + 24, y + 16 + high * i + small));
    return y + block.type.length * high + 32;
  }
  pen.font = font(700, size * 0.9);
  const wide = Math.max(...block.keys.map(([key]) => pen.measureText(key).width)) + 30;
  return block.keys.reduce((top, [key, does]) => {
    pen.font = font(700, size * 0.9);
    box(pen, EDGE, top - size * 0.16, pen.measureText(key).width + 30, size * 1.3, KEYS);
    pen.fillStyle = INK;
    pen.fillText(key, EDGE + 15, top + size * 0.8);
    return text(does, EDGE + wide + 22, top, width - wide - 22) + size * 0.24;
  }, y);
}

/** Draws page `at` of a guide, so many pixels wide: as large as its words have room for. */
export function drawManual(manual: Manual, at: number, color: string, pixels: number): HTMLCanvasElement {
  const { title, subtitle, pages } = manual;
  const { heading, blocks } = pages[at];
  const pen = sheet(pixels, Math.round((pixels * HIGH) / WIDE));
  pen.scale(pixels / WIDE, pixels / WIDE);
  const width = WIDE - EDGE * 2;
  pen.fillStyle = color;
  pen.fillRect(0, 0, WIDE, 22);
  let y = 66;
  if (at) y = write(pen, title, { x: EDGE, y, width: width - 120, most: 1, weight: 700, size: 28, color: SOFT });
  else {
    const large = [84, 72, 60].find((one) => {
      pen.font = font(700, one);
      return pen.measureText(title).width <= width;
    }) ?? 50;
    y = write(pen, title, { x: EDGE, y, width, most: 2, weight: 700, size: large, color, leading: 1.1 });
    y = write(pen, subtitle, { x: EDGE, y: y + 8, width, most: 2, weight: 500, size: 32, color: SOFT });
  }
  y = write(pen, heading, { x: EDGE, y: y + 40, width, most: 2, weight: 700, size: 50, color: INK }) + 22;
  const flow = (size: number) => blocks.reduce((top, block, i) => put(pen, block, top, size, color, firstStep(blocks, i)) + size * 0.8, y);
  // Measured with ink that is not seen.
  pen.globalAlpha = 0;
  const size = SIZES.find((one) => flow(one) - one * 0.8 <= FOOT - 40) ?? 20;
  pen.globalAlpha = 1;
  flow(size);
  pen.font = font(700, 24);
  pen.fillStyle = SOFT;
  const number = `${at + 1} / ${pages.length}`;
  pen.fillText(number, WIDE - EDGE - pen.measureText(number).width, FOOT + 16);
  return pen.canvas;
}

