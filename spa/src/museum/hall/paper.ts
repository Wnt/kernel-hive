// What is printed on the cards beside the machines and on the boards at the
// rooms' entrances: the exhibition's own words, drawn on a canvas.
import { CanvasTexture, SRGBColorSpace } from 'three';

export interface Label { name: string; machine?: string; year: number | string; blurb: string }

const INK = '#251b19';
const SOFT = '#5f524c';
const PAPER = '#fffdf8';
const font = (weight: number, size: number) => `${weight} ${size}px Inter, "Helvetica Neue", Arial, sans-serif`;

export const fontsReady = () => Promise.all([500, 700].map((weight) => document.fonts.load(font(weight, 40))))
  .catch(() => []); // the fallback font will do

function sheet(width: number, height: number) {
  const canvas = document.createElement('canvas');
  Object.assign(canvas, { width, height });
  const pen = canvas.getContext('2d')!;
  pen.fillStyle = PAPER;
  pen.fillRect(0, 0, width, height);
  pen.textBaseline = 'alphabetic';
  return pen;
}

function printed(pen: CanvasRenderingContext2D) {
  const made = new CanvasTexture(pen.canvas);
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

function write(pen: CanvasRenderingContext2D, text: string, at: {
  x: number; y: number; width: number; most: number; weight: number; size: number; color: string; leading?: number;
}) {
  pen.font = font(at.weight, at.size);
  pen.fillStyle = at.color;
  const step = at.size * (at.leading ?? 1.2);
  const lines = wrap((part) => pen.measureText(part).width, text, at.width, at.most);
  lines.forEach((line, i) => pen.fillText(line, at.x, at.y + at.size * 0.78 + i * step));
  return at.y + lines.length * step;
}

/** The card beside a machine, the shape of an A5 sheet. */
export function drawCard({ name, machine, year, blurb }: Label, color: string, picture: CanvasImageSource | null) {
  const [w, h, edge] = [560, 794, 40];
  const pen = sheet(w, h);
  const width = w - edge * 2;
  let y = 24;
  pen.fillStyle = color;
  pen.fillRect(0, 0, w, 14);
  if (picture) {
    const { width: pw, height: ph } = picture as ImageBitmap;
    const tall = Math.min(300, (w * ph) / pw);
    const cut = (tall * pw) / w; // the top of a tall picture
    pen.drawImage(picture, 0, 0, pw, cut, 0, 14, w, tall);
    y = 14 + tall + 26;
  }
  y = write(pen, String(year), { x: edge, y, width, most: 1, weight: 700, size: 40, color });
  y = write(pen, name, { x: edge, y: y + 2, width, most: 3, weight: 700, size: 46, color: INK, leading: 1.12 });
  if (machine && machine !== name) {
    y = write(pen, machine, { x: edge, y: y + 6, width, most: 2, weight: 500, size: 27, color: SOFT });
  }
  const foot = h - 62;
  write(pen, blurb, { x: edge, y: y + 14, width, most: Math.max(1, Math.floor((foot - y - 24) / 34)), weight: 500, size: 26, color: INK, leading: 1.3 });
  pen.fillStyle = color;
  pen.fillRect(0, foot, w, h - foot);
  write(pen, 'Open to read more', { x: edge, y: foot + 18, width, most: 1, weight: 700, size: 27, color: '#fff' });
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
  const foot = h - 92;
  const step = Math.min(58, (foot - 250) / machines.length);
  const size = Math.min(32, step * 0.66);
  machines.forEach(({ name, year }, i) => {
    const y = 250 + i * step;
    write(pen, String(year), { x: edge, y, width: 90, most: 1, weight: 700, size, color });
    write(pen, name, { x: edge + 96, y, width: width - 96, most: 1, weight: 500, size, color: INK });
  });
  pen.fillStyle = color;
  pen.fillRect(0, foot, w, h - foot);
  write(pen, 'Open the list with pictures', { x: edge, y: foot + 30, width, most: 1, weight: 700, size: 34, color: '#fff' });
  return printed(pen);
}
