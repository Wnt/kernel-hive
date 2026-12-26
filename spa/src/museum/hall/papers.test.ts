import { Group, Matrix4, PerspectiveCamera, Ray, Vector3 } from 'three';
import { describe, expect, it, vi } from 'vitest';
import { Bundle } from './bundle';
import { LooseSheets } from './loose';
import type { Cloth } from './cloth';
import type { Pages } from './pages';
import { carried, IN_BIN, ON_GLASS, ON_TABLE, outOfPrinter, SLOT_Z } from './printerParts';
import type { Leaf, Sheet } from './sheet';

const pages = { print: vi.fn() } as unknown as Pages;
const leaf = (key: string, sides = 1): Leaf => ({ key, pages: Array.from({ length: sides }, (_, i) => `/${key}/${i}`), words: key });
const settle = (thing: { update: (dt: number) => boolean }, most = 5) => {
  let t = 0;
  while (t < most && thing.update(1 / 60)) t += 1 / 60;
  return t;
};

/** The printer's bin and table, a tenth of a metre off the hall's middle. */
function bin() {
  const root = new Group();
  root.scale.setScalar(0.001);
  root.position.set(0.1, 0, 0);
  root.updateMatrixWorld(true);
  const loose = new LooseSheets(root, pages, {
    bin: { lying: IN_BIN, most: 6, untidy: 0.35, printed: 2 }, pile: { lying: ON_TABLE, most: 5, untidy: 1, printed: 2 },
  }, outOfPrinter, SLOT_Z);
  /** From an eye before the printer to a point of it, in its own millimetres. */
  const ray = (x: number, y: number, z: number) => {
    const eye = new Vector3(0.1, 0.75, 1.3);
    return new Ray(eye, root.localToWorld(new Vector3(x, y, z)).sub(eye).normalize());
  };
  return { loose, ray, root };
}

describe('sheets in the bin', () => {
  it('are carried from the table before the printer or over it, not through it', () => {
    const eye = { y: 0.6, z: 0.8 };
    expect(carried('bin', { y: 100, z: 200 }, eye)).toBe(0);
    expect(carried('pile', { y: 1, z: 397 }, eye)).toBe(0);
    expect(carried('pile', { y: 460, z: 0 }, eye)).toBe(0);
    for (const [y, z] of [[100, 300], [200, 200], [350, 60]]) {
      const by = carried('pile', { y, z }, eye);
      expect(z + eye.z * by >= 389.9 || y + eye.y * by >= 449.9).toBe(true);
    }
  });

  it('lie on top of their pile once they were the last to be read', () => {
    const { loose } = bin();
    const [a, b, c] = [leaf('a'), leaf('b'), leaf('c')];
    loose.lay({ bin: [], pile: [a, b, c] });
    loose.raise('c');
    loose.lay({ bin: [], pile: [a, b, c] });
    expect(loose.asTaken([a, b, c]).map(({ key }) => key)).toEqual(['c', 'a', 'b']);
  });

  it('are drawn out one by one and fall on the table', () => {
    const { loose, ray, root } = bin();
    const [one, two] = [leaf('one'), leaf('two')];
    loose.lay({ bin: [one, two], pile: [] });
    expect(loose.update(1 / 60)).toBe(false);
    expect(loose.grab(ray(-28, 268, 240))).toBe(true);
    for (let i = 0; i <= 40; i += 1) {
      loose.drag(ray(-28 + i, 268 - i * 5, 240));
      loose.update(1 / 60);
    }
    const drawn = loose.letGo();
    expect(drawn).toMatchObject({ key: 'one', pile: 'bin' });
    expect(drawn!.far).toBeGreaterThan(90);
    loose.lay({ bin: [two], pile: [one] });
    const took = settle(loose);
    expect(took).toBeGreaterThan(0.4);
    expect(took).toBeLessThan(2.2);
    const lies = root.worldToLocal(new Vector3().setFromMatrixPosition(loose.places().get('one')!.at));
    expect(lies.distanceTo(new Vector3(...ON_TABLE.at))).toBeLessThan(15);
    expect(loose.shapesOf('bin')).toHaveLength(1);
  });

  it('come out of the printer and lie down in the bin', () => {
    const { loose } = bin();
    loose.lay({ bin: [leaf('old')], pile: [] });
    loose.lay({ bin: [leaf('new'), leaf('old')], pile: [] }, 'new');
    const took = settle(loose);
    expect(took).toBeGreaterThan(1.1);
    expect(took).toBeLessThan(3.2);
  });

  it('are gone while they are in the hands', () => {
    const { loose, ray } = bin();
    loose.lay({ bin: [leaf('one')], pile: [] });
    loose.hide(['one']);
    expect(loose.grab(ray(-28, 268, 240))).toBe(false);
    loose.comeBack(new Map([['one', { at: new Matrix4().setPosition(0, 0.8, 0.8), turned: false }]]));
    expect(loose.shapesOf('bin')).toHaveLength(1);
    expect(settle(loose)).toBeGreaterThan(0.4);
  });
});

