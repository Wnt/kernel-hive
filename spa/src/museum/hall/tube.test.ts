import { BufferGeometry, Float32BufferAttribute, Group, Mesh } from 'three';
import { describe, expect, it } from 'vitest';
import measured from '../tubes.json';
import { frameOf, wholeGlass, type Tube } from './tube';

/** A picture of 200 x 150 mm on a glass of 260 x 180, as a model has it: metres, y up, z towards the viewer. */
const TUBE: Tube = [260, 180, 540, 0, 0, 200, 150, 1, 7];
function model(cut = 0) {
  const [position, uv]: number[][] = [[], []];
  for (const v of [0, 0.5, 1]) {
    for (const u of [cut, 0.5, 1 - cut]) {
      const [x, z] = [(u - 0.5) * 200, (v - 0.5) * 150];
      position.push(x / 1000, 0.3 - z / 1000, -(x * x + z * z) / 2 / 540 / 1000);
      uv.push(u, v);
    }
  }
  const face = new BufferGeometry();
  face.setAttribute('position', new Float32BufferAttribute(position, 3));
  face.setAttribute('uv', new Float32BufferAttribute(uv, 2));
  const screen = new Mesh(face);
  screen.name = 'screen';
  screen.userData.crt = TUBE;
  const root = new Group();
  root.add(screen);
  return { root, screen };
}

const boxOf = (mesh: Mesh) => {
  mesh.geometry.computeBoundingBox();
  return mesh.geometry.boundingBox!;
};

describe('the glass of a picture tube', () => {
  it('is one curved face to its edges, with the picture in its place', () => {
    const { root, screen } = model();
    wholeGlass(root, 'none of the measured', false);
    const { min, max } = boxOf(screen);
    expect(max.x - min.x).toBeCloseTo(0.26);
    expect(max.y - min.y).toBeCloseTo(0.18);
    const { position, uv, normal } = screen.geometry.attributes;
    for (let i = 0; i < uv.count; i += 1) {
      expect(position.getX(i)).toBeCloseTo((uv.getX(i) - 0.5) * 0.2, 5);
      expect(position.getY(i)).toBeCloseTo(0.3 - (uv.getY(i) - 0.5) * 0.15, 5);
      expect(normal.getZ(i)).toBeGreaterThan(0.9);
      if (position.getX(i) > 0.01) expect(normal.getX(i)).toBeGreaterThan(0);
    }
    // Its front is towards the viewer.
    const [a, b, c] = [0, 1, 2].map((i) => screen.geometry.index!.getX(i));
    const cross = (position.getX(b) - position.getX(a)) * (position.getY(c) - position.getY(a))
      - (position.getY(b) - position.getY(a)) * (position.getX(c) - position.getX(a));
    expect(cross).toBeGreaterThan(0);
  });

  it('stays before the curve of the glass between its points too', () => {
    const { root, screen } = model();
    wholeGlass(root, 'none of the measured', false);
    const { index, attributes: { position } } = screen.geometry;
    for (let i = 0; i < index!.count; i += 3) {
      const [x, y, z] = [0, 1, 2].map((k) => [0, 1, 2].reduce((sum, j) => sum + position.getComponent(index!.getX(i + j), k), 0) * (1000 / 3));
      expect(z + (x * x + (y - 300) ** 2) / 2 / 540).toBeGreaterThan(0.2);
    }
  });

  it('has a picture as large as was measured', () => {
    const { root, screen } = model();
    wholeGlass(root, 'vip7801', false);
    const [left, , right] = measured.vip7801;
    const { position, uv } = screen.geometry.attributes;
    const edge = (u: number) => Array.from({ length: uv.count }, (_, i) => i).find((i) => Math.abs(uv.getX(i) - u) < 1e-6)!;
    expect(position.getX(edge(0)) * 1000).toBeCloseTo(left, 2);
    expect(position.getX(edge(1)) * 1000).toBeCloseTo(right, 2);
  });

  it('is left alone when its picture was cut to the bezel or its shape is another', () => {
    const { root, screen } = model(0.1);
    const { geometry } = screen;
    wholeGlass(root, 'vip7801', false);
    expect(screen.geometry).toBe(geometry);
    const flat = model().screen;
    for (let i = 0; i < 9; i += 1) flat.geometry.attributes.position.setZ(i, i % 2 ? 0.03 : 0);
    expect(frameOf(flat, TUBE)).toBeNull();
  });
});
