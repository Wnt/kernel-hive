import { PerspectiveCamera } from 'three';
import { beforeAll, describe, expect, it, vi } from 'vitest';
import type { Ground } from './ground';
import { EYE, Visitor } from './visitor';

const floor = {
  path: (from: [number, number], to: [number, number]) => [from, to],
  over: (_: number, z: number) => Math.max(0, -z),
  slide: ([x, z]: [number, number], dx: number, dz: number) => [x + dx, z + dz],
} as unknown as Ground;
const on = (visitor: Visitor, seconds: number) => { for (let i = 0; i < seconds * 60; i += 1) visitor.update(1 / 60, () => true); };

describe('the metres a visitor walked', () => {
  beforeAll(() => { vi.stubGlobal('window', { matchMedia: () => ({ matches: false }) }); });

  it('are not those of a ride to a machine', () => {
    const visitor = new Visitor(floor);
    visitor.walk([0, -20], { yaw: 0, pitch: 0, fov: 44 });
    on(visitor, 12);
    expect(visitor.at[1]).toBeCloseTo(-20);
    expect(visitor.walked).toBe(0);
  });

  it('are those of the keys and of a spot pointed at', () => {
    const visitor = new Visitor(floor);
    visitor.push.ahead = 1;
    on(visitor, 1);
    visitor.push.ahead = 0;
    on(visitor, 1);
    const pushed = visitor.walked;
    expect(pushed).toBeCloseTo(-visitor.at[1]);
    expect(pushed).toBeGreaterThan(2);
    visitor.walk([0, visitor.at[1] - 6]);
    on(visitor, 8);
    expect(visitor.walked - pushed).toBeCloseTo(6);
  });
});

it('the eyes come down to a machine only where one bends over its table', () => {
  const visitor = new Visitor(floor);
  const camera = new PerspectiveCamera(60, 1.6);
  const heights = [0.1, 0, -0.1, -0.2, -0.25].map((z) => {
    visitor.stand([0, z], { yaw: 0, pitch: 0, fov: 60 });
    visitor.place(camera);
    return camera.position.y;
  });
  expect(heights.slice(0, 2)).toEqual([EYE, EYE]);
  expect(heights[2]).toBeLessThan(EYE);
  // Nothing on a table that one can get over is as high as this.
  expect(heights[3]).toBeGreaterThan(1.1);
  expect(heights[4]).toBe(heights[3]);
});
