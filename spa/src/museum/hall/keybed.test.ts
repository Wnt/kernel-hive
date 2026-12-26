import { BoxGeometry, Group, Mesh, MeshStandardMaterial, Ray, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { KeyBed, KeyBeds } from './keybed';

/** A phone as blender/hq makes them: keys 9 mm apart under an empty node, and a stick beside them. */
function phone(others = 0) {
  const model = new Group();
  const machine = new Group();
  machine.scale.setScalar(0.001);
  const keys = new Group();
  keys.name = 'keys';
  const screen = new Mesh(new BoxGeometry(60, 1, 20), new MeshStandardMaterial());
  screen.name = 'screen';
  screen.position.set(20, 20, -30);
  const material = new MeshStandardMaterial();
  ['key_a', 'key_shift_l', 'key_k1', 'key_joy'].forEach((name, i) => {
    const key = new Mesh(new BoxGeometry(8, 2, 8), material);
    key.name = name;
    key.position.set(i * 9 + (name === 'key_joy' ? 10 : 0), 12, 0);
    key.userData.hq = JSON.stringify({
      press: [0, -0.7, 0],
      ...(name === 'key_joy' && { tilt: { up: [1, 0, 0, -10], down: [1, 0, 0, 10], left: [0, 0, 1, 10], right: [0, 0, 1, -10] } }),
    });
    keys.add(key);
  });
  for (let i = 0; i < others; i += 1) {
    const key = new Mesh(new BoxGeometry(8, 2, 8), material);
    key.name = `key_o${i}`;
    key.userData.hq = JSON.stringify({ press: [0, -0.7, 0] });
    key.position.set(9, 12, 0);
    keys.add(key);
  }
  const body = new Mesh(new BoxGeometry(90, 11, 40), new MeshStandardMaterial());
  body.position.set(18, 5.5, 0);
  const charger = new Mesh(new BoxGeometry(10, 10, 10), new MeshStandardMaterial());
  charger.position.set(-90, 5, 0);
  machine.add(keys, screen, body, charger);
  model.add(machine);
  model.position.set(3, 0.7, -2);
  model.rotation.y = 0.8;
  model.updateMatrixWorld(true);
  const bed = KeyBed.of(model)!;
  const joined = machine.children[4] as Mesh;
  const node = (name: string) => model.getObjectByName(name) as Mesh<BoxGeometry, MeshStandardMaterial>;
  /** From above on a point given in the model's millimetres. */
  const above = (x: number, z: number) => new Ray(new Vector3(x, 300, z).applyMatrix4(machine.matrixWorld), new Vector3(0, -1, 0));
  return { model, bed, joined, node, above };
}
const STICK = 37;

describe('the keys on a model', () => {
  it('go by the names of the drawing', () => {
    expect(phone().bed.ids).toEqual(['a', 'shift.l', 'k1', 'joy.u', 'joy.d', 'joy.l', 'joy.r', 'joy.c']);
  });

  it('have the cradle\'s HotSync button among them, and no other button', () => {
    const { model, node } = phone();
    const machine = node('key_a').parent!.parent!;
    const [sync, eject] = ['button_hotsync', 'button_eject'].map((name) => {
      const button = new Mesh(new BoxGeometry(8, 2, 8), new MeshStandardMaterial());
      button.name = name;
      button.position.set(9, 4, name === 'button_eject' ? 60 : 30);
      button.userData.hq = JSON.stringify({ press: [0, -0.8, 0], of: 'cables' });
      return button;
    });
    machine.children.unshift(sync);
    sync.parent = machine;
    machine.add(eject);
    const bed = KeyBed.of(model)!;
    expect(bed.ids).toContain('hotsync');
    expect(bed.ids).not.toContain('button.eject');
    const down = new Ray(new Vector3(9, 300, 30).applyMatrix4(machine.matrixWorld), new Vector3(0, -1, 0));
    expect(bed.at(down, 0.5)).toBe('hotsync');
  });

  it('are found where they are', () => {
    const { bed, above } = phone();
    expect([0, 9, 18].map((x) => bed.at(above(x, 0), 0.5))).toEqual(['a', 'shift.l', 'k1']);
  });

  it('gives a finger the nearest key, and nothing further away', () => {
    const { bed, above } = phone();
    expect(bed.at(above(-5.5, 0), 0.8)).toBeNull();
    expect(bed.at(above(-5.5, 0), 2.5)).toBe('a');
    expect(bed.at(above(-9, 0), 2.5)).toBeNull();
    expect(bed.touches(above(-9, 0))).toBe(true);
    // The charger beside it is not the phone.
    expect(bed.touches(above(-90, 0))).toBe(false);
  });

  it('takes a push on the stick, or just beside it, as that way', () => {
    const { bed, above } = phone();
    expect([[0, 0], [-5, 0], [5, 0], [0, -5], [0, 5]].map(([x, z]) => bed.at(above(STICK + x, z), 0.5)))
      .toEqual(['joy.c', 'joy.l', 'joy.r', 'joy.u', 'joy.d']);
  });

  it('are drawn together at rest, and one that is down on its own', () => {
    const { bed, joined, node } = phone();
    const before = Array.from(joined.geometry.index!.array);
    expect(['key_a', 'key_k1'].map((name) => node(name).visible)).toEqual([false, false]);
    const down = new Map([['k1', 1]]);
    expect(bed.update(1, down)).toBe(true);
    expect([node('key_k1').visible, node('key_a').visible]).toEqual([true, false]);
    expect(node('key_k1').position.y).toBeCloseTo(11.3);
    expect(node('key_k1').material.color.getHexString()).toBe('7fa9dc');
    expect(node('key_a').material.color.getHexString()).toBe('ffffff');
    const { index } = joined.geometry;
    // Of the third key nothing is left in the joined shape; the others are untouched.
    expect(new Set(Array.from(index!.array).slice(72, 108)).size).toBe(1);
    expect(Array.from(index!.array).slice(0, 72)).toEqual(before.slice(0, 72));
    expect(bed.update(1, down)).toBe(false);
    bed.update(1, new Map());
    expect(node('key_k1').visible).toBe(false);
    expect(Array.from(index!.array)).toEqual(before);
  });

  it('goes on finding the way of a stick from far beside it', () => {
    const { bed, above } = phone();
    expect(bed.at(above(STICK - 30, 2), Infinity, 'joy')).toBe('joy.l');
  });

  it('shows the key under a finger large above it, within the ends of the keyboard, and takes it away', () => {
    const { model, node } = phone();
    const beds = new KeyBeds(() => {});
    beds.prepare(model);
    beds.use(model);
    const inKeys = () => node('key_a').parent!.children.length;
    const before = inKeys();
    beds.press(new Map([['a', 1]]), new Set(['a']));
    beds.press(new Map());
    for (let i = 0; i < 4; i += 1) beds.update(1 / 60);
    const large = node('key_a').parent!.children[before];
    expect(large.scale.x).toBeGreaterThan(1.5);
    expect(large.position.z).toBeLessThan(-8);
    expect(large.position.x - 4 * large.scale.x).toBeGreaterThanOrEqual(-4.001);
    for (let i = 0; i < 30; i += 1) beds.update(1 / 60);
    expect(inKeys()).toBe(before);
  });

  it('measures only the keys of a keyboard for a picture they are to fill', () => {
    const { bed, model } = phone(30);
    const wide = (points: Vector3[]) => {
      const x = points.map((point) => model.worldToLocal(point.clone()).x);
      return Math.max(...x) - Math.min(...x);
    };
    expect(wide(bed.corners(true))).toBeCloseTo(0.0444, 2);
    expect(wide(bed.corners())).toBeCloseTo(0.09, 2);
    // A few buttons are large enough: the whole device stays in the picture.
    const device = phone();
    expect(wide(device.bed.corners(true).map((point) => model.localToWorld(device.model.worldToLocal(point))))).toBeCloseTo(0.09, 2);
  });

  it('leans the stick the way it is pushed, and back', () => {
    const { bed, node } = phone();
    bed.update(1, new Map([['joy.r', 1]]));
    expect(new Vector3(0, 1, 0).applyQuaternion(node('key_joy').quaternion).x).toBeCloseTo(Math.sin(Math.PI / 18));
    expect(node('key_joy').position.y).toBeCloseTo(12);
    bed.update(1, new Map());
    expect(node('key_joy').quaternion.w).toBeCloseTo(1);
    bed.update(1, new Map([['joy.c', 1]]));
    expect(node('key_joy').position.y).toBeCloseTo(11.3);
  });

  it('shows a tap that was over before the next picture, all the way down', () => {
    const { model, node } = phone();
    const beds = new KeyBeds(() => {});
    beds.prepare(model);
    beds.use(model);
    beds.press(new Map([['a', 1]]));
    beds.press(new Map());
    const heights = Array.from({ length: 30 }, () => {
      beds.update(1 / 60);
      return node('key_a').position.y;
    });
    expect(Math.min(...heights)).toBeCloseTo(11.3);
    expect(node('key_a').visible).toBe(false);
  });

  it('come up when one goes to another machine', () => {
    const { model, node } = phone();
    const beds = new KeyBeds(() => {});
    beds.prepare(model);
    expect(beds.ready).toBe(false);
    expect([beds.has(model), beds.has(new Group())]).toEqual([true, false]);
    expect(beds.use(model)!.corners().length).toBeGreaterThan(4 * 8);
    expect(beds.ready).toBe(true);
    beds.press(new Map([['a', 1]]));
    beds.update(1);
    expect(beds.use(new Group())).toBeNull();
    expect(node('key_a').visible).toBe(false);
  });
});

/** A round button with its picture printed on it, as a loader makes it of two materials, in a cradle. */
function printed() {
  const model = new Group();
  const machine = new Group();
  const keys = new Group();
  const key = new Group();
  key.name = 'key_memo';
  key.position.set(4, 2, 0);
  key.userData.hq = JSON.stringify({ press: [0, -0.6, 0] });
  const print = new Mesh(new BoxGeometry(6, 0.1, 6), new MeshStandardMaterial({ transparent: true }));
  const cap = new Mesh(new BoxGeometry(8, 1, 8), new MeshStandardMaterial());
  key.add(print, cap);
  keys.add(key);
  const cradle = new Group();
  cradle.name = 'cables';
  cradle.add(new Mesh(new BoxGeometry(400, 4, 400), new MeshStandardMaterial()));
  machine.add(keys, new Mesh(new BoxGeometry(40, 3, 40), new MeshStandardMaterial()), cradle);
  model.add(machine);
  return { bed: KeyBed.of(model)!, print, cap };
}

describe('a button with a print of its own', () => {
  it('goes down with the print on it', () => {
    const { bed, print, cap } = printed();
    expect(bed.ids).toEqual(['memo']);
    expect([print.visible, cap.visible]).toEqual([true, false]);
    bed.update(1, new Map([['memo', 1]]));
    expect(cap.visible).toBe(true);
    expect(cap.position.y).toBeCloseTo(1.4);
    expect(print.position.y).toBeCloseTo(1.4);
    bed.update(1, new Map());
    expect(print.position.y).toBeCloseTo(2);
  });

  it('is in a case that ends where the cradle begins', () => {
    const { bed } = printed();
    expect(bed.touches(new Ray(new Vector3(18, 50, 0), new Vector3(0, -1, 0)))).toBe(true);
    expect(bed.touches(new Ray(new Vector3(100, 50, 0), new Vector3(0, -1, 0)))).toBe(false);
  });
});
