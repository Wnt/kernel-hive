import { describe, expect, it } from 'vitest';
import { Loupe } from './loupe';

const box = { left: 0, top: 0, width: 400, height: 800 };

describe('the picture enlarged by hand', () => {
  it('keeps the point between the fingers where it is', () => {
    const loupe = new Loupe();
    loupe.enlarge(2, { box, from: [100, 400], to: [100, 400] });
    // A quarter from the left edge before and after.
    expect((0.25 - loupe.x) * loupe.zoom + 0.5).toBeCloseTo(0.25);
    expect(loupe.y).toBe(0.5);
  });

  it('never shows what lies beside it, and gets no smaller than whole', () => {
    const loupe = new Loupe();
    loupe.enlarge(2, { box, from: [0, 0], to: [300, 700] });
    expect([loupe.x, loupe.y]).toEqual([0.25, 0.25]);
    loupe.enlarge(0.1, { box, from: [0, 0], to: [0, 0] });
    expect([loupe.zoom, loupe.x, loupe.y]).toEqual([1, 0.5, 0.5]);
  });

  it('goes back smoothly', () => {
    const loupe = new Loupe();
    loupe.enlarge(3, null);
    loupe.away();
    let steps = 0;
    while (loupe.update(1 / 60)) steps += 1;
    expect(loupe.zoom).toBe(1);
    expect(steps).toBeGreaterThan(10);
  });

  it('goes to the top of an enlarged page, also from further down on it', () => {
    const loupe = new Loupe();
    loupe.away(2);
    while (loupe.update(1 / 60));
    expect([loupe.zoom, loupe.x, loupe.y]).toEqual([2, 0.5, 0.25]);
    loupe.enlarge(1, { box, from: [100, 700], to: [100, 100] });
    expect(loupe.y).toBeCloseTo(0.625);
    loupe.away(2);
    while (loupe.update(1 / 60));
    expect(loupe.y).toBe(0.25);
  });
});
