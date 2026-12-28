import { BoxGeometry, Group, Mesh, Raycaster, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import type { Place } from './place';
import { thingUnder } from './under';

const box = (size: [number, number, number], at: [number, number, number]) => {
  const made = new Mesh(new BoxGeometry(...size));
  made.position.set(...at);
  made.updateMatrixWorld(true);
  return made;
};

describe('what one aims at', () => {
  // A machine at the back of its table, in a box as deep as the table, with its guide before it.
  const model = box([0.4, 0.3, 0.3], [0, 0.9, -0.2]);
  const place = {
    group: { visible: true },
    machines: [{
      id: 'its', holder: new Group(), card: null, target: box([1.1, 0.7, 0.8], [0, 1, 0]),
      guide: { target: box([0.19, 0.05, 0.25], [0.3, 0.72, 0.3]) },
    }],
  } as unknown as Place;
  const eye = new Vector3(0, 1.6, 1.5);
  const under = (x: number, y: number, z: number) => (
    thingUnder(new Raycaster(eye, new Vector3(x, y, z).sub(eye).normalize()), 1, place, [], () => model));

  it('is the guide, though the box round the machine stands before it', () => {
    expect(under(0.3, 0.72, 0.3)).toEqual({ kind: 'manual', part: 1, station: 'its' });
  });

  it('is the machine beside its guide', () => {
    expect(under(0, 0.9, -0.1)).toEqual({ kind: 'machine', part: 1, station: 'its' });
  });

  it('is nothing from too far away', () => {
    eye.set(0, 1.6, 6);
    expect(under(0.3, 0.72, 0.3)).toBeNull();
  });

  it('is the machine too for one who bends over its table, but only where it is', () => {
    eye.set(0, 1.2, 0.35);
    expect(under(0, 0.9, -0.1)).toEqual({ kind: 'machine', part: 1, station: 'its' });
    expect(under(1, 1.2, 0)).toBeNull();
  });
});
