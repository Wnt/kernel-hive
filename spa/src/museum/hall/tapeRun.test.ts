import { BoxGeometry, Mesh, MeshStandardMaterial, Object3D } from 'three';
import { expect, test } from 'vitest';
import type { Panel } from './lightPanels';
import { TapeRun, tapePath, type Runs } from './tapeRun';

const RUNS: Runs = {
  reel: [146, 1485], packs: [112, 88], outer: [157, 1313, 24], idler: [108, 1286, 15], guide: [75, 1315, 17], head: [30, 1301.5],
  column: [123, 181], span: [1255, 178], wide: 12.7, edge: 1.8,
};
const far = ([x, y]: number[], [a, b]: number[]) => Math.hypot(x - a, y - b);

test('the tape goes round its rollers and hangs in both columns', () => {
  const path = tapePath(RUNS, [1 / 3, 2 / 3]);
  const [left, right] = [path.filter(([x]) => x < 0), path.filter(([x]) => x > 0)];
  expect(Math.min(...left.map(([, y]) => y))).toBeCloseTo(896, -0.5);
  expect(Math.min(...right.map(([, y]) => y))).toBeCloseTo(537, -0.5);
  // It touches the rollers and cuts through none.
  for (const [x, y, r] of [RUNS.outer, RUNS.idler, RUNS.guide]) {
    for (const side of [left, right]) expect(Math.min(...side.map((p) => far(p, [Math.sign(p[0]) * x, y])))).toBeCloseTo(r, 1);
  }
  // It comes from the inner side of each pack.
  expect(far(path[0], [-146, 1485])).toBeCloseTo(112);
  expect(path[0][0]).toBeGreaterThan(-146);
  expect(far(path[path.length - 1], [146, 1485])).toBeCloseTo(88);
  expect(path[path.length - 1][0]).toBeLessThan(146);
});

test('the mesh of the model is drawn anew only as the loops move', () => {
  const mesh = new Mesh(new BoxGeometry(400, 1300, 12), new MeshStandardMaterial());
  const node = new Object3D().add(mesh);
  node.name = 'tape_1';
  let loops: [number, number] | null = null;
  const panel: Panel = { play: () => false, isLit: () => false, loopsOf: () => loops };
  const run = new TapeRun(node, RUNS);
  const { geometry } = mesh;
  expect(run.show(panel)).toBe(false);
  loops = [0.3, 0.6];
  expect(run.show(panel)).toBe(true);
  expect(mesh.geometry).not.toBe(geometry);
  const made = mesh.geometry;
  expect(Object.keys(made.attributes).sort()).toEqual(['normal', 'position', 'uv']);
  expect(run.show(panel)).toBe(false);
  loops = [0.4, 0.6];
  expect(run.show(panel)).toBe(true);
  expect(mesh.geometry).toBe(made);
  expect([...made.attributes.position.array].every(Number.isFinite)).toBe(true);
});
