import { BufferGeometry, CylinderGeometry, Float32BufferAttribute, Mesh, PlaneGeometry, Raycaster, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { spotOn } from './spot';

describe('a point of the picture on the glass', () => {
  it('is found on a flat screen', () => {
    const { at } = spotOn([new Mesh(new PlaneGeometry(4, 2))], 0.25, 0.5)!;
    expect(at.x).toBeCloseTo(-1);
    expect(at.y).toBeCloseTo(0);
  });

  it('is where a ray through it finds the same point of the picture', () => {
    // A bulging tube, as the hall's own look-up sees it.
    const tube = new Mesh(new CylinderGeometry(1, 1, 1, 24, 6, true, -0.6, 1.2));
    for (const [u, v] of [[0.1, 0.2], [0.5, 0.5], [0.93, 0.71]]) {
      const { at } = spotOn([tube], u, v)!;
      const from = new Vector3(0, 0, 5);
      const [hit] = new Raycaster(from, at.clone().sub(from).normalize()).intersectObject(tube);
      expect(hit.uv!.x).toBeCloseTo(u);
      expect(hit.uv!.y).toBeCloseTo(v);
    }
  });

  it('is the nearest one where the glass ends', () => {
    // Half of the picture only: its far corner is cut off.
    const cut = new BufferGeometry();
    cut.setAttribute('position', new Float32BufferAttribute([0, 0, 0, 1, 0, 0, 0, 1, 0], 3));
    cut.setAttribute('uv', new Float32BufferAttribute([0, 0, 1, 0, 0, 1], 2));
    const { at } = spotOn([new Mesh(cut)], 1, 1)!;
    expect(at.x).toBeCloseTo(0.5);
    expect(at.y).toBeCloseTo(0.5);
    expect(spotOn([], 0.5, 0.5)).toBeNull();
  });
});
