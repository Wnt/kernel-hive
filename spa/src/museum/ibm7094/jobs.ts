// The museum's own work for the IBM 7094, and what a visitor writes, made into a deck of cards.

export interface Job {
  key: string;
  name: string;
  about: string;
  cards: string[];
  /** A visitor's own. */
  own?: true;
}

const DECKS = import.meta.glob<string>('./jobs/*.job', { eager: true, query: '?raw', import: 'default' });
const cardsOf = (text: string) => text.replace(/\r/g, '').trimEnd().split('\n');
const job = (key: string, name: string, about: string): Job => ({ key, name, about, cards: cardsOf(DECKS[`./jobs/${key}.job`]) });

export const JOBS: Job[] = [
  job('orbit', 'Satellite orbit', 'One turn round the Earth, step by step'),
  job('pascal', 'Pascal’s triangle', 'A star for every odd number'),
  job('queens', 'Eight queens', 'All 92 ways to put them on a chessboard'),
  job('heat', 'Hot plate', 'How heat spreads, drawn in letters'),
  job('year', 'Calendar 1963', 'Next year’s days, month by month'),
  job('swing', 'Pendulum', 'A swing that dies out, drawn by the printer'),
  job('pi', 'Pi by chance', '40,000 random points'),
];

/** For a visitor to begin with. */
export const SAMPLE = `C     MY FIRST PROGRAM
      DO 10 I = 1, 10
      X = SQRT(FLOAT(I))
   10 WRITE (6,20) I, X
   20 FORMAT (1X, I5, F10.5)
      STOP
      END
`;

/** Cards that a visitor may hand in. */
const MOST = 500;
/** FORTRAN reads a statement from column 7 to column 72. */
const [FIRST, LAST] = [6, 72];
const COMMENT = /^C(?!(ALL|ONTINUE|OMMON|OMPLEX)\b)|^\*/;

/** One line as cards: number, statement and what does not fit on its card are put in their columns. */
function laidOut(line: string): string[] {
  if (!line.trim()) return [];
  if (COMMENT.test(line) || line.startsWith('$')) return [line.slice(0, LAST)];
  const [, number, rest] = /^\s{0,4}(\d{1,5})\s+(.*)$/.exec(line) ?? [];
  const goesOn = /^ {5}[^ 0]/.test(line);
  const whole = number !== undefined ? `${number.padEnd(FIRST)}${rest}`
    : goesOn || /^ {6}/.test(line) ? line : `${' '.repeat(FIRST)}${line.trimStart()}`;
  const cards = [whole.slice(0, LAST)];
  for (let at = LAST; at < whole.length; at += LAST - FIRST) cards.push(`     1${whole.slice(at, at + LAST - FIRST)}`);
  return cards;
}

/** The deck of a visitor's program: the control cards round it, unless it has its own, and data after `$DATA`. */
export function deckOf(text: string): string[] {
  const lines = text.toUpperCase().replace(/\t/g, '      ').replace(/[’‘´`]/g, "'").replace(/\r/g, '').split('\n');
  const data = lines.findIndex((line) => line.startsWith('$DATA'));
  const [program, rest] = data < 0 ? [lines, []] : [lines.slice(0, data), lines.slice(data)];
  const cards = program.flatMap(laidOut);
  if (!cards.some((card) => card.trim() === 'END')) cards.push('      END');
  const control = cards[0].startsWith('$') ? [] : ['$JOB           VISITOR', '$EXECUTE       IBJOB', '$IBJOB         GO', '$IBFTC MINE    NODECK'];
  while (rest.length && !rest[rest.length - 1].trim()) rest.pop();
  return [...control, ...cards, ...rest].slice(0, MOST);
}
