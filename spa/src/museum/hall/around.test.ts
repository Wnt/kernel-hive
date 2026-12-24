import { Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { around } from './around';

const center = new Vector3(3, 1, -2);
const at = (x: number, z: number) => center.clone().add(new Vector3(x, 0.6, z));

describe('the way to the bench', () => {
  it('starts and ends where it should', () => {
    const [from, to] = [at(0.1, 2.5), at(-0.4, -3)];
    expect(around(from, to, center, 1.4, 0).distanceTo(from)).toBeLessThan(1e-6);
    expect(around(from, to, center, 1.4, 1).distanceTo(to)).toBeLessThan(1e-6);
  });

  it('stays outside the machine on the way to its other side', () => {
    for (let k = 0; k <= 1; k += 0.05) {
      const point = around(at(0, 2), at(0.2, -2), center, 1.4, k);
      expect(Math.hypot(point.x - center.x, point.z - center.z)).toBeGreaterThan(1.4);
    }
  });

  it('is nearly straight when it hardly turns', () => {
    const [from, to] = [at(0, 2), at(0.1, 1)];
    expect(around(from, to, center, 1.4, 0.5).distanceTo(from.clone().lerp(to, 0.5))).toBeLessThan(0.05);
  });
});
