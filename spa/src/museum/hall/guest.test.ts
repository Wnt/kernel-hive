import { describe, expect, it } from 'vitest';
import { besideSpot, TABLE_ROOM } from './guest';

describe('where a printer comes', () => {
  // A machine on a table by a wall: one walks from 1 m before it onwards.
  const clearance = (_x: number, z: number) => z - 1;

  it('stands beside the machine on free floor, clear of the visitor and turned to them', () => {
    const { at, rotY } = besideSpot([0, 0], [0, 1], [0, 1.2], clearance)!;
    expect(at[0]).toBeCloseTo(1.15);
    expect(at[1]).toBeGreaterThanOrEqual(1);
    expect(at[1]).toBeLessThan(1.45);
    expect(Math.hypot(at[0], at[1] - 1.2)).toBeGreaterThan(TABLE_ROOM);
    // It faces the hall and leans towards the visitor on its left.
    expect(rotY).toBeLessThan(0);
    expect(rotY).toBeGreaterThan(-Math.PI / 2);
  });

  it('turns with the machine', () => {
    const { at } = besideSpot([5, 5], [1, 0], [6.2, 5], (x) => x - 6)!;
    expect(at[0]).toBeGreaterThanOrEqual(6);
    expect(Math.abs(at[1] - 5)).toBeCloseTo(1.15);
  });

  it('keeps every edge of its table off the table of the machine', () => {
    // The hall keeps a visitor 0.35 m from tables, so the table itself ends at z 0.65.
    const { at, rotY } = besideSpot([0, 0], [0, 1], [0, 1.2], clearance)!;
    const corners = [-0.46, 0.46].map((x) => at[1] - x * Math.sin(rotY) + (0.11 - 0.46) * Math.cos(rotY));
    expect(Math.min(...corners)).toBeGreaterThan(0.65);
  });

  it('does not stand before a card', () => {
    const free = besideSpot([0, 0], [0, 1], [0, 1.2], clearance)!.at;
    const other = besideSpot([0, 0], [0, 1], [0, 1.2], clearance, [[[free[0], 3], [free[0], 0]]])!.at;
    expect(Math.abs(other[0] - free[0])).toBeGreaterThan(0.5);
  });

  it('takes the other side when something stands on the first', () => {
    expect(besideSpot([0, 0], [0, 1], [0, 1.2], (x, z) => (x > 0 ? -1 : z - 1))!.at[0]).toBeCloseTo(-1.15);
    expect(besideSpot([0, 0], [0, 1], [0, 1.2], () => -1)).toBeNull();
  });
});
