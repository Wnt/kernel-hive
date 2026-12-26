import { BoxGeometry, DoubleSide, Mesh, MeshBasicMaterial, Raycaster, SphereGeometry, Vector3, type BufferGeometry } from 'three';
import { describe, expect, it } from 'vitest';
import { wallFar } from './wallFar';

const stand = (geometry: BufferGeometry, x: number, turn = 0, size = 1) => {
  const mesh = new Mesh(geometry, new MeshBasicMaterial({ side: DoubleSide }));
  mesh.position.set(x, 0.3, -1);
  mesh.rotation.y = turn;
  mesh.scale.setScalar(size);
  mesh.updateMatrixWorld();
  return mesh;
};

describe('how far it is to a wall', () => {
  const walls = [stand(new BoxGeometry(12, 5, 14), 0), stand(new SphereGeometry(1, 24, 16), 3, 0.7, 1.4), stand(new BoxGeometry(1, 2, 1).toNonIndexed(), -3, 0.4)];

  it('is what a ray finds, any way and from inside too', () => {
    const from = new Vector3(0.21, 0.9, 0.13);
    let hits = 0;
    for (let i = 0; i < 200; i += 1) {
      const way = new Vector3(Math.sin(i * 1.7), Math.sin(i * 0.9) * 0.6, Math.cos(i * 1.7)).normalize();
      const far = new Raycaster(from, way, 0.5, 5).intersectObjects(walls, false)[0]?.distance;
      expect(wallFar(walls, from, way, 0.5, 5)).toBeCloseTo(far ?? 5, 5);
      if (far) hits += 1;
    }
    expect(hits).toBeGreaterThan(50);
    expect(hits).toBeLessThan(200);
  });

  it('leaves out what is nearer than asked for', () => {
    const from = new Vector3(-1.7, 0.3, -1);
    const way = new Vector3(-1, 0, 0);
    expect(wallFar(walls, from, way, 0, 9)).toBeLessThan(1);
    expect(wallFar(walls, from, way, 1.2, 9)).toBeGreaterThan(1.2);
  });
});
