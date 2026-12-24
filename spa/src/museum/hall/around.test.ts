import { Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { around, roomRound } from './around';

const center = new Vector3(3, 1, -2);
const open = () => 9;
const at = (x: number, z: number) => center.clone().add(new Vector3(x, 0.6, z));

describe('the way to the bench', () => {
  it('starts and ends where it should', () => {
    const [from, to] = [at(0.1, 2.5), at(-0.4, -3)];
    expect(around(from, to, center, 1.4, 0, open).distanceTo(from)).toBeLessThan(1e-6);
    expect(around(from, to, center, 1.4, 1, open).distanceTo(to)).toBeLessThan(1e-6);
  });

  it('stays outside the machine on the way to its other side', () => {
    for (let k = 0; k <= 1; k += 0.05) {
      const point = around(at(0, 2), at(0.2, -2), center, 1.4, k, open);
      expect(Math.hypot(point.x - center.x, point.z - center.z)).toBeGreaterThan(1.4);
    }
  });

  it('is nearly straight when it hardly turns', () => {
    const [from, to] = [at(0, 2), at(0.1, 1)];
    expect(around(from, to, center, 1.4, 0.5, open).distanceTo(from.clone().lerp(to, 0.5))).toBeLessThan(0.05);
  });

  it('goes the longer way when a wall stands close on the shorter one', () => {
    // The wall is on the right, 1.5 m from the middle.
    const room = roomRound((angle) => Math.min(9, Math.sin(angle) > 0.1 ? 1.5 / Math.sin(angle) : 9));
    for (let k = 0; k <= 1; k += 0.05) {
      const point = around(at(0.2, 2), at(0.2, -2), center, 1.4, k, room);
      expect(point.x - center.x).toBeLessThan(1.5);
    }
    expect(around(at(0.2, 2), at(0.2, -2), center, 1.4, 0.5, room).x).toBeLessThan(center.x);
  });

  it('stays on this side of a wall when there is one all round', () => {
    const room = roomRound(() => 1.6);
    for (let k = 0; k <= 1; k += 0.05) {
      expect(around(at(0, 1.4), at(0.2, -1.4), center, 1.4, k, room).setY(1).distanceTo(center)).toBeLessThan(1.6);
    }
  });
});
