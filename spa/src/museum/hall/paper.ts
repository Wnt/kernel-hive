// What is printed on the cards beside the machines and on the boards at the
// rooms' entrances: the exhibition's own words, drawn on a canvas.
import { CanvasTexture, SRGBColorSpace } from 'three';
import { onceDrawn } from './lean';

export interface Label { name: string; machine?: string; year: number | string; sorted?: number; blurb?: string }

export const INK = '#251b19';
export const SOFT = '#5f524c';
const PAPER = '#fffdf8';
export const font = (weight: number, size: number) => `${weight} ${size}px Inter, "Helvetica Neue", Arial, sans-serif`;

export const fontsReady = () => Promise.all([500, 700].map((weight) => document.fonts.load(font(weight, 40))))
  .catch(() => []); // the fallback font will do

export function sheet(width: number, height: number) {
  const canvas = document.createElement('canvas');
  Object.assign(canvas, { width, height });
  const pen = canvas.getContext('2d')!;
  pen.fillStyle = PAPER;
  pen.fillRect(0, 0, width, height);
  pen.textBaseline = 'alphabetic';
  return pen;
}

function printed(pen: CanvasRenderingContext2D) {
  const made = onceDrawn(new CanvasTexture(pen.canvas));
  made.colorSpace = SRGBColorSpace;
  made.flipY = false; // the cards' uvs start at the top left
  made.anisotropy = 16;
  return made;
}

/** Breaks a text into lines of a width; what does not fit in `most` lines ends in an ellipsis. */
export function wrap(measure: (text: string) => number, text: string, width: number, most: number): string[] {
  const lines: string[] = [];
  let line = '';
  for (const word of text.split(/\s+/)) {
    const longer = line ? `${line} ${word}` : word;
    if (!line || measure(longer) <= width) { line = longer; continue; }
    if (lines.length === most - 1) {
      while (line.includes(' ') && measure(`${line}…`) > width) line = line.slice(0, line.lastIndexOf(' '));
      return [...lines, `${line.replace(/[\s,;:.–—-]+$/, '')}…`];
    }
    lines.push(line);
    line = word;
  }
  return line ? [...lines, line] : lines;
}

export function write(pen: CanvasRenderingContext2D, text: string, at: {
  x: number; y: number; width: number; most: number; weight: number; size: number; color: string; leading?: number;
}) {
  pen.font = font(at.weight, at.size);
  pen.fillStyle = at.color;
  const step = at.size * (at.leading ?? 1.2);
  const lines = wrap((part) => pen.measureText(part).width, text, at.width, at.most);
  lines.forEach((line, i) => pen.fillText(line, at.x, at.y + at.size * 0.78 + i * step));
  return at.y + lines.length * step;
}

const LONGEST = 155;

/** The part of a catalogue note that a card has room for: all of a short one, else its first sentence, or
 *  what that says before its dash or colon. Nothing when that is too long as well. */
