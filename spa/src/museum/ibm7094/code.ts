// What stands on the cards and the tapes of the IBM 7094. The museum's emulator is s709, whose tapes are files of
// one character a byte: six bits, a parity bit, and 0o200 on the first character of a record.

const RECORD = 0o200;
const PARITY = 0o100;
const EOF_MARK = 0o217;
/** What the 1401 wrote for a card: its 80 columns and four blanks. */
const CARD = 84;
const COLUMNS = 80;

/** The character set of FORTRAN on the 7094, by its code on tape. */
const CODES = new Map<string, number>([
  ...[...'0123456789'].map((c, i): [string, number] => [c, i]),
  ...[...'ABCDEFGHI'].map((c, i): [string, number] => [c, 0o21 + i]),
  ...[...'JKLMNOPQR'].map((c, i): [string, number] => [c, 0o41 + i]),
  ...[...'STUVWXYZ'].map((c, i): [string, number] => [c, 0o62 + i]),
  [' ', 0o60], ['=', 0o13], ["'", 0o14], ['+', 0o20], ['.', 0o33], [')', 0o34], ['-', 0o40],
  ['$', 0o53], ['*', 0o54], ['/', 0o61], [',', 0o73], ['(', 0o74],
]);
const BLANK = 0o60;
const SIGNS = new Map([...CODES].map(([sign, code]) => [code, sign]));

/** With the parity bit that makes the number of ones even. */
function even(code: number) {
  let ones = 0;
  for (let rest = code; rest; rest >>= 1) ones += rest & 1;
  return ones % 2 ? code | PARITY : code;
}
/** A sign the machine did not have is a blank to it. */
const codeOf = (sign: string) => CODES.get(sign.toUpperCase()) ?? BLANK;

/** A tape mark, among the cards of a tape. */
export const TAPE_MARK = Symbol('tape mark');

/** Cards copied to tape. */
export function tapeOf(cards: (string | typeof TAPE_MARK)[]): Uint8Array {
  const out: number[] = [];
  for (const card of cards) {
    if (card === TAPE_MARK) { out.push(EOF_MARK); continue; }
    const at = out.length;
    for (const sign of card.slice(0, COLUMNS).padEnd(CARD)) out.push(even(codeOf(sign)));
    out[at] |= RECORD;
  }
  return Uint8Array.from(out);
}

/** The holes of one column, from the row 12 at the top down to the 9. */
function holesOf(code: number) {
  if (code === BLANK) return 0;
  const [zone, digit] = [[0, 0o4000, 0o2000, 0o1000][code >> 4], code & 15];
  if (!code) return 0o1000;
  if (!digit) return zone;
  return zone | (digit <= 9 ? 0o1000 >> digit : 0o2 | (0o1000 >> (digit - 8)));
}

/** Cards for the card reader: twelve rows of holes a column, in two characters. */
export function punched(cards: string[]): Uint8Array {
  const out: number[] = [];
  for (const card of cards) {
    const at = out.length;
    for (const sign of card.slice(0, COLUMNS).padEnd(COLUMNS)) {
      const holes = holesOf(codeOf(sign));
      out.push(even(holes >> 6) ^ PARITY, even(holes & 0o77) ^ PARITY);
    }
    out[at] |= RECORD;
  }
  return Uint8Array.from(out);
}

/** The records of a tape that was written to be printed: lines whose first character moves the paper. */
export function recordsOf(tape: Uint8Array): string[] {
  const lines: string[] = [];
  let line: string | null = null;
  for (const byte of tape) {
    if (byte & RECORD) {
      if (line !== null) lines.push(line);
      line = byte === EOF_MARK ? null : '';
    }
    if (line !== null) line += SIGNS.get(byte & 0o77) ?? ' ';
  }
  if (line !== null) lines.push(line);
  return lines;
}

/** What the printer made of them: 1 begins a page, 0 and - leave one and two lines blank, + prints over the line before. */
export function printed(records: string[]): string {
  const pages: string[][] = [[]];
  for (const record of records) {
    const [way, text] = [record[0], record.slice(1).trimEnd()];
    if (way === '1' && pages[0].length) pages.push([]);
    const lines = pages[pages.length - 1];
    if (way === '+' && lines.length) {
      const under = lines[lines.length - 1];
      lines[lines.length - 1] = Array.from({ length: Math.max(under.length, text.length) }, (_, i) => (
        text[i] && text[i] !== ' ' ? text[i] : under[i] ?? ' ')).join('');
      continue;
    }
    if (way === '0' || way === '-') lines.push('');
    if (way === '-') lines.push('');
    lines.push(text);
  }
  return pages.map((lines) => lines.join('\n')).join('\f');
}
