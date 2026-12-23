import { Group, Mesh, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { Kit, share } from './kit';

function machine() {
  const root = new Group();
  root.name = 'machine';
  root.userData.hq = JSON.stringify({ steps: ['Open the lid', 'Lift it off'], replaces: ['computer'], cables: [], motions: [] });
  const lid = new Mesh();
  lid.name = 'panel_lid';
  lid.position.set(0, 10, 0);
  lid.userData.hq = JSON.stringify({
    name: 'Lid',
    note: '',
    motions: [
      { step: 1, span: [0, 1], at: [0, 10, -100], axis: [1, 0, 0], deg: -90 },
      { step: 2, span: [0, 1], at: [0, 10, -100], axis: [1, 0, 0], deg: 90 },
      { step: 2, span: [0.5, 1], move: [0, 300, 0] },
    ],
  });
  const badge = new Mesh();
  lid.add(badge);
  root.add(lid);
  return { root: new Group().add(root), lid, badge };
}

describe('Kit', () => {
  it('takes only its own share of a step for a motion', () => {
    const late = { step: 2, span: [0.5, 1] as [number, number] };
    expect([share(late, 1), share(late, 1.5), share(late, 1.75), share(late, 3)]).toEqual([0, 0, 0.5, 1]);
  });

  it('swings a lid open about its hinge, lifts it off and puts it back', () => {
    const { root, lid } = machine();
    const kit = new Kit(root);
    kit.set(1);
    expect(lid.position.distanceTo(new Vector3(0, 120, -90))).toBeLessThan(1e-6);
    kit.set(2);
    expect(lid.position.distanceTo(new Vector3(0, 310, 0))).toBeLessThan(1e-6);
    expect(lid.quaternion.w).toBeCloseTo(1);
    kit.set(0);
    expect(lid.position.toArray()).toEqual([0, 10, 0]);
  });

  it('knows the part a mesh belongs to', () => {
    const { root, badge } = machine();
    const kit = new Kit(root);
    expect(kit.partOf(badge)?.name).toBe('Lid');
    expect(kit.partOf(root)).toBeNull();
  });

  it('draws a flat ribbon as wide as its row of wires and as thin as asked', () => {
    const { root } = machine();
    const end = (x: number) => ({ node: 'panel_lid', at: [x, 0, 0], dir: [0, 1, 0], spread: [0, 0, 2] });
    const top = root.children[0];
    const info = JSON.parse(top.userData.hq);
    info.cables = [{ wires: Array(10).fill('#999999'), r: 0.4, flat: true, reach: [30, 30], a: end(0), b: end(50) }];
    top.userData.hq = JSON.stringify(info);
    new Kit(root).set(0);
    const ribbon = top.children[top.children.length - 1] as Mesh;
    ribbon.geometry.computeBoundingBox();
    const size = ribbon.geometry.boundingBox!.getSize(new Vector3());
    expect(size.z).toBeGreaterThan(19);
    expect(size.z).toBeLessThan(21);
    expect(size.y).toBeGreaterThan(22);
    expect(size.y).toBeLessThan(24);
  });
});
