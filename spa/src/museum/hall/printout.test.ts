import { describe, expect, it } from 'vitest';
import { MACHINE_PRINTERS } from './machinePrinters';
import { ROLL, WIDE_BARS } from './forms';
import { grownBy } from './paperwork';
import { blocksOf as cut, lengthOf, sheetOf, wordsOf } from './printout';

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
    expect(lengthOf(blocksOf(lines(7))) % 100).toBe(0);
  });

  it('comes from one printer a machine', () => {
    expect(new Set(MACHINE_PRINTERS.map(({ machine }) => machine)).size).toBe(MACHINE_PRINTERS.length);
    expect(new Set(MACHINE_PRINTERS.map(({ station }) => station)).size).toBe(MACHINE_PRINTERS.length);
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
