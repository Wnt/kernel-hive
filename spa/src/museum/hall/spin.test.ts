import { describe, expect, it } from 'vitest';
import { hasRoom, turnBoth, wayOut } from './spin';

const seenFrom = (yaw: number, free: boolean) => {
  const { eye, machine } = turnBoth(yaw, free);
  return eye - machine;
};

describe('turning a machine in its parts', () => {
  it('shows every side, whoever turns', () => {
    for (let yaw = -7; yaw < 7; yaw += 0.1) {
      for (const free of [true, false]) {
        expect(Math.cos(seenFrom(yaw, free) - yaw)).toBeCloseTo(1);
      }
    }
  });
  it('leaves the machine alone until the eye is at the wall', () => {
    expect(turnBoth(1.1, false).machine).toBeCloseTo(0);
    expect(Math.abs(turnBoth(2, false).eye)).toBeLessThan(1.15);
    expect(turnBoth(Math.PI - 1e-9, false).eye).toBeCloseTo(0);
  });
  it('never jumps', () => {
    let before = turnBoth(-7, false).eye;
    for (let yaw = -7; yaw < 7; yaw += 0.01) {
      const { eye } = turnBoth(yaw, false);
      expect(Math.abs(eye - before)).toBeLessThan(0.02);
      before = eye;
    }
  });
  it('comes out of the hollow only when its long side goes to the wall', () => {
    expect(wayOut(0, 1.5, 0.5, 0.4)).toBe(0);
    expect(wayOut(Math.PI, 1.5, 0.5, 0.4)).toBeCloseTo(0);
    expect(wayOut(Math.PI / 2, 1.5, 0.5, 0.4)).toBeCloseTo(1);
    expect(wayOut(Math.PI / 2, 1.5, 0.5, 2)).toBe(0);
  });
  it('knows what stands free', () => {
    expect(hasRoom(() => 3, 1.5)).toBe(true);
    expect(hasRoom((angle) => (angle > 3 && angle < 3.3 ? 1 : 9), 1.5)).toBe(false);
  });
});
