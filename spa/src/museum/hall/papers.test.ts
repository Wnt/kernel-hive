import { Group, Matrix4, PerspectiveCamera, Ray, Vector3 } from 'three';
import { describe, expect, it, vi } from 'vitest';
import { Bundle } from './bundle';
import { LooseSheets } from './loose';
import type { Pages } from './pages';
import { IN_BIN, ON_TABLE, outOfPrinter, SLOT_Z } from './printerParts';
import type { Leaf } from './sheet';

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
    expect(took).toBeLessThan(3.2);
    const lies = root.worldToLocal(new Vector3().setFromMatrixPosition(loose.placeOf('one')!));
    expect(lies.distanceTo(new Vector3(...ON_TABLE.at))).toBeLessThan(15);
    expect(loose.shapesOf('bin')).toHaveLength(1);
  });

  it('come out of the printer and lie down in the bin', () => {
    const { loose } = bin();
    loose.lay({ bin: [leaf('old')], pile: [] });
    loose.lay({ bin: [leaf('new'), leaf('old')], pile: [] }, 'new');
    const took = settle(loose);
    expect(took).toBeGreaterThan(1.1);
    expect(took).toBeLessThan(3.5);
  });

  it('are gone while they are in the hands', () => {
    const { loose, ray } = bin();
    loose.lay({ bin: [leaf('one')], pile: [] });
    loose.hide(['one']);
    expect(loose.grab(ray(-28, 268, 240))).toBe(false);
    loose.comeBack(new Map([['one', new Matrix4().setPosition(0, 0.8, 0.8)]]));
    expect(loose.shapesOf('bin')).toHaveLength(1);
    expect(settle(loose)).toBeGreaterThan(0.4);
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
});
