// The words of a paper guide with what the hand does set apart: `what one types`, and {what one presses or
// clicks}. docs/lab/PAPER-GUIDES.md says when.
import { INK, font } from './paper';

type Kind = 'word' | 'typed' | 'pressed';
interface Run { kind: Kind; text: string }
interface Piece extends Run { x: number; wide: number }

const MARKS = /`([^`]+)`|\{([^{}]+)\}/g;
export const KEYS = '#e7ddc9';
export const mono = (size: number) => `600 ${size}px ui-monospace, Menlo, Consolas, "DejaVu Sans Mono", monospace`;
/** A marked word against the others, and the ground on either side of it. */
const [SMALLER, PAD] = [0.92, 0.2];

/** The same words without the marks, for those who hear them. */
export const plain = (text: string) => text.replace(MARKS, (_, typed?: string, pressed?: string) => typed ?? pressed ?? '');

export function runsOf(text: string): Run[] {
  const runs: Run[] = [];
  let end = 0;
  for (const found of text.matchAll(MARKS)) {
    if (found.index > end) runs.push({ kind: 'word', text: text.slice(end, found.index) });
    runs.push(found[1] ? { kind: 'typed', text: found[1] } : { kind: 'pressed', text: found[2] });
    end = found.index + found[0].length;
  }
  return end < text.length ? [...runs, { kind: 'word', text: text.slice(end) }] : runs;
}

export function box(pen: CanvasRenderingContext2D, x: number, y: number, wide: number, high: number, color: string) {
  pen.fillStyle = color;
  pen.beginPath();
  pen.roundRect(x, y, wide, high, 9);
  pen.fill();
}

/** What stands between two places where a line may end. Marked words stay together, but not those longer than a line. */
function* lumps(runs: Run[], wide: (run: Run) => number, width: number): Generator<Run[]> {
  let lump: Run[] = [];
  for (const run of runs) {
    const parts = run.kind === 'word' || wide(run) > width ? run.text.split(/\s+/) : [run.text];
    for (const [i, text] of parts.entries()) {
      if (i && lump.length) { yield lump; lump = []; }
      if (text) lump.push({ kind: run.kind, text });
    }
  }
  if (lump.length) yield lump;
}

/** Writes words with marks from `y` down, and says where they end. */
export function writeMarked(pen: CanvasRenderingContext2D, text: string, at: {
  x: number; y: number; width: number; weight: number; size: number; color: string; leading: number;
}) {
  const { size } = at;
  const fonts = { word: font(at.weight, size), typed: mono(size * SMALLER), pressed: font(700, size * SMALLER) };
  const wide = ({ kind, text: words }: Run) => {
    pen.font = fonts[kind];
    return pen.measureText(words).width + (kind === 'word' ? 0 : size * PAD * 2);
  };
  const space = wide({ kind: 'word', text: ' ' });
  const lines: Piece[][] = [[]];
  let x = 0;
  for (const lump of lumps(runsOf(text), wide, at.width)) {
    const widths = lump.map(wide);
    const whole = widths.reduce((sum, one) => sum + one, 0);
    if (x && x + space + whole > at.width) { lines.push([]); x = 0; }
    else if (x) x += space;
    lump.forEach((run, i) => {
      lines[lines.length - 1].push({ ...run, x: at.x + x, wide: widths[i] });
      x += widths[i];
    });
  }
  const step = size * at.leading;
  lines.forEach((line, i) => {
    const foot = at.y + size * 0.78 + i * step;
    for (const piece of line) {
      const marked = piece.kind !== 'word';
      if (marked) box(pen, piece.x, foot - size * 0.92, piece.wide, size * 1.2, KEYS);
      pen.font = fonts[piece.kind];
      pen.fillStyle = marked ? INK : at.color;
      pen.fillText(piece.text, piece.x + (marked ? size * PAD : 0), foot);
    }
  });
  return at.y + lines.length * step;
}
