import { describe, expect, it } from 'vitest';
import { MACHINE_PRINTERS } from './machinePrinters';
import { FANFOLD, FANFOLD_128, NARROW, ROLL, WIDE_BARS } from './forms';
import { grownBy } from './paperwork';
import { blocksOf as cut, inkedRows, leadOf, lengthOf, sheetOf, wordsOf } from './printout';

const blocksOf = (text: string) => cut(text, ROLL);

const lines = (many: number, text = 'LINE') => Array.from({ length: many }, (_, i) => `${text} ${i}`).join('\n');
const dots = (text: string) => text.padEnd(ROLL.line);

describe('what the CRAY printed', () => {
  it('leaves out blank pages and the mark at the end of a file', () => {
    expect(blocksOf('\n\n\f  ONE\n/EOF\n\f\n \n\f/EOF\f')).toEqual([{ rows: [{ y: 0, text: '  ONE' }], high: expect.closeTo(16.67, 1) }]);
  });

  it('goes on with a picture on the same sheet where the system fed the form', () => {
    const [picture, log] = blocksOf(`${lines(49)}\n\f\n${lines(19)}\n\f${lines(26, 'LOG')}\n`);
    expect(picture.rows).toHaveLength(68);
    expect(picture.rows[49].y).toBeCloseTo(49 * (100 / 6));
    expect(log.rows).toHaveLength(26);
  });

  it('draws rows of dots one dot high, and what comes after them under them', () => {
    const [{ rows }] = blocksOf(`${dots(' XX   X')}\n${dots('')}\nTEXT\n`);
    expect(rows[0]).toEqual({ y: 0, dots: [[1, 2], [6, 1]] });
    expect(rows[rows.length - 1]).toEqual(expect.objectContaining({ text: 'TEXT' }));
  });

  it('cuts what is too long for a sheet, and loses no line', () => {
    const blocks = blocksOf(lines(300));
    expect(blocks.length).toBeGreaterThan(2);
    expect(blocks.flatMap(({ rows }) => rows)).toHaveLength(300);
    for (const { high } of blocks) expect(high).toBeLessThan(sheetOf(ROLL)[1]);
  });

  it('reads out words, but no picture made of signs', () => {
    expect(wordsOf(blocksOf('::==@@@@==::\n  END   OF JOB\n')[0])).toBe('END OF JOB');
  });
});

describe('paper of other printers', () => {
  it('has text only as wide as its line, and no rows of dots', () => {
    const [{ rows }] = cut('X'.repeat(200), WIDE_BARS);
    expect(rows).toEqual([{ y: 0, text: 'X'.repeat(132) }]);
  });

  it('is fed from hole to hole', () => {
    expect(lengthOf(blocksOf(lines(7)), ROLL) % 100).toBe(0);
  });

  it('ends at the last row with ink in it, and faint grey is none', () => {
    const page = new Uint8ClampedArray(4 * 5 * 10).fill(255);
    expect(inkedRows(page, 5)).toBe(0);
    page.fill(240, 4 * 5 * 7, 4 * 5 * 8);
    page.fill(30, 4 * (5 * 3 + 2), 4 * (5 * 3 + 2) + 3);
    expect(inkedRows(page, 5)).toBe(4);
  });

  it('leaves what is over above a picture, and under text', () => {
    const picture = { rows: [], high: 60, picture: {} as ImageBitmap };
    expect(leadOf([picture], NARROW) + picture.high + 25).toBe(lengthOf([picture], NARROW));
    expect(leadOf(cut('ONE', ROLL), ROLL)).toBe(25);
  });

  it('comes from one printer a machine', () => {
    expect(new Set(MACHINE_PRINTERS.map(({ machine }) => machine)).size).toBe(MACHINE_PRINTERS.length);
    expect(new Set(MACHINE_PRINTERS.map(({ station }) => station)).size).toBe(MACHINE_PRINTERS.length);
  });
});

describe('folded forms', () => {
  const forms = (text: string) => cut(text, FANFOLD);

  it('begin a page at the top of the next form, two to a sheet, however few lines it has', () => {
    const blocks = forms(`${lines(60, 'A')}\n\f${lines(3, 'B')}\n\fC\n\f`);
    expect(blocks.map(({ high }) => high)).toEqual([2200, 1100]);
    expect(blocks[0].rows[60]).toEqual({ y: 1150, text: 'B 0' });
    expect(blocks[1].rows).toEqual([{ y: 50, text: 'C' }]);
    expect(lengthOf(blocks, FANFOLD)).toBe(3 * 1100);
  });

  it('have 66 lines, and a page that is longer goes on over the fold', () => {
    const [{ rows, high }] = forms(lines(70));
    expect(high).toBe(2200);
    expect(rows).toHaveLength(70);
    expect(rows[63].y).toBeCloseTo(1100);
    rows.forEach(({ y }, i) => expect(y).toBeCloseTo(50 + i * (100 / 6)));
  });

  it('of twelve inches have 72 lines, and Russian is read out too', () => {
    const [{ rows, high }] = cut(`КОНЕЦ РАБОТЫ\n${lines(70)}`, FANFOLD_128);
    expect([rows.length, high]).toEqual([71, 2400]);
    expect(rows[69].y).toBeCloseTo(1200);
    expect(wordsOf(cut('  ИТМ И ВТ  ИМ. ЛЕБЕДЕВА', FANFOLD_128)[0])).toBe('ИТМ И ВТ ИМ. ЛЕБЕДЕВА');
  });

  it('do not go on without end', () => {
    expect(forms('X\n\f'.repeat(5000))).toHaveLength(40);
    expect(forms('X\n'.repeat(100000))).toHaveLength(40);
  });

  it('are read out without the letters a hand high', () => {
    expect(wordsOf(forms('  PPPPPPPPP  RRRRRRRRR\n PP    PP\n**** START JOB 1 PRIMES\n')[0])).toBe('**** START JOB 1 PRIMES');
  });
});

describe('a console that goes on', () => {
  it('has typed only what is new, though its last line was not whole', () => {
    expect(grownBy(['boot', 'ok', 'login: '], ['boot', 'ok', 'login: root', '#', ''])).toBe(2);
  });

  it('may have lost its oldest lines', () => {
    expect(grownBy(['a', 'b', 'c', 'd', ''], ['c', 'd', 'e', ''])).toBe(1);
  });

  it('is new altogether after a reset', () => {
    expect(grownBy(['a', 'b', ''], ['x', 'y', 'z'])).toBe(3);
  });
});
