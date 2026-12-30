import { BoxGeometry, Group, Mesh, MeshStandardMaterial, Ray, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import type { LampWords } from '../../three/streamClient/lamps';
import { computer } from '../ibm7094/computer';
import { bringLamps, isLit, LiveParts, LIT_LAMPS } from './parts';

const said = (on: string[], open: string[] = []): LampWords => ({ by: 'qemu', has: ['hd', 'cd', 'caps'], on, open });

/** A small tower as blender/hq makes them, in millimetres: two lamps, a door, a tray behind it and the button of the tray. */
function tower(words: LampWords | null = null) {
  const model = new Group();
  const machine = new Group();
  machine.scale.setScalar(0.001);
  const flat = new MeshStandardMaterial();
  const add = (name: string, at: [number, number, number], size: [number, number, number], hq: object, material = new MeshStandardMaterial()) => {
    const mesh = new Mesh(new BoxGeometry(...size), material);
    mesh.name = name;
    mesh.position.set(...at);
    mesh.userData.hq = JSON.stringify(hq);
    machine.add(mesh);
    return mesh;
  };
  add('lamp_power', [0, 50, 200], [4, 4, 1], { on: '#00ff00' }, flat);
  add('lamp_hd', [10, 50, 200], [4, 4, 1], { on: '#ff0000' }, flat);
  add('door_front', [0, 100, 210], [150, 60, 4], { name: 'Front door', open: { axis: [0, 1, 0], deg: 90, time: 0.5 } });
  add('tray_cd', [0, 100, 200], [130, 10, 2], { name: 'CD-ROM tray', open: { move: [0, 0, 118], time: 1 }, behind: 'door_front' });
  add('door_arm', [70, 100, 205], [4, 4, 4], { name: 'Arm of the door', open: { axis: [0, 1, 0], deg: 155, time: 0.5 }, behind: 'door_front' });
  add('flap_door', [-60, 110, 213], [10, 10, 1], { name: 'Flap', open: { axis: [1, 0, 0], deg: 90, time: 0.5 }, rides: 'door_front' });
  add('lamp_cd', [50, 100, 202], [2, 2, 1], { on: '#0000ff', rides: 'tray_cd' });
  add('button_cd', [60, 20, 201], [10, 5, 2], { press: [0, 0, -1.2], works: 'tray_cd' });
  model.add(machine);
  model.position.set(2, 0.7, -1);
  model.rotation.y = 0.6;
  const parts = new LiveParts();
  const whose = {};
  parts.tell(whose, true, words);
  parts.prepare(model, whose, true);
  model.updateMatrixWorld(true);
  const lit = () => {
    const { index, drawRange, attributes: { color } } = (model.children.find(({ name }) => name === LIT_LAMPS) as Mesh).geometry;
    const drawn = [...index!.array].slice(0, drawRange.count);
    return [0, 36].map((corner) => (drawn.includes(corner) ? [color.getX(corner), color.getY(corner)] : null));
  };
  const node = (name: string) => model.getObjectByName(name)!;
  /** From the front, straight at a point given in millimetres. */
  const front = (x: number, y: number) => new Ray(
    new Vector3(x, y, 1000).applyMatrix4(machine.matrixWorld), new Vector3(0, 0, -1).transformDirection(machine.matrixWorld),
  );
  const wait = (seconds: number) => { for (let t = 0; t < seconds; t += 0.05) parts.update(0.05); };
  return { model, parts, whose, lit, node, front, wait };
}

describe('the lamps on a model', () => {
  it('are lit by what the machine does', () => {
    const { parts, whose, lit } = tower();
    expect(lit()).toEqual([[0, 1], null]);
    expect(parts.tell(whose, true, said(['hd']))).toBe(true);
    expect(lit()).toEqual([[0, 1], [1, 0]]);
    expect(parts.tell(whose, true, said(['hd', 'num']))).toBe(false);
    parts.tell(whose, true, null);
    expect(lit()).toEqual([[0, 1], null]);
  });

  it('are right on a model that comes after the words', () => {
    const { lit, wait, node } = tower(said(['hd'], ['cd']));
    expect(lit()[1]).toEqual([1, 0]);
    wait(2);
    expect(node('tray_cd').position.z).toBeCloseTo(318);
  });

  it('have the meanings of their names', () => {
    const on = { on: true, words: said(['cd', 'caps']) };
    for (const name of ['power', 'monitor', 'drive_power', 'supply_1', 'diag_2', 'link', 'cd', 'caps', 'drive']) expect(isLit(name, on), name).toBe(true);
    for (const name of ['hd', 'num', 'fault']) expect(isLit(name, on), name).toBe(false);
    expect([true, false].map((beat) => isLit('heartbeat', { ...on, beat }))).toEqual([true, false]);
    for (const name of ['ready_2', 'iom_ready', 'mmu_confidence_a4', 'lsi_run']) expect(isLit(name, on), name).toBe(true);
    expect(isLit('iom_power_off', on)).toBe(false);
    const busy = { on: true, words: said(['net']) };
    expect(['net', 'net_0', 'nic_active', 'lan_active_0', 'net_1', 'nic_active_1'].map((name) => isLit(name, busy)))
      .toEqual([true, true, true, true, false, false]);
    const code = Array.from({ length: 28 }, (_, i) => i).filter((i) => !isLit(`mp_${i}`, { ...on, model: 'star8010' }));
    expect(code).toEqual([13, 20, 27]); // the middle bars of the three noughts
    expect(isLit('power', { on: false, words: null })).toBe(false);
    expect(isLit('drive', { on: true, words: said([]) })).toBe(false);
    expect([['hd'], ['jaz']].map((busy) => isLit('drive', { on: true, words: said(busy), model: 'jaz1gb' }))).toEqual([false, true]);
    expect(isLit('run', { on: true, words: { ...said([]), has: ['run'] } })).toBe(false); // the machine knows better
  });

  it('follow a drive of their own on a box that stands beside the machine', () => {
    const lampOf = (box: string) => {
      const whole = new Group();
      const holder = Object.assign(new Group(), { name: `with ${box}` });
      holder.add(Object.assign(new Mesh(new BoxGeometry(1, 1, 1), new MeshStandardMaterial()), { name: 'lamp_drive' }));
      whole.add(holder);
      const parts = new LiveParts();
      const whose = {};
      parts.prepare(whole, whose, true, 'tdz2000');
      const drawn = () => (whole.children.find(({ name }) => name === LIT_LAMPS) as Mesh).geometry.drawRange.count > 0;
      return [['hd'], ['jaz'], ['hd', 'jaz'], []].map((on) => { parts.tell(whose, true, said(on)); return drawn(); });
    };
    expect(lampOf('jaz1gb')).toEqual([false, true, true, false]);
    expect(lampOf('jaz1gb_foot')).toEqual([false, true, true, false]);
    expect(lampOf('some_other_box')).toEqual([true, false, true, false]);
  });

  it('stand as in the photo on a machine that no station runs', () => {
    const fields = { mem: 36, tempi: 24, errori: 24, varie: 12, tel: 5, tel_fol: 6, caratteri: 46, registri: 68, nastri: 48, verde: 48, ciano: 20, grigio: 48, p: 8, lime: 66, alim: 13 };
    const names = Object.entries(fields).flatMap(([field, count]) => Array.from({ length: count }, (_, i) => `${field}_${i + 1}`));
    const lit = (model: string) => names.filter((name) => isLit(name, { on: false, words: null, model }));
    expect(lit('elea9003')).toHaveLength(41);
    expect(lit('besm6')).toEqual([]);
  });

  it('take the bit of a register that has their number', () => {
    const state = { on: true, words: { ...said([]), bits: { acc: 2 ** 48 + 2, brz1: 2 ** 31 } } };
    const names = ['acc_1', 'acc_2', 'acc_47', 'acc_48', 'brz1_31', 'brz1_1', 'rmr_1'];
    expect(names.filter((name) => isLit(name, state))).toEqual(['acc_1', 'acc_48', 'brz1_31']);
    expect(isLit('acc_1', { ...state, on: false })).toBe(false);
  });
});

describe('the levers of a machine that tells how its switches stand', () => {
  const words = (tw: number, on: string[] = []): LampWords => ({ by: 'x', has: ['lever_extend'], on, open: [], bits: { lever_tw: tw } });
  const panel = (said: LampWords | null) => {
    const model = new Group();
    for (const [name, hq] of Object.entries({
      lever_tw_0: { name: 'TEST WORD 0', open: { axis: [1, 0, 0], deg: -40, time: 0.1 } },
      lever_tw_3: { name: 'TEST WORD 3', open: { axis: [1, 0, 0], deg: -40, time: 0.1 } },
      lever_extend: { name: 'EXTEND', open: { axis: [1, 0, 0], deg: -40, time: 0.1 } },
      button_stop: { name: 'STOP', press: [0, 0, 0], tilt: { press: [1, 0, 0, 18] } },
    })) {
      const mesh = new Mesh(new BoxGeometry(3, 14, 3), new MeshStandardMaterial());
      mesh.name = name;
      mesh.userData.hq = JSON.stringify(hq);
      model.add(mesh);
    }
    const [parts, whose] = [new LiveParts(), {}];
    parts.tell(whose, true, said);
    parts.prepare(model, whose, true);
    const wait = () => { for (let i = 0; i < 10; i += 1) parts.update(0.05); };
    const turned = (name: string) => Math.round((model.getObjectByName(name)!.rotation.x * 180) / Math.PI) + 0; // no -0
    return { model, parts, whose, wait, turned };
  };

  it('stand so, also when a program sets them and on a model that comes later', () => {
    const { parts, whose, wait, turned } = panel(words(8));
    wait();
    expect(['lever_tw_0', 'lever_tw_3', 'lever_extend'].map(turned)).toEqual([0, -40, 0]);
    expect(parts.tell(whose, true, words(1, ['lever_extend']))).toBe(true);
    wait();
    expect(['lever_tw_0', 'lever_tw_3', 'lever_extend'].map(turned)).toEqual([-40, 0, -40]);
  });

  it('stay as the visitor threw them when the machine agrees', () => {
    const { model, parts, whose, wait, turned } = panel(words(0));
    parts.click(model, 'lever_tw_3');
    expect(parts.tell(whose, true, words(0))).toBe(false); // it has not heard of it yet
    wait();
    expect(parts.tell(whose, true, words(8))).toBe(false);
    wait();
    expect(turned('lever_tw_3')).toBe(-40);
  });

  it('spring back where they are buttons', () => {
    const { model, parts, wait, turned } = panel(null);
    parts.click(model, 'button_stop');
    for (let i = 0; i < 3; i += 1) parts.update(0.041);
    expect(turned('button_stop')).toBe(18);
    wait();
    expect(turned('button_stop')).toBe(0);
  });
});

describe('a model that takes the place of another', () => {
  it('has the lamps of that one, and keeps them when it goes', () => {
    const { model, parts, whose } = tower();
    const other = new Group();
    const machine = new Group();
    machine.name = 'machine';
    other.add(machine);
    bringLamps(model, other);
    expect(machine.children.map(({ name, visible }) => [name, visible])).toEqual([['lamp_power', true], ['lamp_hd', true], ['lamp_cd', true]]);
    expect((machine.children[0] as Mesh).geometry).not.toBe((model.getObjectByName('lamp_power') as Mesh).geometry);
    parts.prepare(other, whose, true);
    expect((other.getObjectByName(LIT_LAMPS) as Mesh).geometry.drawRange.count).toBe(36);
  });
});

describe('what opens on a model', () => {
  it('is hit where it is, the nearest first', () => {
    const { model, parts, front } = tower();
    expect([[0, 100], [60, 20], [60, 26], [0, 0]].map(([x, y]) => parts.hit(model, front(x, y))?.id))
      .toEqual(['door_front', 'button_cd', 'button_cd', undefined]);
    expect(parts.hit(model, front(0, 100))!.distance).toBeCloseTo(0.784);
  });

  it('is hit on a flap that lies within the box of the door it sits on', () => {
    const { model, parts, front } = tower();
    const door = model.getObjectByName('door_front') as Mesh;
    door.geometry.scale(1, 1, 8);
    expect(parts.hit(model, front(0, 100))?.id).toBe('door_front');
    expect(parts.hit(model, front(-60, 110))?.id).toBe('flap_door');
  });

  it('opens what is before it first, and shuts in the other order', () => {
    const { model, parts, node, wait } = tower();
    const at = () => [Math.round(node('tray_cd').position.z), Math.round((node('door_front').rotation.y * 180) / Math.PI)];
    expect(parts.about(model, 'button_cd')).toEqual({ name: 'CD-ROM tray', open: true, moves: true });
    parts.click(model, 'button_cd');
    wait(0.3);
    expect(at()[0]).toBe(200);
    expect(at()[1]).toBeGreaterThan(20);
    wait(2);
    expect(at()).toEqual([318, 90]);
    expect(parts.about(model, 'tray_cd')).toEqual({ name: 'CD-ROM tray', open: false, moves: true });
    parts.click(model, 'door_front');
    wait(0.3);
    expect(at()[1]).toBe(90);
    wait(2);
    expect(at()).toEqual([200, 0]);
    expect(parts.update(0.05)).toEqual({ moved: false, lit: false });
  });

  it('takes the lamps on it along', () => {
    const { model, parts, whose, node, wait } = tower(said(['cd']));
    const lamps = node('tray_cd').getObjectByName(LIT_LAMPS) as Mesh;
    expect(lamps.geometry.drawRange.count).toBe(36);
    const middle = () => { lamps.geometry.computeBoundingBox(); return lamps.localToWorld(lamps.geometry.boundingBox!.getCenter(new Vector3())); };
    const before = middle();
    parts.click(model, 'tray_cd');
    wait(3);
    expect(middle().distanceTo(before)).toBeCloseTo(0.118);
    parts.tell(whose, true, null);
    expect(lamps.geometry.drawRange.count).toBe(0);
  });

  it('goes along with the part it hangs on', () => {
    const { model, parts, node, front, wait } = tower();
    parts.click(model, 'door_front');
    wait(1);
    const flap = node('flap_door');
    expect(flap.parent).toBe(node('door_front'));
    const open = flap.getWorldPosition(new Vector3());
    parts.click(model, 'door_front');
    wait(1);
    expect(flap.getWorldPosition(new Vector3()).distanceTo(open)).toBeGreaterThan(0.05);
    expect(parts.hit(model, front(-60, 110))?.id).toBe('flap_door');
  });

  it('comes up again when it is a button', () => {
    const { model, parts, node, wait } = tower();
    parts.click(model, 'button_cd');
    parts.update(0.06);
    expect(node('button_cd').position.z).toBeLessThan(201);
    wait(1);
    expect(node('button_cd').position.z).toBe(201);
  });

  it('moves with the machine, which leaves alone what the visitor did', () => {
    const { model, parts, whose, node, wait } = tower();
    parts.click(model, 'tray_cd');
    wait(2);
    parts.tell(whose, true, said(['hd']));
    wait(2);
    expect(node('tray_cd').position.z).toBeCloseTo(318);
    parts.tell(whose, true, said([], ['cd']));
    parts.tell(whose, true, said([]));
    wait(2);
    expect(node('tray_cd').position.z).toBeCloseTo(200);
    parts.click(model, 'tray_cd');
    wait(2);
    parts.shut(whose);
    expect(node('tray_cd').position.z).toBe(200);
  });

  it('goes with its machine', () => {
    const { model, parts, whose } = tower();
    parts.forgetMachine({});
    expect(parts.has(model)).toBe(true);
    parts.tell(whose, true, said(['hd']));
    parts.forgetMachine(whose);
    expect(parts.has(model)).toBe(false);
    expect(parts.tell(whose, true, said(['hd']))).toBe(false);
  });

  it('a door and its arm move with one press on either', () => {
    const { parts, whose, node, wait } = tower();
    const turned = () => ['door_front', 'door_arm'].map((name) => Math.round((2 * Math.acos(Math.min(1, node(name).quaternion.w)) * 180) / Math.PI));
    const { live } = [...(parts as unknown as { made: Map<unknown, { machine: object; live: { click(id: string): void } }> }).made.values()].find(({ machine }) => machine === whose)!;
    live.click('door_front');
    wait(2);
    expect(turned()).toEqual([90, 155]);
    live.click('door_arm');
    wait(2);
    expect(turned()).toEqual([0, 0]);
  });
});

describe('what turns as the machine works', () => {
  it('goes as far as the panel says, and that is no motion of the hall', () => {
    const model = new Group();
    const roller = new Mesh(new BoxGeometry(1, 1, 1), new MeshStandardMaterial());
    roller.name = 'roller_platen';
    roller.userData.hq = JSON.stringify({ spins: [1, 0, 0] });
    model.add(roller);
    const lamp = new Mesh(new BoxGeometry(1, 1, 1), new MeshStandardMaterial());
    lamp.name = 'lamp_ready';
    model.add(lamp);
    const parts = new LiveParts();
    parts.prepare(model, {}, true, 'printer_ibm716');
    computer.lamps = new Uint32Array(96);
    computer.looks += 1;
    computer.lines += 3;
    const seen = Array.from({ length: 60 }, () => parts.update(0.05));
    expect(seen.some(({ lit }) => lit)).toBe(true);
    expect(seen.some(({ moved }) => moved)).toBe(false);
    expect(seen[seen.length - 1]).toEqual({ moved: false, lit: false });
    expect(roller.rotation.x).toBeCloseTo((3 * 25.4) / 6 / 32);
    computer.lamps = null;
  });
});
