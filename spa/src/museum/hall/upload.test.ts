import { describe, expect, it } from 'vitest';
import { piecesOf } from './upload';

describe('a picture sent in pieces', () => {
  it('is covered whole, each point once', () => {
    for (const [width, height] of [[2048, 2048], [4096, 6144], [3000, 700]]) {
      const pieces = piecesOf(width, height);
      expect(pieces.reduce((sum, [left, top, right, bottom]) => sum + (right - left) * (bottom - top), 0)).toBe(width * height);
      expect(pieces[pieces.length - 1].slice(2)).toEqual([width, height]);
      for (const [left, top, right, bottom] of pieces) expect(right > left && bottom > top).toBe(true);
    }
  });
});
