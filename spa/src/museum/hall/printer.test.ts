import { BoxGeometry, Group, Mesh, MeshStandardMaterial, PerspectiveCamera, Ray, Raycaster, Vector2, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { Ink } from './ink';
import { PrinterRig, type PrinterState } from './printer';

const SHUT: PrinterState = { flags: { doorClosed: true, tray2In: true, lidClosed: true }, bin: [], taken: [], glass: [], feeder: null };

function printer() {
  const machine = new Group();
  machine.name = 'machine';
  machine.scale.setScalar(0.001);
  for (const name of ['panel_front_door', 'front_door_inner', 'panel_rear_door', 'panel_paper_tray', 'scanner', 'cable_mains']) {
    const part = new Mesh(new BoxGeometry(1, 1, 1), new MeshStandardMaterial());
    part.name = name;
    machine.add(part);
  }
  const leaf = new Group();
  leaf.name = 'tray1_leaf';
  machine.getObjectByName('panel_front_door')!.add(leaf);
  const lid = new Group();
  lid.name = 'panel_scanner_lid';
  machine.getObjectByName('scanner')!.add(lid);
  const scene = new Group().add(machine);
  const stand = new Group().add(scene);
  stand.position.set(4, 0.72, -2);
  const rig = new PrinterRig(scene, () => {}, new Ink());
  rig.stand();
  const settle = (state: PrinterState) => {
    rig.show(state);
    for (let i = 0; i < 300 && rig.update(0.03); i += 1);
    stand.updateMatrixWorld(true);
  };
  settle(SHUT);
  /** What the ray from a point in the printer's millimetres hits, along `way`. */
  const seen = (x: number, y: number, z: number, way: [number, number, number]) => {
    const from = machine.localToWorld(new Vector3(x, y, z));
    const hit = rig.hit(new Raycaster(from, new Vector3(...way).normalize()));
    return hit && (hit === 'pile' ? hit : hit.name);
  };
  return { rig, stand, scene, machine, settle, seen };
}

describe('the printer in the hall', () => {
  it('finds each part from the side one reaches it from', () => {
    const { seen } = printer();
    const front = (x: number, y: number) => seen(x, y, 900, [0, 0, -1]);
    expect([front(0, 200), front(0, 100), front(0, 30), front(162, 207)]).toEqual(['door', 'tray1', 'tray2', 'power']);
    expect(front(0, 700)).toBeNull();
    expect(seen(-145, 372 + 832, 140 + 555, [0, -0.832, -0.555])).toBe('panel');
    expect(seen(-145, 354.7 + 832, 166.5 + 555, [0, -0.832, -0.555])).toBe('home');
    // A finger that misses a key is still at the panel; further down it is beside it.
    expect(seen(-161, 354.7 + 832, 166.5 + 555, [0, -0.832, -0.555])).toBe('panel');
    expect(seen(-145, 345 + 832, 200 + 555, [0, -0.832, -0.555])).toBe('case');
    expect(seen(0, 200, -900, [0, 0, 1])).toBe('rear');
    expect(seen(-168, 312, -900, [0, 0, 1])).toBe('cord');
    expect(seen(30, 900, -50, [0, -1, 0])).toBe('feeder');
    expect(seen(180, 900, 0, [0, -1, 0])).toBe('lid');
  });

  it('moves what one takes hold of with the part it is on', () => {
    const { seen, settle } = printer();
    settle({ ...SHUT, flags: { tray2Out: true, tray2Paper: true, doorClosed: true, lidOpen: true } });
    expect(seen(0, 900, 300, [0, -1, 0])).toBe('paper2');
    expect(seen(40, 1400, 0, [0, -1, 0])).toBe('glass');
    settle({ ...SHUT, flags: { doorOpen: true } });
    // Folded down, the door lies before the printer.
    expect(['door', 'tray1']).toContain(seen(0, 900, 330, [0, -1, 0]));
    settle(SHUT);
    expect(seen(0, 900, 330, [0, -1, 0])).toBeNull();
  });

  it('has room for a sheet on the glass while the lid is up, and in the feeder while it is shut', () => {
    const { rig, settle, machine } = printer();
    const under = (x: number, z: number) => rig.scannerUnder(new Ray(machine.localToWorld(new Vector3(x, 1400, z)), new Vector3(0, -1, 0)))?.name ?? null;
    expect([under(30, -50), under(180, 0), under(-70, 400)]).toEqual(['feeder', 'feeder', null]);
    settle({ ...SHUT, flags: { lidOpen: true } });
    expect([under(40, 0), under(-70, 400)]).toEqual(['glass', null]);
  });

  it('lets one take hold of a sheet in the feeder wherever it is seen, not of the lid under it', () => {
    const { settle, seen } = printer();
    const from = (z: number) => seen(30, 397 + 400, z + 900, [0, -400, -900]);
    expect(from(40)).toBe('lid');
    settle({ ...SHUT, flags: { lidClosed: true, feederDocUp: true } });
    expect([from(40), from(-20), from(-100)]).toEqual(['feeder', 'feeder', 'feeder']);
    expect(seen(-145, 372 + 832, 140 + 555, [0, -0.832, -0.555])).toBe('panel');
    expect(seen(200, 397 + 400, 940, [0, -400, -900])).toBe('lid');
  });

  it('has the pens beside the printed sheets, and not there while they are at the ones in hand', () => {
    const { rig, seen } = printer();
    expect([seen(64, 900, 330, [0, -1, 0]), seen(95, 900, 330, [0, -1, 0])]).toEqual(['ball', 'marker']);
    const leaf = { key: 'one', pages: ['/one'], words: 'one' };
    rig.pickUp([leaf], true);
    expect(rig.writer.open).toBe(true);
    rig.putDown();
    expect(rig.writer.open).toBe(false);
  });

  it('folds the door down as tray 1 with its end swung out, and back up again', () => {
    const { machine, settle, seen } = printer();
    const [door, leaf, inner] = ['panel_front_door', 'tray1_leaf', 'front_door_inner'].map((name) => machine.getObjectByName(name)!);
    settle({ ...SHUT, flags: { doorTray1: true } });
    expect([door, leaf, inner].map(({ rotation }) => Math.round((Math.abs(rotation.x) * 180) / Math.PI))).toEqual([90, 180, 0]);
    expect(seen(0, 900, 330, [0, -1, 0])).toBe('folded');
    expect(seen(0, 200, 900, [0, 0, -1])).toBe('inner');
    settle(SHUT);
    for (const part of [door, leaf]) expect(part.quaternion.w).toBeCloseTo(1);
  });

  it('shows the whole printer at first and its panel close by', () => {
    const { rig, machine } = printer();
    const eye = new PerspectiveCamera(36, 1.5, 0.05, 50);
    const at = (x: number, y: number, z: number) => {
      eye.updateMatrixWorld(true);
      const { x: across, y: up } = machine.localToWorld(new Vector3(x, y, z)).project(eye);
      return new Vector2(across, up);
    };
    rig.pose(eye, 1.5);
    for (const [x, y] of [[-207, 0], [207, 0], [-207, 413], [207, 413]]) expect(at(x, y, 0).length()).toBeLessThan(1.4);
    expect(eye.position.z).toBeGreaterThan(-1.5);
    rig.look('panel');
    rig.pose(eye, 1.5);
    expect(at(-144.9, 372.4, 139.9).length()).toBeLessThan(0.4);
    expect(eye.position.distanceTo(machine.localToWorld(new Vector3(-144.9, 372.4, 139.9)))).toBeLessThan(0.25);
  });

  it('turns round on its table to show its back, and stands straight again when left', () => {
    const { rig, scene, settle } = printer();
    rig.turn(Math.PI / 0.009, 0);
    settle(SHUT);
    expect(Math.cos(scene.rotation.y)).toBeCloseTo(-1, 2);
    expect(scene.getObjectByName('cable_mains')!.visible).toBe(false);
    rig.leave();
    settle(SHUT);
    expect(Math.cos(scene.rotation.y)).toBeCloseTo(1, 2);
  });
});
