// The keys of an ordinary computer in the hall: its keyboard is one shape in the model,
// and is cut into keys once somebody sits down at it (caps.ts). They go down and take a
// tint as the keys of a device do (keybed.ts), and a ray finds the one it hits.
import {
  Box3, BufferAttribute, BufferGeometry, DoubleSide, Matrix4, Mesh, MeshBasicMaterial, Ray, Raycaster, Vector3,
  type Color, type MeshStandardMaterial, type Object3D,
} from 'three';
import type { BoardKey } from '../board/boardTypes';
import { findKeys, flat, piecesOf, type Piece } from './caps';
import { TINT, travel, type Travel } from './travel';

/** How far a key goes down: this share of its height, but at least and at most so many metres. */
const PRESS = { share: 0.35, least: 0.0007, most: 0.0032 };
/** The case round the keys is theirs, so many metres of it: a press on it is a miss. */
const RIM = 0.025;
/** Metres from a screen to its own keyboard, at most: a second terminal may stand beside it. */
const REACH = 1;
const NAMED = new Set(['keyboard', 'keys', 'deck']);
/** Keys that are not where the others are: the Atari's console keys lie in its case. */
const ALSO: Record<string, string> = { atari800xl: 'system.alu' };
/** A keyboard that is a printed film has no caps: on the shape with this material each row of its drawing starts so far
 *  from the middle of the film and from its rear edge, its keys have one size and stand one pitch apart. In metres. */
interface Film { material: string; rows: [number, number][]; size: [number, number]; pitch: number }
/** Places and sizes are those of blender/hq/machines/zx81_art.py. */
const FILMS: Record<string, Film> = {
  zx81: { material: 'system.film', rows: [[-0.0741, 0.0075], [-0.0666, 0.0209], [-0.0631, 0.03435], [-0.0696, 0.0477]], size: [0.01115, 0.0083], pitch: 0.01405 },
};

/** A piece of a key: its triangles in the keyboard's shape, and a shape of its own for when it moves. */
interface Part { source: Mesh; index: BufferAttribute; from: number; count: number; mesh: Mesh }
interface Cap extends Travel { id: string; box: Box3; middle: Vector3; press: number; parts: Part[]; film: Mesh | null; color: Color | null }

const meshesOf = (root: Object3D) => {
  const found: Mesh[] = [];
  root.traverse((part) => { if (part instanceof Mesh) found.push(part); });
  return found;
};
const paintOf = (mesh: Mesh) => (mesh.material as MeshStandardMaterial).name;

/** The keyboards of a model, the one nearest to the screen first, and then all there is. */
function* beds(model: Object3D): Generator<Mesh[]> {
  const screen = new Box3();
  const named: { node: Object3D; far: number }[] = [];
  model.traverse((node) => { if (node.name === 'screen') screen.expandByObject(node); });
  const middle = screen.getCenter(new Vector3());
  model.traverse((node) => {
    if (NAMED.has(node.name)) named.push({ node, far: new Box3().setFromObject(node).distanceToPoint(middle) });
  });
  for (const { node, far } of named.sort((a, b) => a.far - b.far)) if (screen.isEmpty() || far < REACH) yield meshesOf(node);
  yield meshesOf(model).filter((mesh) => screen.isEmpty() || new Box3().setFromObject(mesh).distanceToPoint(middle) < REACH);
}

function filmKeys(model: Object3D, frame: Matrix4, keys: BoardKey[], { material, rows, size: [wide, deep], pitch }: Film): Omit<Cap, keyof Travel>[] {
  const film = meshesOf(model).find((mesh) => paintOf(mesh) === material);
  if (!film) return [];
  const box = new Box3();
  const { position } = film.geometry.attributes;
  const into = frame.clone().multiply(film.matrixWorld);
  for (let i = 0; i < position.count; i += 1) box.expandByPoint(new Vector3().fromBufferAttribute(position, i).applyMatrix4(into));
  const { min, max } = box;
  // It rises towards the back.
  const high = (z: number) => max.y - ((z - min.z) / (max.z - min.z)) * (max.y - min.y);
  return keys.map(({ id, x, y }) => {
    const [first, behind] = rows[Math.round(y)];
    const left = (min.x + max.x) / 2 + first + keys.filter((key) => key.y === y && key.x < x).length * pitch;
    const back = min.z + behind;
    const [right, front] = [left + wide, back + deep];
    const corners = [[left, back], [left, front], [right, back], [right, front]].map(([u, v]) => new Vector3(u, high(v) + 0.0004, v));
    const shape = new BufferGeometry().setFromPoints(corners).setIndex([0, 1, 2, 2, 1, 3]);
    const mesh = new Mesh(shape, new MeshBasicMaterial({ color: TINT, transparent: true, opacity: 0.55, depthWrite: false, side: DoubleSide }));
    const size = new Box3().setFromPoints(corners);
    return { id, box: size, middle: size.getCenter(new Vector3()), press: 0, parts: [], film: mesh, color: null };
  });
}

