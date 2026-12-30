import { BoxGeometry, BufferAttribute, BufferGeometry, Mesh, MeshBasicMaterial, PerspectiveCamera, ShaderMaterial, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { floorInSight, mirroringFloors, underFloor } from './shine';
import { smoothNormals } from './smooth';

describe('what a floor mirrors', () => {
  const eye = new PerspectiveCamera(60, 1.5, 0.05, 250);
  eye.position.set(2, 1.6, 5);
  eye.lookAt(-1, 1.1, -4);
  eye.setViewOffset(1500, 1000, 40, 25, 1500, 1000);
  eye.updateMatrixWorld();
  const { view, lens } = underFloor(eye.matrixWorldInverse, eye.projectionMatrix, 0);
  const seen = (at: Vector3) => at.clone().applyMatrix4(view).applyMatrix4(lens);

  it('is where the floor itself is, left and right exchanged', () => {
    const spot = new Vector3(-0.5, 0, 0);
    const [here, there] = [spot.clone().project(eye), seen(spot)];
    expect(there.x).toBeCloseTo(-here.x);
    expect(there.y).toBeCloseTo(here.y);
  });

  it('shows a lamp where its mirror image is', () => {
    const [here, there] = [new Vector3(0, -2, -3).project(eye), seen(new Vector3(0, 2, -3))];
    expect(there.x).toBeCloseTo(-here.x);
    expect(there.y).toBeCloseTo(here.y);
  });

  it('leaves out what is under the floor', () => {
    expect(seen(new Vector3(0, -0.2, -3)).z).toBeLessThan(-1);
    expect(seen(new Vector3(0, 0.2, -3)).z).toBeGreaterThan(-1);
  });
});

describe('a floor that mirrors', () => {
  const shape = (flatFloor: number) => new Mesh(new BoxGeometry(40, 1, 40), new ShaderMaterial({ uniforms: { flatFloor: { value: flatFloor } } }));
  const floors = mirroringFloors([shape(0), shape(1)]);
  const looking = (from: [number, number, number], to: [number, number, number]) => {
    const eye = new PerspectiveCamera(60, 1.5, 0.05, 250);
    eye.position.set(...from);
    eye.lookAt(...to);
    eye.updateMatrixWorld();
    return floorInSight(floors, eye);
  };

  it('is the only one the hall is drawn twice for', () => expect(floors).toHaveLength(1));

  it('is never a window, which has no light of its own to tell', () => {
    expect(mirroringFloors([new Mesh(new BoxGeometry(), new MeshBasicMaterial())])).toHaveLength(0);
  });

  it('counts only while it can be in the picture', () => {
    expect(looking([0, 1.6, 0], [0, 1.6, -5])).toBe(true);
    expect(looking([0, 1.6, 0], [0.1, 20, 0])).toBe(false);
    // In a room behind the hall: back to its door, and further into the room.
    expect(looking([0, 1.6, -30], [0, 1.6, 0])).toBe(true);
    expect(looking([0, 1.6, -30], [0, 1.6, -40])).toBe(false);
  });
});

describe('a surface cut apart by the baker', () => {
  /** Two sheets that meet along x = 0 with points of their own, the second leaning by `rise`. */
  const sheets = async (rise: number) => {
    const geometry = new BufferGeometry();
    geometry.setAttribute('position', new BufferAttribute(new Float32Array([
      0, 0, 0, 0, 0, 1, -1, 0, 0, 0, 0, 0, 1, rise, 0, 0, 0, 1,
    ]), 3));
    geometry.setIndex([0, 2, 1, 3, 5, 4]);
    await smoothNormals(geometry);
    const { normal } = geometry.attributes;
    return [0, 3].map((i) => new Vector3().fromBufferAttribute(normal, i));
  };

  it('is round again across the cut', async () => {
    const [left, right] = await sheets(-0.3);
    expect(left.distanceTo(right)).toBeLessThan(1e-6);
  });

  it('keeps its sharp edges', async () => {
    const [left, right] = await sheets(-3);
    expect(left.distanceTo(right)).toBeGreaterThan(0.5);
  });
});
