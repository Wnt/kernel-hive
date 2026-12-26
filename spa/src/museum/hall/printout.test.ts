import { describe, expect, it } from 'vitest';
import { blocksOf, LINE, SHEET, wordsOf } from './printout';

const lines = (many: number, text = 'LINE') => Array.from({ length: many }, (_, i) => `${text} ${i}`).join('\n');
const dots = (text: string) => text.padEnd(LINE);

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
    for (const { high } of blocks) expect(high).toBeLessThan(SHEET[1]);
  });

  it('reads out words, but no picture made of signs', () => {
    expect(wordsOf(blocksOf('::==@@@@==::\n  END   OF JOB\n')[0])).toBe('END OF JOB');
  });
});
