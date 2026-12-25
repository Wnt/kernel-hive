import { describe, expect, it } from 'vitest';
import { countryName, countTop, span, timeTicks } from './visitorsFormat';

describe('visitorsFormat', () => {
  it('has whole numbers on the axis', () => {
    expect([0, 1, 3, 5, 11, 39, 41, 101].map((n) => countTop([n]))).toEqual([2, 2, 4, 10, 20, 40, 100, 200]);
  });
  it('writes lengths of time', () => {
    expect([0, 30, 90, 3600, 5400].map(span)).toEqual(['0 min', '< 1 min', '2 min', '1 h', '1 h 30 min']);
  });
  it('names countries', () => {
    expect([countryName('FI'), countryName(''), countryName('?')]).toEqual(['Finland', 'Unknown', '?']);
  });
  it('writes a handful of times under every range', () => {
    const to = 1_798_203_000;
    for (const hours of [6, 12, 24, 48, 168, 720]) {
      const ticks = timeTicks(to - hours * 3600, to, hours);
      expect(ticks.length).toBeGreaterThanOrEqual(5);
      expect(ticks.length).toBeLessThanOrEqual(8);
    }
  });
});