describe('papers put down', () => {
  it('fall in order without going through each other, and lie as they were held', () => {
    const { loose, root } = bin();
    const leaves = [leaf('a', 2), leaf('b'), leaf('c')];
    loose.lay({ bin: [], pile: leaves });
    const camera = new PerspectiveCamera(36, 1.6, 0.05, 50);
    camera.position.set(0.1, 0.75, 1.3);
    camera.lookAt(0.1, 0.2, 0);
    camera.updateMatrixWorld(true);
    const held = new Bundle(pages);
    new Group().add(held.group);
    const lift = () => {
      held.show(leaves, loose.places());
      loose.hide(leaves.map(({ key }) => key));
      held.hold(camera);
      settle(held);
    };
    lift();
    held.turn();
    settle(held);
    loose.comeBack(held.places());
    held.show([]);
    const cloth = (key: string) => (loose as unknown as { items: Map<string, { sheet: { cloth: Cloth } }> }).items.get(key)!.sheet.cloth;
    let [t, low] = [0, Infinity];
    while (loose.update(1 / 33) && t < 4) {
      t += 1 / 33;
      const [b, c] = [cloth('b'), cloth('c')];
      const middle = Math.floor(b.at.length / 6) * 3;
      const over = [0, 1, 2].reduce((sum, k) => sum + (b.at[middle + k] - c.at[middle + k]) * c.normals[middle + k], 0);
      low = Math.min(low, over);
    }
    expect(low).toBeGreaterThan(0.2);
    expect(t).toBeLessThan(2.3);
    expect(loose.places().get('a')!.turned).toBe(true);
    expect(Math.min(...cloth('a').at.filter((_, i) => i % 3 === 1))).toBeGreaterThan(0);
    expect(root.children).toHaveLength(3);
    // Taken up again, one reads the front.
    lift();
    expect(held.places().get('a')!.turned).toBe(false);
  });
});

describe('the glass of the scanner', () => {
  it('has a sheet on the side that was up, turned over on its way there and back', () => {
    const root = new Group();
    root.updateMatrixWorld(true);
    const loose = new LooseSheets(root, pages, {
      pile: { lying: ON_TABLE, most: 5, untidy: 0, printed: 2 }, glass: { lying: ON_GLASS, most: 1, untidy: 0, printed: 1, down: true, spin: Math.PI / 2 },
    }, (at, i, high) => outOfPrinter(at, i, high, true));
    const [a, b] = [leaf('a'), leaf('b')];
    const { items } = loose as unknown as { items: Map<string, { sheet: Sheet }> };
    const spread = () => {
      const { at } = items.get('a')!.sheet.cloth;
      const range = (k: number) => { const all = at.filter((_, i) => i % 3 === k); return Math.round(Math.max(...all) - Math.min(...all)); };
      return [range(0), range(1), range(2)];
    };
    loose.lay({ pile: [a, b], glass: [] });
    loose.lay({ pile: [b], glass: [a] });
    let high = 0;
    for (let i = 0; i < 20; i += 1) { loose.update(1 / 60); high = Math.max(high, ...items.get('a')!.sheet.cloth.at); }
    expect(high).toBeLessThan(700);
    expect(settle(loose)).toBeLessThan(2);
    expect(loose.places().get('a')!.turned).toBe(true);
    expect(spread()).toEqual([297, 0, 210]);
    loose.lay({ pile: [a, b], glass: [] });
    expect(settle(loose)).toBeLessThan(2.5);
    expect(loose.places().get('a')!.turned).toBe(false);
    expect(spread()).toEqual([210, 0, 297]);
  });
});

