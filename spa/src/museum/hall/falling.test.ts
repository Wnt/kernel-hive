import { Group, PerspectiveCamera, Ray, Raycaster, Vector2, Vector3 } from 'three';
import { describe, expect, it, vi } from 'vitest';
import { Bundle } from './bundle';
import { LooseSheets } from './loose';
import type { Pages } from './pages';
import { IN_BIN, ON_TABLE, outOfPrinter, SLOT_Z } from './printerParts';
import type { Leaf, Sheet } from './sheet';

const pages = { print: vi.fn() } as unknown as Pages;
const leaf = (key: string): Leaf => ({ key, pages: [key], words: key });

/** The whole printer on a desk, and on a phone held upright. */
const EYES = { desk: [0, 0.75, 1.3, 36], phone: [0.02, 0.62, 1.75, 40] } as const;

function hall(eye: keyof typeof EYES = 'desk') {
  const root = new Group();
  root.scale.setScalar(0.001);
  root.updateMatrixWorld(true);
  const loose = new LooseSheets(root, pages, {
    bin: { lying: IN_BIN, most: 6, untidy: 0.35, printed: 2 }, pile: { lying: ON_TABLE, most: 5, untidy: 1, printed: 2 },
  }, outOfPrinter, SLOT_Z);
  const [x, y, z, wide] = EYES[eye];
  const camera = new PerspectiveCamera(wide, eye === 'desk' ? 1.6 : 0.6, 0.05, 50);
  camera.position.set(x, y, z);
  camera.lookAt(0, 0.2, 0);
  camera.updateMatrixWorld(true);
  return { loose, camera };
}

/** The ray from the eye to a point on the printer, in millimetres. */
const rayTo = ({ position }: PerspectiveCamera, x: number, y: number, z: number) => new Ray(position.clone(), new Vector3(x, y, z).multiplyScalar(0.001).sub(position).normalize());

/** Lets all fall, and says at worst in how many of a hundred spots a lower sheet was seen before
 *  one that belongs over it. `keys`: from the top down. */
function worst(loose: LooseSheets<'bin' | 'pile'>, camera: PerspectiveCamera, keys: string[], hand = (_frame: number) => {}) {
  const { items } = loose as unknown as { items: Map<string, { sheet: Sheet }> };
  const rays = Array.from({ length: 24 * 16 }, (_, i) => {
    const ray = new Raycaster();
    ray.setFromCamera(new Vector2((i % 24) / 12 - 0.96, Math.floor(i / 24) / 8 - 0.94), camera);
    return ray;
  });
  let most = 0;
  for (let frame = 0; frame < 240 && loose.update(1 / 60); frame += 1) {
    hand(frame);
    if (frame % 6) continue;
    const meshes = keys.map((key) => {
      const { group, meshes: sides } = items.get(key)!.sheet;
      group.updateWorldMatrix(true, true);
      return [...sides];
    });
    let [both, wrong] = [0, 0];
    for (const ray of rays) {
      const far = meshes.map((sides) => ray.intersectObjects(sides, false)[0]?.distance).filter((by) => by !== undefined);
      for (let i = 1; i < far.length; i += 1) {
        both += 1;
        const deeper = Math.min(...far.slice(0, i)) - far[i];
        // What lies on the table under the bin is behind the printer, which is not here.
        if (deeper > 0.0002 && deeper < 0.1) wrong += 1;
      }
    }
    if (both) most = Math.max(most, (wrong / both) * 100);
  }
  return most;
}

