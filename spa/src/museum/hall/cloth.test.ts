import { Matrix4, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { Cloth, type Forces } from './cloth';

const LEVEL = new Matrix4().makeRotationX(-Math.PI / 2).setPosition(0, 300, 0);
const free: Forces = { home: LEVEL, pull: () => 0, gravity: 9810, air: 7 };
const run = (cloth: Cloth, seconds: number, forces: Forces) => {
  let last = { speed: 0, off: 0 };
  for (let t = 0; t < seconds; t += 1 / 60) last = cloth.update(1 / 60, forces);
  return last;
};
const sheet = () => { const cloth = new Cloth(210, 297); cloth.lay(LEVEL); return cloth; };
const heights = ({ at }: Cloth) => Array.from({ length: at.length / 3 }, (_, i) => at[i * 3 + 1]);
/** The longest way across it, corner to corner. */
const diagonal = ({ at }: Cloth) => Math.hypot(...[0, 1, 2].map((k) => at[k] - at[at.length - 3 + k]));

describe('a sheet of paper', () => {
  it('floats down slower than a stone', () => {
    const cloth = sheet();
    run(cloth, 0.25, free);
    const fallen = 300 - Math.max(...heights(cloth));
    expect(fallen).toBeGreaterThan(60);
    expect(fallen).toBeLessThan(290);
  });

  it('hangs from the hand that holds its edge, without growing', () => {
    const cloth = sheet();
    cloth.grab(new Vector3(0, 300, 148));
    run(cloth, 2, free);
    const low = Math.min(...heights(cloth));
    expect(low).toBeLessThan(60);
    expect(low).toBeGreaterThan(-15);
    expect(diagonal(cloth)).toBeLessThan(Math.hypot(210, 297) * 1.02);
  });

  it('follows the hand and stays whole however fast that is', () => {
    const cloth = sheet();
    cloth.grab(new Vector3(100, 300, 140));
    for (let i = 0; i < 90; i += 1) {
      cloth.drag(new Vector3(Math.sin(i) * 400, 300 + Math.cos(i * 1.7) * 300, 200));
      cloth.update(1 / 60, free);
    }
    run(cloth, 1, free);
    expect(cloth.at.every(Number.isFinite)).toBe(true);
    expect(diagonal(cloth)).toBeLessThan(Math.hypot(210, 297) * 1.05);
  });

  it('comes to rest flat where it belongs', () => {
    const cloth = sheet();
    const home = new Matrix4().makeRotationX(-Math.PI / 2).setPosition(-70, 2, 372);
    const { speed, off } = run(cloth, 2.5, {
      home, pull: () => 8, lift: 0, gravity: 9810, air: 7, solid: (at, i) => { at[i + 1] = Math.max(at[i + 1], 2); },
    });
    expect(speed).toBeLessThan(20);
    expect(off).toBeLessThan(4);
  });
});