export class CutKeys {
  private ray = new Ray();
  private caster = new Raycaster();
  private whole = new Box3();

  /** `into`: from the model's own frame to that of the keyboard's rows. `up`: away from the keys, there. */
  private constructor(private model: Object3D, private caps: Cap[], private into: Matrix4, private up: Vector3) {
    for (const { box } of caps) this.whole.union(box);
    this.whole.expandByVector(new Vector3(RIM, RIM / 2, RIM));
  }

  /** Null for a model that has not all the keys of the drawing, as many a simple one for far away. */
  static of(model: Object3D, drawn: BoardKey[], station = ''): CutKeys | null {
    // The page has a joystick beside some keyboards, which is no key of the model.
    const keys = drawn.filter(({ name }) => !name.startsWith('Joystick'));
    model.updateWorldMatrix(true, true);
    const frame = model.matrixWorld.clone().invert();
    const film = FILMS[station] as Film | undefined;
    if (film) {
      const caps = filmKeys(model, frame, keys, film);
      return caps.length ? CutKeys.with(model, caps, 0) : null;
    }
    const more = ALSO[station] ? meshesOf(model).filter((mesh) => paintOf(mesh) === ALSO[station]) : [];
    for (const meshes of beds(model)) {
      const { pieces, turn } = piecesOf(new Set([...meshes, ...more]), frame);
      const found = findKeys(pieces, keys);
      if (!found) continue;
      const cut = cutOut(found.flatMap((one) => one.pieces));
      return CutKeys.with(model, found.map(({ id, pieces: own }) => {
        const box = own.reduce((all, piece) => all.union(piece.box), new Box3());
        const press = Math.min(PRESS.most, Math.max(PRESS.least, (box.max.y - box.min.y) * PRESS.share));
        return { id, box, middle: box.getCenter(new Vector3()), press, parts: own.map((piece) => cut.get(piece)!), film: null, color: null };
      }), turn);
    }
    return null;
  }

  private static with(model: Object3D, caps: Omit<Cap, keyof Travel>[], turn: number) {
    // The keys stand on a slope, and go down square to it.
    const [, across, along] = flat(caps.map(({ middle: { x, z } }) => [x, z] as const), caps.map(({ middle: { y } }) => y)) ?? [0, 0, 0];
    return new CutKeys(model, caps.map((cap) => ({ ...cap, depth: 0, goal: 0, due: 0 })),
      new Matrix4().makeRotationY(-turn), new Vector3(-across, 1, -along).normalize());
  }

  get ids() { return this.caps.map(({ id }) => id); }

  private aim(ray: Ray) {
    return this.ray.copy(ray).applyMatrix4(this.into.clone().multiply(this.model.matrixWorld.clone().invert()));
  }

  /** Whether a ray meets the keys or the case round them. */
  touches(ray: Ray) { return this.aim(ray).intersectsBox(this.whole); }

  /** The key a ray hits, or the nearest one no more than `slack` millimetres from it. */
  at(ray: Ray, slack: number): string | null {
    const { origin, direction } = this.aim(ray);
    this.caster.set(ray.origin, ray.direction);
    let [hit, near]: [string | null, number] = [null, Infinity];
    let [beside, least]: [string | null, number] = [null, slack / 1000];
    const spot = new Vector3();
    for (const { id, box, parts } of this.caps) {
      if (this.ray.intersectBox(box, spot)) {
        for (const { source, mesh } of parts) {
          mesh.matrixWorld.copy(source.matrixWorld);
          const [found] = this.caster.intersectObject(mesh, false);
          if (found && found.distance < near) [hit, near] = [id, found.distance];
        }
      }
      // Between two keys: how far from each, on a level with their tops.
      const { min, max } = box;
      const towards = direction.dot(this.up);
      if (towards >= 0) continue;
      const down = this.up.dot(spot.set((min.x + max.x) / 2, max.y, (min.z + max.z) / 2).sub(origin));
      spot.copy(origin).addScaledVector(direction, down / towards);
      const far = Math.hypot(Math.max(min.x - spot.x, 0, spot.x - max.x), Math.max(min.z - spot.z, 0, spot.z - max.z));
      if (far < least) [beside, least] = [id, far];
    }
    return hit ?? beside;
  }