describe('falling sheets', () => {
  it.each([['pile', 0], ['pile', 1], ['pile', 3], ['bin', 2]] as const)('put down on the %s after %i were leafed over, none shows through another', (pile, steps) => {
    const { loose, camera } = hall();
    const keys = ['5', '4', '3', '2', '1'];
    const leaves = keys.map(leaf);
    loose.lay({ bin: [], pile: [], [pile]: leaves });
    const held = new Bundle(pages);
    new Group().add(held.group);
    held.show(leaves, loose.places());
    loose.hide(keys);
    held.hold(camera);
    const rest = () => { for (let i = 0; i < 240 && held.update(1 / 60); i += 1); };
    rest();
    for (let i = 0; i < steps; i += 1) { held.step(1); rest(); }
    loose.comeBack(held.places());
    expect(worst(loose, camera, keys)).toBeLessThan(4);
  }, 30_000);

  it('a fresh one comes out over those in the bin', () => {
    const { loose, camera } = hall();
    loose.lay({ bin: ['2', '1'].map(leaf), pile: [] });
    loose.lay({ bin: ['3', '2', '1'].map(leaf), pile: [] }, '3');
    expect(worst(loose, camera, ['3', '2', '1'])).toBeLessThan(2);
  }, 30_000);

  it('one that still comes out can be taken hold of, and stays in the hand', () => {
    const { loose, camera } = hall();
    loose.lay({ bin: [], pile: [] });
    loose.lay({ bin: [leaf('1')], pile: [] }, '1');
    for (let i = 0; i < 40; i += 1) loose.update(1 / 60);
    const { items } = loose as unknown as { items: Map<string, { sheet: Sheet; does: string }> };
    const item = items.get('1')!;
    const middle = () => { const { at } = item.sheet.cloth; let z = 0; for (let i = 2; i < at.length; i += 3) z += at[i]; return z / (at.length / 3); };
    const was = middle();
    expect(item.does).toBe('feed');
    expect(loose.grab(rayTo(camera, -28, 290, 150))).toBe(true);
    for (let i = 0; i < 30; i += 1) loose.update(1 / 60);
    expect(Math.abs(middle() - was)).toBeLessThan(25);
    loose.letGo();
    for (let i = 0; i < 240 && loose.update(1 / 60); i += 1);
    expect(Math.abs(middle() - IN_BIN.at[2])).toBeLessThan(10);
  });

  it.each([[0, -60], [40, 80], [-80, 10]])('one drawn off the bin by %i, %i hides those under it', (dx, dy) => {
    const { loose, camera } = hall();
    const keys = ['3', '2', '1'];
    loose.lay({ bin: keys.map(leaf), pile: [] });
    const eye = camera.position;
    const ray = (by: number) => new Ray(eye.clone(), new Vector3((-28 + dx * by) / 1000, (268 + dy * by) / 1000, (225 + 60 * by) / 1000).sub(eye).normalize());
    expect(loose.grab(ray(0))).toBe(true);
    expect(worst(loose, camera, keys, (frame) => {
      if (frame < 90) loose.drag(ray(frame / 90));
      if (frame === 90) loose.letGo();
    })).toBeLessThan(4);
  }, 30_000);

  // The one that came along moves its sheets at once; the one in its own room asks the printer first.
  it.each([['desk', 0], ['desk', 12], ['phone', 0], ['phone', 12]] as const)('one taken from the bin goes over the rest of it and onto the table (%s, %i frames)', (eye, late) => {
    const { loose, camera } = hall(eye);
    const [a, b, c, d] = ['5', '4', '3', '2'].map(leaf);
    loose.lay({ bin: [a, b, c], pile: [d] });
    expect(loose.grab(rayTo(camera, -28, 268, 225))).toBe(true);
    for (const pile of [['5', '4', '3'], ['5', '2']]) {
      expect(worst(loose, camera, pile, (frame) => {
        if (frame < 40) loose.drag(rayTo(camera, -28, 268 - frame * 2, 225 + frame * 3));
        if (frame === 40) loose.letGo();
        if (frame === 40 + late) loose.lay({ bin: [b, c], pile: [a, d] });
      })).toBeLessThan(4);
      if (pile[1] === '2') break;
      loose.lay({ bin: [a, b, c], pile: [d] });
      for (let i = 0; i < 240 && loose.update(1 / 60); i += 1);
      expect(loose.grab(rayTo(camera, -28, 268, 225))).toBe(true);
    }
  }, 60_000);

  it.each([[-150, 0, -120], [-150, 0, 0], [120, 0, -150]])('one pushed over the table by %i, %i, %i does not fold', (dx, dy, dz) => {
    const { loose, camera } = hall('phone');
    loose.lay({ bin: [], pile: ['2', '1'].map(leaf) });
    const { cloth } = (loose as unknown as { items: Map<string, { sheet: Sheet }> }).items.get('2')!.sheet;
    // How much of its printed side is there to see, seen from the eye.
    const eye = camera.position.clone().multiplyScalar(1000);
    const seen = () => {
      let sum = 0;
      for (let i = 0; i < cloth.at.length; i += 3) {
        const to = eye.clone().sub(new Vector3().fromArray(cloth.at, i)).normalize();
        sum += Math.max(0, to.dot(new Vector3().fromArray(cloth.normals, i)));
      }
      return sum;
    };
    const flat = seen();
    expect(loose.grab(rayTo(camera, -150, 2, 500))).toBe(true);
    let least = Infinity;
    for (let frame = 0; frame < 60; frame += 1) {
      const by = Math.min(1, frame / 24);
      loose.drag(rayTo(camera, -150 + dx * by, 2 + dy * by, 500 + dz * by));
      loose.update(1 / 60);
      least = Math.min(least, seen() / flat);
    }
    expect(least).toBeGreaterThan(0.53);
  });

  it('what comes to the table lies on top there, and is taken up so', () => {
    const { loose } = hall();
    const [a, b, c] = ['3', '2', '1'].map(leaf);
    loose.lay({ bin: [a, b, c], pile: [] });
    loose.lay({ bin: [b, c], pile: [a] });
    loose.lay({ bin: [], pile: [a, b, c] });
    expect(loose.asTaken([a, b, c])).toEqual([b, c, a]);
  });

  it.each([true, false])('the sheet on top in the hands is on top on the table (the printer answers first: %s)', (first) => {
    const { loose } = hall();
    const [a, b, c] = ['3', '2', '1'].map(leaf);
    const { items } = loose as unknown as { items: Map<string, { high: number }> };
    loose.lay({ bin: [b, c], pile: [a] });
    if (first) loose.lay({ bin: [], pile: [a, b, c] });
    const taken = loose.asTaken([a, b, c]);
    loose.hide(taken.map(({ key }) => key));
    if (!first) loose.lay({ bin: [], pile: [a, b, c] });
    loose.comeBack(new Map());
    loose.lay({ bin: [], pile: [a, b, c] });
    expect([...items].sort((one, two) => two[1].high - one[1].high).map(([key]) => key)).toEqual(taken.map(({ key }) => key));
  });
});
