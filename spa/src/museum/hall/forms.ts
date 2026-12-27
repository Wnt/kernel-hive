// The papers the museum's machines print on. All lengths are hundredths of an inch, the dots
// of the first printer here, the CRAY's Gould 5000.

export interface Form {
  /** How wide a line can be, how many characters that is, and how wide the paper. */
  line: number;
  columns: number;
  roll: number;
  /** A line longer than `columns` is a row of dots. */
  raster?: true;
  /** Pin holes along both edges. */
  holes?: true;
  /** The colour of the bars that lead the eye, half an inch high, or of thin rules so far apart. */
  bars?: string;
  rules?: string;
  /** A form is so long, and folded there: a page begins on a form of its own. */
  page?: number;
  paper: string;
  ink: string;
}

const [PAPER, INK] = ['#f7f4ea', '#25232b'];
/** Half an inch: from hole to hole, and the height of a bar. */
export const STEP = 50;

/** A roll without holes, for 1,056 dots. */
export const ROLL: Form = { line: 1056, columns: 132, roll: 1100, raster: true, paper: PAPER, ink: INK };
/** 14 7/8 inches, 132 characters at ten to the inch. */
export const WIDE_RULED: Form = { line: 1320, columns: 132, roll: 1487.5, holes: true, rules: '#c4cece', paper: '#e8e6da', ink: '#1c1926' };
export const WIDE_BARS: Form = { line: 1320, columns: 132, roll: 1487.5, holes: true, bars: '#dde9e1', paper: '#eeeee8', ink: '#1e1e26' };
/** Fan-fold of a line printer: 14 7/8 by 11 inches, 66 lines. */
export const FANFOLD: Form = { line: 1320, columns: 132, roll: 1487.5, holes: true, bars: '#cfe3d3', page: 1100, paper: '#f3f2ea', ink: '#33333c' };
/** What a drum printer of the BESM-6 took: 420 mm, 128 characters, forms of 12 inches. */
export const FANFOLD_128: Form = { line: 1280, columns: 128, roll: 1653.5, holes: true, page: 1200, paper: '#efe9d6', ink: '#2c2a30' };
/** A sheet of 210 mm in a typewriter. */
export const A4_WIDE: Form = { line: 750, columns: 75, roll: 827, paper: '#f3efe2', ink: '#27242c' };
/** 9 1/2 inches with the holes, 80 characters at ten to the inch. */
export const NARROW: Form = { line: 800, columns: 80, roll: 950, holes: true, paper: PAPER, ink: INK };
/** A Letter sheet for a laser printer. */
export const LETTER: Form = { line: 750, columns: 75, roll: 850, paper: '#f6f5f1', ink: '#201f22' };

/** Lays blank paper from one height to another. Holes and bars go by `STEP` from `from` + `phase` on,
 *  and so do the folds. */
export function drawForm(pen: CanvasRenderingContext2D, form: Form, from: number, to: number, phase = 0) {
  pen.save();
  pen.beginPath();
  pen.rect(0, from, form.roll, to - from);
  pen.clip();
  pen.fillStyle = form.paper;
  pen.fillRect(0, from, form.roll, to - from);
  const edge = (form.roll - form.line) / 2;
  const first = from + (phase % (2 * STEP)) - 2 * STEP;
  for (let i = 0, y = first; y < to; i += 1, y += STEP) {
    if (form.bars && i % 2) {
      pen.fillStyle = form.bars;
      pen.fillRect(edge - 20, y, form.line + 40, STEP);
    }
    if (form.rules) {
      pen.fillStyle = form.rules;
      pen.fillRect(edge - 20, y, form.line + 40, 1.2);
    }
    if (!form.holes) continue;
    pen.fillStyle = '#6f6c62';
    for (const x of [25, form.roll - 25]) {
      pen.beginPath();
      pen.arc(x, y + STEP / 2, 7.9, 0, 2 * Math.PI);
      pen.fill();
    }
  }
  if (form.page) {
    pen.fillStyle = '#b9b6aa';
    for (let y = from + (phase % form.page); y < to; y += form.page) pen.fillRect(0, y - 0.8, form.roll, 1.6);
  }
  pen.restore();
}
