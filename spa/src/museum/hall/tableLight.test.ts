import { BufferAttribute, BufferGeometry, Mesh, MeshBasicMaterial, PlaneGeometry, Raycaster, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { facesUnder } from './tableLight';

const shelf = (y: number, x = 0) => {
  const made = new Mesh(new PlaneGeometry(2, 2, 7, 5).rotateX(-Math.PI / 2), new MeshBasicMaterial({ side: 2 }));
  made.position.set(x, y, 0);
  made.rotation.y = 0.4;
  made.updateMatrixWorld(true);
  return made;
};

describe('what lies under a thing', () => {
  const walls = [shelf(0.72), shelf(0.7), shelf(0), shelf(0.73, 9)];
  const points = [new Vector3(0.1, 0.74, 0.2), new Vector3(-0.3, 0.74, 0.33), new Vector3(5, 0.74, 0), new Vector3(0.1, 0.6, 0)];

  it('is what a ray finds', () => {
    facesUnder(walls, points, 0.05).forEach((under, i) => {
      const [hit] = new Raycaster(points[i], new Vector3(0, -1, 0), 0, 0.05).intersectObjects<Mesh>(walls, false);
      expect(under?.mesh).toBe(hit?.object);
      if (!hit || !under) return;
      expect(under.corners).toEqual([hit.face!.a, hit.face!.b, hit.face!.c]);
      expect(under.share.distanceTo(hit.barycoord!)).toBeLessThan(1e-5);
    });
  });

  it('is found in a shape without an index too', () => {
    const geometry = new BufferGeometry();
    geometry.setAttribute('position', new BufferAttribute(new Float32Array([-1, 0, -1, -1, 0, 1, 1, 0, 0]), 3));
    const face = new Mesh(geometry, new MeshBasicMaterial());
    expect(facesUnder([face], [new Vector3(0, 0.01, 0)], 0.05)[0]?.corners).toEqual([0, 1, 2]);
  });
});
