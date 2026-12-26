// How far it is to a wall. A Raycaster takes some 50 ms to go through the few hundred thousand
// faces of the rooms, too long for a view that turns. Faces baked one after another lie close
// together, so here whole runs of them are passed by with one look at the box round them.
import { Matrix4, Vector3, type BufferGeometry, type Mesh } from 'three';

/** Corners in a run: 32 faces. */
const RUN = 96;

/** The boxes round the runs of a shape's faces: least x, y, z and most x, y, z of each. */
const boxesOf = new WeakMap<BufferGeometry, Float32Array>();

function boxesRound({ index, attributes: { position } }: BufferGeometry) {
  const [at, corners] = [position.array, index?.array];
  const count = corners?.length ?? position.count;
  const boxes = new Float32Array(Math.ceil(count / RUN) * 6);
  for (let k = 0; k < boxes.length; k += 1) boxes[k] = k % 6 < 3 ? Infinity : -Infinity;
  for (let t = 0; t < count; t += 1) {
    const box = Math.floor(t / RUN) * 6;
    const i = (corners ? corners[t] : t) * 3;
    for (let axis = 0; axis < 3; axis += 1) {
      const v = at[i + axis];
      if (v < boxes[box + axis]) boxes[box + axis] = v;
      if (v > boxes[box + 3 + axis]) boxes[box + 3 + axis] = v;
    }
  }
  return boxes;
}

/** Whether a line gets into a box before `far`, a millimetre or so more or less.
 *  Along a side of the box a share is no number, and says nothing. */
function meets(boxes: Float32Array, box: number, start: number[], by: number[], far: number) {
  let [low, high] = [0, far];
  for (let axis = 0; axis < 3; axis += 1) {
    const one = (boxes[box + axis] - start[axis]) * by[axis];
    const other = (boxes[box + 3 + axis] - start[axis]) * by[axis];
    const [first, last] = one > other ? [other, one] : [one, other];
    if (first > low) low = first;
    if (last < high) high = last;
  }
  return low <= high + 1e-3;
}

/** Metres from a point to the nearest face that way, from `near` on; `far` when there is none before that.
 *  Both sides of a face count. */
export function wallFar(walls: Mesh[], from: Vector3, way: Vector3, near: number, far: number): number {
  const back = new Matrix4();
  const [origin, tip] = [new Vector3(), new Vector3()];
  let found = far;
  for (const { geometry, matrixWorld } of walls) {
    const { index, attributes: { position } } = geometry;
    back.copy(matrixWorld).invert();
    // Not made one long again, so that shares of it stay metres of the hall.
    const { x: ox, y: oy, z: oz } = origin.copy(from).applyMatrix4(back);
    const { x: dx, y: dy, z: dz } = tip.copy(from).add(way).applyMatrix4(back).sub(origin);
    const [start, by] = [[ox, oy, oz], [1 / dx, 1 / dy, 1 / dz]];
    const [at, corners] = [position.array, index?.array];
    const count = corners?.length ?? position.count;
    const boxes = boxesOf.get(geometry) ?? boxesRound(geometry);
    boxesOf.set(geometry, boxes);
    for (let t = 0; t < count; t += 3) {
      if (t % RUN === 0 && !meets(boxes, (t / RUN) * 6, start, by, found)) {
        t += RUN - 3;
        continue;
      }
      const a = (corners ? corners[t] : t) * 3;
      const b = (corners ? corners[t + 1] : t + 1) * 3;
      const c = (corners ? corners[t + 2] : t + 2) * 3;
      const [ax, ay, az] = [at[a], at[a + 1], at[a + 2]];
      const [ux, uy, uz] = [at[b] - ax, at[b + 1] - ay, at[b + 2] - az];
      const [vx, vy, vz] = [at[c] - ax, at[c + 1] - ay, at[c + 2] - az];
      const [px, py, pz] = [dy * vz - dz * vy, dz * vx - dx * vz, dx * vy - dy * vx];
      const flat = ux * px + uy * py + uz * pz;
      if (flat === 0) continue;
      const [sx, sy, sz] = [ox - ax, oy - ay, oz - az];
      const u = (sx * px + sy * py + sz * pz) / flat;
      if (u < 0 || u > 1) continue;
      const [qx, qy, qz] = [sy * uz - sz * uy, sz * ux - sx * uz, sx * uy - sy * ux];
      const v = (dx * qx + dy * qy + dz * qz) / flat;
      if (v < 0 || u + v > 1) continue;
      const metres = (vx * qx + vy * qy + vz * qz) / flat;
      if (metres >= near && metres < found) found = metres;
    }
  }
  return found;
}
