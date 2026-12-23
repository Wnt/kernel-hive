import { describe, expect, it } from 'vitest';
import { asideOf } from './place';

describe('a machine that needs room to come apart', () => {
  // Turned a quarter: its right is the room's -z.
  const matrix = [0, 0, -1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 3, 0, 5, 1];
  const stops = [{ key: 'tru64', stand: [5.5, 4.6], look: [3, 1, 4.6], yaw: 0 }] as unknown as Parameters<typeof asideOf>[2];
  const table = { model: 'table_onyx', pos: [1, 0, 0] as [number, number, number], rotY: 0 };

  it('moves before the visitor when it has a table beside it', () => {
    const [right, forward] = asideOf({ key: 'tru64', with: [table] }, matrix, stops);
    expect(right).toBeCloseTo(0.4);
    expect(forward).toBe(0);
  });

  it('comes forward too when its parts are wider than the hollow', () => {
    const [right, forward] = asideOf({ key: 'onyx', with: [table] }, matrix, stops);
    expect(right).toBeGreaterThan(0.5);
    expect(forward).toBeGreaterThan(0.2);
  });

  it('stays where it is without one', () => {
    expect(asideOf({ key: 'tru64', with: [{ ...table, model: 'vt100' }] }, matrix, stops)).toEqual([0, 0]);
    expect(asideOf({ key: 'tru64' }, matrix, stops)).toEqual([0, 0]);
  });
});