describe('a bundle in the hands', () => {
  const camera = new PerspectiveCamera(36, 0.46, 0.05, 50);
  camera.updateMatrixWorld(true);
  const at = (x: number, y: number) => new Ray(new Vector3(), new Vector3(x, y, -500).normalize());
  function bundle(...leaves: Leaf[]) {
    const held = new Bundle(pages);
    new Group().add(held.group);
    held.show(leaves);
    held.hold(camera);
    settle(held);
    return held;
  }
  const draw = (held: Bundle, dx: number) => {
    held.grab(at(0, 0));
    for (let i = 1; i <= 20; i += 1) { held.drag(at((dx * i) / 20, 0)); held.update(1 / 60); }
    return held.letGo();
  };

  it('gives the next sheet when the top one is drawn aside, and brings it back', () => {
    const held = bundle(leaf('a'), leaf('b'), leaf('c'));
    expect(draw(held, -50)).toBe(1);
    expect(held.step(1)).toBe(true);
    expect(settle(held)).toBeLessThan(2);
    expect(held.leaf?.key).toBe('b');
    expect(draw(held, -8)).toBe(0);
    settle(held);
    expect(draw(held, 60)).toBe(-1);
    held.step(-1);
    settle(held);
    expect(held.leaf?.key).toBe('a');
    // Before the first there is none.
    expect(draw(held, 60)).toBe(0);
  });

  it('turns a sheet with two sides over and comes to rest', () => {
    const held = bundle(leaf('a', 2), leaf('b'));
    expect(held.turn()).toBe(true);
    const took = settle(held);
    expect(took).toBeGreaterThan(0.5);
    expect(took).toBeLessThan(2);
    held.step(1);
    expect(held.turn()).toBe(false);
  });

  it('draws each sheet over those that lie under it, however they bend', () => {
    const held = bundle(leaf('a'), leaf('b'), leaf('c'), leaf('d'));
    const order = () => new Map((held as unknown as { slots: { i: number; sheet: Sheet }[] }).slots.filter(({ sheet }) => sheet.group.visible)
      .map(({ i, sheet: { meshes } }) => [held.leaves[i].key, meshes.map(({ renderOrder }) => renderOrder)]));
    const over = (one: string, other: string) => expect(Math.min(...order().get(one)!)).toBeGreaterThan(Math.max(...order().get(other)!));
    over('a', 'b');
    over('b', 'c');
    held.step(1);
    held.step(1);
    // The ones on their way aside pass over the rest, the last one on top.
    over('b', 'a');
    over('a', 'c');
    over('c', 'd');
  });
});

describe('a paper guide', () => {
  it('has its first page on top, also when the last ones come after two blank leaves', () => {
    const root = new Group();
    const loose = new LooseSheets(root, pages, {
      desk: { lying: { at: [0, 1.2, 0], dip: 0, size: [148, 210] }, most: 3, untidy: 0.5, printed: 1, bound: true },
    }, () => {});
    loose.lay({ desk: ['1', '2'].map((key) => leaf(key, 0)) });
    loose.lay({ desk: ['1', '2', '3', '4'].map((key) => leaf(key)) });
    const high = (key: string) => new Vector3().setFromMatrixPosition(loose.places().get(key)!.at).y;
    expect(high('1')).toBeGreaterThan(high('2'));
    expect(high('2')).toBeGreaterThan(high('3'));
  });
});