  /** Moves the keys towards how far each is wanted down, and says whether any moved. */
  update(dt: number, wanted: ReadonlyMap<string, number>): boolean {
    let moved = false;
    for (const cap of this.caps) {
      const was = cap.depth;
      if (!travel(cap, wanted.get(cap.id) ?? 0, dt)) continue;
      this.pose(cap, was);
      moved = true;
    }
    return moved;
  }

  /** All keys up at once, for a keyboard nobody uses any more. */
  rest() {
    for (const cap of this.caps) {
      const was = cap.depth;
      Object.assign(cap, { depth: 0, goal: 0, due: 0 });
      if (was) this.pose(cap, was);
    }
  }

  private pose(cap: Cap, was: number) {
    const { depth, film, parts } = cap;
    if (film) {
      if (depth) {
        this.model.add(film);
        (film.material as MeshBasicMaterial).opacity = 0.55 * depth;
      } else film.removeFromParent();
      return;
    }
    const down = this.up.clone().transformDirection(this.into.clone().invert()).multiplyScalar(-cap.press * depth);
    for (const part of parts) {
      const { source, mesh } = part;
      const parent = source.parent!;
      if (!was) {
        // A key takes the paint of the keyboard as it is lit now.
        const paint = (source.material as MeshStandardMaterial).clone();
        cap.color = (source.material as MeshStandardMaterial).color;
        mesh.material = paint;
        mesh.quaternion.copy(source.quaternion);
        mesh.scale.copy(source.scale);
        parent.add(mesh);
      }
      if (!was !== !depth) this.leave(part, depth > 0);
      if (!depth) {
        mesh.removeFromParent();
        (mesh.material as MeshStandardMaterial).dispose();
        continue;
      }
      // From the model's frame to the one the keyboard's shape lies in.
      const by = parent.worldToLocal(this.model.localToWorld(down.clone())).sub(parent.worldToLocal(this.model.localToWorld(new Vector3())));
      mesh.position.copy(source.position).add(by);
      (mesh.material as MeshStandardMaterial).color.copy(cap.color!).lerp(TINT, depth);
    }
  }

  /** Takes a key out of the keyboard's shape while it moves by itself, or puts it back. */
  private leave({ index, from, count, mesh }: Part, gone: boolean) {
    const own = mesh.geometry.index!;
    for (let i = 0; i < count; i += 1) index.setX(from + i, own.getX(gone ? 0 : i));
    index.needsUpdate = true;
  }
}

/** Puts the triangles of each piece side by side in the shape they are from, and gives it a shape of its own. */
function cutOut(pieces: Piece[]): Map<Piece, Part> {
  const cut = new Map<Piece, Part>();
  for (const source of new Set(pieces.map(({ mesh }) => mesh))) {
    const { geometry } = source;
    const old = geometry.index!;
    const mine = [...new Set(pieces)].filter(({ mesh }) => mesh === source);
    const moved = new Set(mine.flatMap(({ triangles }) => triangles));
    const order = [...mine.flatMap(({ triangles }) => triangles), ...Array.from({ length: old.count / 3 }, (_, i) => i).filter((i) => !moved.has(i))];
    const corners = new Uint32Array(old.count);
    order.forEach((triangle, i) => { for (let k = 0; k < 3; k += 1) corners[i * 3 + k] = old.getX(triangle * 3 + k); });
    const index = new BufferAttribute(geometry.attributes.position.count > 65535 ? corners : new Uint16Array(corners), 1);
    geometry.setIndex(index);
    geometry.computeBoundingSphere();
    let from = 0;
    for (const piece of mine) {
      const count = piece.triangles.length * 3;
      const own = new BufferGeometry();
      for (const [name, attribute] of Object.entries(geometry.attributes)) own.setAttribute(name, attribute);
      own.setIndex(new BufferAttribute(index.array.slice(from, from + count), 1));
      own.boundingSphere = geometry.boundingSphere;
      cut.set(piece, { source, index, from, count, mesh: new Mesh(own, source.material) });
      from += count;
    }
  }
  return cut;
}
