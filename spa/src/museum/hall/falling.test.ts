import { Group, PerspectiveCamera, Ray, Raycaster, Vector2, Vector3 } from 'three';
import { describe, expect, it, vi } from 'vitest';
import { Bundle } from './bundle';
import { LooseSheets } from './loose';
import type { Pages } from './pages';
import { IN_BIN, ON_TABLE, outOfPrinter, SLOT_Z } from './printerParts';
import type { Leaf, Sheet } from './sheet';

const pages = { print: vi.fn() } as unknown as Pages;
const leaf = (key: string): Leaf => ({ key, pages: [key], words: key });

function hall() {
  const root = new Group();
  root.scale.setScalar(0.001);
  root.updateMatrixWorld(true);
  const loose = new LooseSheets(root, pages, {
    bin: { lying: IN_BIN, most: 6, untidy: 0.35, printed: 2 }, pile: { lying: ON_TABLE, most: 5, untidy: 1, printed: 2 },
  }, outOfPrinter, SLOT_Z);
  const camera = new PerspectiveCamera(36, 1.6, 0.05, 50);
  camera.position.set(0, 0.75, 1.3);
  camera.lookAt(0, 0.2, 0);
  camera.updateMatrixWorld(true);
  return { loose, camera };
}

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
        if (far[i] < Math.min(...far.slice(0, i)) - 0.0002) wrong += 1;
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

  it('what is put on the table last lies on top there, and is taken up so', () => {
    const { loose } = hall();
    const [a, b, c] = ['3', '2', '1'].map(leaf);
    loose.lay({ bin: [a, b, c], pile: [] });
    loose.lay({ bin: [b, c], pile: [a] });
    loose.lay({ bin: [], pile: [a, b, c] });
    expect(loose.asTheyLie([a, b, c], 'pile')).toEqual([b, c, a]);
  });
});
