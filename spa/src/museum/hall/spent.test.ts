import { describe, expect, it } from 'vitest';
import { Spent } from './spent';
import type { Thing } from './tour';

const button: Thing = { kind: 'apart', part: 1, station: 'c64', unit: { unit: 'c64', name: 'Computer', open: 2 } };
const card: Thing = { kind: 'card', part: 1, station: 'c64' };

describe('a button that was pressed', () => {
  it('is no longer aimed at until one has looked away', () => {
    const spent = new Spent();
    expect(spent.left(button, null)).toBe(button);
    spent.press(button, null);
    expect(spent.left(button, null)).toBeNull();
    expect(spent.left(card, null)).toBe(card);
    expect(spent.left(button, null)).toBe(button);
  });

  it('waits for the eye, not for a mouse that was free meanwhile', () => {
    const spent = new Spent();
    spent.press(button, null);
    expect(spent.left(card, [10, 10])).toBe(card);
    expect(spent.left(button, null)).toBeNull();
    expect(spent.left(null, null)).toBeNull();
    expect(spent.left(button, null)).toBe(button);
  });
});
