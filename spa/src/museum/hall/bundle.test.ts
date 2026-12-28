import { Group, PerspectiveCamera, Vector3 } from 'three';
import { expect, it, vi } from 'vitest';
import { Bundle } from './bundle';
import { Loupe } from './loupe';
import type { Pages } from './pages';

vi.stubGlobal('window', { matchMedia: () => ({ matches: true }) });

/** Where on a page 844 by 390 the head and the foot of a guide are, over a machine whose picture is moved up by `down` of its height. */
function edges(zoom: number, down: number, y: number) {
  const bundle = new Bundle({ of: () => null, print: () => null, side: () => null } as unknown as Pages);
  new Group().add(bundle.group);
  Object.assign(bundle, { leaves: [{ key: 'a', pages: [], words: '' }] });
  const camera = new PerspectiveCamera(50, 844 / 390, 0.05, 100);
  const loupe = Object.assign(new Loupe(), { zoom, y });
  loupe.frame(camera, 844, 390, [0, down]);
  camera.updateMatrixWorld();
  bundle.hold(camera, [0, down]);
  return [148.5, -148.5].map((at) => Math.round(((1 - bundle.desk.localToWorld(new Vector3(0, at, 0)).project(camera).y) / 2) * 390));
}

it('a page over a machine is read from its head to its foot, whatever keyboard lies under it', () => {
  for (const down of [0, 238 / 2 / 390]) {
    expect(edges(1, down, 0.5)).toEqual([12, 378]);
    expect(edges(2, down, 0.25)[0]).toBe(23);
    expect(edges(2, down, 0.75)[1]).toBe(367);
  }
});
