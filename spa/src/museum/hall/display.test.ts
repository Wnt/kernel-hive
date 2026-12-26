import { describe, expect, it } from 'vitest';
import { columnsOf } from './display';

/** A character as one sees it, a string for each row. */
const seen = (character: string) => Array.from({ length: 7 }, (_, y) => columnsOf(character).map((column) => ((column >> y) & 1 ? '#' : '.')).join(''));

describe('the characters of a display', () => {
  it('are where their codes say', () => {
    expect(seen('0')).toEqual(['.###.', '#...#', '#..##', '#.#.#', '##..#', '#...#', '.###.']);
    expect(seen('L')).toEqual(['#....', '#....', '#....', '#....', '#....', '#....', '#####']);
    expect(seen('|')).toEqual(Array(7).fill('..#..'));
    expect(seen('v')).toEqual(['.....', '.....', '#...#', '#...#', '#...#', '.#.#.', '..#..']);
  });

  it('have a full block among them, and nothing for what is unknown', () => {
    expect(columnsOf('\u2588')).toEqual([127, 127, 127, 127, 127]);
    expect(columnsOf('~').some(Boolean)).toBe(true);
    expect(columnsOf('\u00e4')).toEqual([0, 0, 0, 0, 0]);
  });
});
