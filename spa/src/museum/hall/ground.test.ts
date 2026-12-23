import { describe, expect, it } from 'vitest';
import { Ground, type Walk } from './ground';

// A hall of 8 x 8 m with a pillar in the middle, and a room behind a door in
// its far wall. The room is written about its own origin, turned half round.
const box = (x0: number, z0: number, x1: number, z1: number): [number, number][] =>
  [[x0, z0], [x1, z0], [x1, z1], [x0, z1]];
const hall: Walk = { outline: box(-4, -4, 4, 4), obstacles: [[0, 0, 1]], stops: [] };
const room: Walk = {
  outline: [[-3, -3], [3, -3], [3, 3], [0.8, 3], [0.8, 4.5], [-0.8, 4.5], [-0.8, 3], [-3, 3]],
  obstacles: [],
  stops: [],
  door: [0, 4],
};
const ground = new Ground([
  { place: { pos: [0, 0, 0], rotY: 0 }, walk: hall },
  { place: { pos: [0, 0, -8], rotY: 0 }, walk: room },
]);

describe('the museum floor', () => {
  it('knows which part a spot is in', () => {
    expect(ground.part(3, 3)).toBe(0);
    expect(ground.part(2, -9)).toBe(1);
    expect(ground.part(20, 20)).toBe(-1);
  });

  it('walks round the pillar and through the door, never off the floor', () => {
    const path = ground.path([0, 3], [2, -9])!;
    expect(path[0]).toEqual([0, 3]);
    expect(path[path.length - 1]).toEqual([2, -9]);
    for (let i = 1; i < path.length; i += 1) {
      for (let k = 0; k <= 10; k += 1) {
        const [x, z] = [0, 1].map((n) => path[i - 1][n] + ((path[i][n] - path[i - 1][n]) * k) / 10);
        expect(Math.hypot(x, z)).toBeGreaterThan(0.9);
        expect(ground.part(x, z)).toBeGreaterThanOrEqual(0);
      }
    }
  });

  it('slides along a wall and round the pillar instead of stopping', () => {
    let at: [number, number] = [-3, 3.5];
    for (let i = 0; i < 40; i += 1) at = ground.slide(at, 0.1, 0.1);
    expect(at[0]).toBeGreaterThan(0.9);
    expect(at[1]).toBeCloseTo(4, 1);
    at = [0.2, 3];
    for (let i = 0; i < 120; i += 1) {
      at = ground.slide(at, 0, -0.05);
      expect(Math.hypot(...at)).toBeGreaterThan(0.93);
    }
    expect(at[1]).toBeLessThan(-1);
  });

  it('goes round what comes to stand on the floor, until it is taken away again', () => {
    const before = ground.clearance(-2.6, 2.6);
    const unblock = ground.block(-2.6, 2.6, 0.7);
    expect(ground.clearance(-2.6, 2.6)).toBeLessThan(-0.5);
    for (const [x, z] of ground.path([-3.6, 3.6], [-1.4, 1.6])!) expect(Math.hypot(x + 2.6, z - 2.6)).toBeGreaterThan(0.6);
    unblock();
    expect(ground.clearance(-2.6, 2.6)).toBe(before);
  });
});
