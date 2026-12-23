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
});
