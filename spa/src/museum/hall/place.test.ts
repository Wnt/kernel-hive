import { BoxGeometry, Group, Mesh, Raycaster, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { asideOf, cover } from './place';

describe('a machine that needs room to come apart', () => {
  // Turned a quarter: its right is the room's -z.
  const matrix = [0, 0, -1, 0, 0, 1, 0, 0, 1, 0, 0, 0, 3, 0, 5, 1];
  const stops = [{ key: 'tower', stand: [5.5, 4.6], look: [3, 1, 4.6], yaw: 0 }] as unknown as Parameters<typeof asideOf>[2];
  const table = { model: 'table_onyx', pos: [1, 0, 0] as [number, number, number], rotY: 0 };

  it('moves before the visitor when it has a table beside it', () => {
    const [right, forward] = asideOf({ key: 'tower', with: [table] }, matrix, stops);
    expect(right).toBeCloseTo(0.4);
    expect(forward).toBe(0);
  });

  it('comes forward too when its parts are wider than the hollow', () => {
    const [right, forward] = asideOf({ key: 'onyx2', with: [table] }, matrix, stops);
    expect(right).toBeGreaterThan(0.5);
    expect(forward).toBeGreaterThan(0.2);
  });

  it('goes over the rim of its carpet, down to the floor, from beside a white table', () => {
    const [right, forward, turn, down] = asideOf({ key: 'rhapsody', with: [{ ...table, model: 'mon_interview21_foot' }] }, matrix, stops);
    expect(right).toBeLessThan(0);
    expect(forward).toBeGreaterThan(1.42 + 0.28);
    expect([turn, down]).toEqual([0, 0.107]);
  });

  it('stays where it is without one', () => {
    expect(asideOf({ key: 'tower', with: [{ ...table, model: 'vt100' }] }, matrix, stops)).toEqual([0, 0, 0]);
    expect(asideOf({ key: 'tower' }, matrix, stops)).toEqual([0, 0, 0]);
  });

  it('turns round where it stands when it is seen from behind', () => {
    const behind = [{ key: 'cray', stand: [0, 5], look: [2.8, 1, 5], yaw: 0 }] as unknown as typeof stops;
    const [right, forward, turn] = asideOf({ key: 'cray' }, matrix, behind);
    expect(Math.abs(turn)).toBeCloseTo(Math.PI);
    // Its middle is 0.2 m behind it, and stays there.
    expect(right).toBeCloseTo(0);
    expect(forward).toBeCloseTo(-0.4);
  });
});

describe('what one aims at', () => {
  it('is as large as a machine that is wider than a table, however it is turned', () => {
    const holder = new Group();
    holder.matrixAutoUpdate = false;
    holder.matrix.makeRotationY(Math.PI / 2).setPosition(5, 0, 0);
    const target = new Mesh(new BoxGeometry(1.1, 0.7, 0.8));
    target.position.y = 1.64;
    target.scale.set(1.3, 2.6, 1.3);
    const model = new Mesh(new BoxGeometry(3.5, 2, 4.6));
    model.position.y = 1;
    holder.add(target, model);
    cover({ holder, target }, model);
    holder.updateMatrixWorld(true);
    const far = (z: number) => new Raycaster(new Vector3(10, 1.5, z), new Vector3(-1, 0, 0)).intersectObject(target)[0]?.distance;
    expect(far(0)).toBeCloseTo(2.7);
    expect(far(1.7)).toBeCloseTo(2.7);
    expect(far(1.8)).toBeUndefined();
  });
});