export function inShort(blurb: string): string {
  if (blurb.length <= LONGEST) return blurb;
  const [sentence] = blurb.split(/(?<=[.!?])\s+(?=[\p{Lu}\d“"])/u);
  const before = [' — ', ': ', '; '].map((mark) => `${sentence.split(mark)[0].replace(/[\s,;:.]+$/, '')}.`);
  const short = [sentence, ...before].find((text) => text.length <= LONGEST) ?? '';
  // "(build 327. The …" was no end of a sentence.
  return short.split('(').length === short.split(')').length ? short : '';
}

const CARD = { w: 480, h: 681, edge: 34 };
const ROW = [0, 104, 84, 72, 62];
const ROW_GAP = 10;

/** The buttons at a card's foot, one for each thing that comes apart: pixels of the drawing. */
export function cardButtons(count: number) {
  const row = ROW[Math.min(count, ROW.length - 1)];
  return Array.from({ length: count }, (_, i) => {
    const bottom = CARD.h - 24 - (count - 1 - i) * row;
    return { left: 24, right: CARD.w - 24, top: bottom - row + ROW_GAP, bottom };
  });
}

/** The same as shares of the card's width and height, the way its face is laid out. */
export const cardButtonShares = (count: number) => cardButtons(count).map(({ left, right, top, bottom }) => (
  { left: left / CARD.w, right: right / CARD.w, top: top / CARD.h, bottom: bottom / CARD.h }));

/** Draws the buttons and says where the room above them ends. */
function drawButtons(pen: CanvasRenderingContext2D, units: string[], color: string) {
  const { h, edge } = CARD;
  const buttons = cardButtons(units.length);
  if (!buttons.length) return h - edge;
  const alone = units.length === 1;
  buttons.forEach(({ left, right, top, bottom }, i) => {
    const text = alone ? 'Take it apart' : units[i];
    pen.fillStyle = color;
    pen.beginPath();
    pen.roundRect(left, top, right - left, bottom - top, 14);
    pen.fill();
    pen.fillStyle = '#fff';
    const size = [46, 38, 34, 30, 26].find((one) => {
      pen.font = font(700, one);
      return one < (bottom - top) * 0.62 && pen.measureText(text).width <= right - left - 28;
    }) ?? 22;
    pen.font = font(700, size);
    pen.fillText(text, (left + right - pen.measureText(text).width) / 2, (top + bottom) / 2 + size * 0.35);
  });
  const { top } = buttons[0];
  if (alone) return top - 20;
  write(pen, 'Take apart', { x: edge, y: top - 40, width: 400, most: 1, weight: 700, size: 28, color: SOFT });
  return top - 56;
}

/** The card beside a machine, the shape of an A5 sheet: the year, the name, a few
 *  words and a button for each of its units that comes apart. The rest is on the
 *  page it opens. */
export function drawCard({ name, machine, year, blurb = '' }: Label, color: string, units: string[] = []) {
  const { w, h, edge } = CARD;
  const pen = sheet(w, h);
  const width = w - edge * 2;
  const foot = drawButtons(pen, units, color);
  pen.fillStyle = color;
  pen.fillRect(0, 0, w, 16);
  const measure = (part: string) => pen.measureText(part).width;
  let y = write(pen, String(year), { x: edge, y: 48, width, most: 1, weight: 700, size: 72, color, leading: 1.1 });
  // A long name is set smaller sooner than cut.
  const size = [68, 58, 48, 40].find((one) => {
    pen.font = font(700, one);
    return name.split(/\s+/).every((word) => measure(word) <= width) && wrap(measure, name, width, 9).length <= 3;
  }) ?? 34;
  y = write(pen, name, { x: edge, y: y + 8, width, most: 4, weight: 700, size, color: INK, leading: 1.08 });
  if (machine && machine.toLowerCase() !== name.toLowerCase()) {
    y = write(pen, machine, { x: edge, y: y + 10, width, most: 2, weight: 500, size: 32, color: SOFT });
  }
  const words = inShort(blurb);
  const small = words && [36, 33, 30, 27, 24].find((one) => {
    pen.font = font(500, one);
    return wrap(measure, words, width, 99).length * one * 1.3 <= foot - y - 26;
  });
  if (small) write(pen, words, { x: edge, y: y + 26, width, most: 99, weight: 500, size: small, color: INK, leading: 1.3 });
  return printed(pen);
}

/** The board at a room's entrance: the era and everything in the room. */
export function drawBoard(label: string, color: string, machines: Label[]) {
  const [w, h, edge] = [640, 1400, 44];
  const pen = sheet(w, h);
  pen.fillStyle = color;
  pen.fillRect(0, 0, w, 220);
  const width = w - edge * 2;
  write(pen, label, { x: edge, y: 50, width, most: 1, weight: 700, size: 88, color: '#fff' });
  write(pen, `${machines.length} machines in this room`, { x: edge, y: 158, width, most: 1, weight: 500, size: 32, color: '#fff' });
  const foot = h - 36;
  const step = Math.min(58, (foot - 250) / machines.length);
  const size = Math.min(32, step * 0.66);
  machines.forEach(({ name, year }, i) => {
    const y = 250 + i * step;
    write(pen, String(year), { x: edge, y, width: 90, most: 1, weight: 700, size, color });
    write(pen, name, { x: edge + 96, y, width: width - 96, most: 1, weight: 500, size, color: INK });
  });
  return printed(pen);
}

/** The sign on the table of a printer that came beside a machine. All of it is one button. */
export function drawSign(from: string, color: string) {
  const [w, h, edge] = [640, 440, 34];
  const pen = sheet(w, h);
  const width = w - edge * 2;
  pen.fillStyle = color;
  pen.fillRect(0, 0, w, 14);
  write(pen, 'Printed from', { x: edge, y: 44, width, most: 1, weight: 500, size: 40, color: SOFT });
  const size = [66, 56, 46].find((one) => {
    pen.font = font(700, one);
    return pen.measureText(from).width <= width;
  }) ?? 40;
  write(pen, from, { x: edge, y: 100, width, most: 2, weight: 700, size, color: INK, leading: 1.08 });
  pen.fillStyle = color;
  pen.beginPath();
  pen.roundRect(24, h - 160, w - 48, 136, 16);
  pen.fill();
  pen.fillStyle = '#fff';
  pen.font = font(700, 62);
  const words = 'Take it away';
  pen.fillText(words, (w - pen.measureText(words).width) / 2, h - 92 + 62 * 0.35);
  return printed(pen);
}
