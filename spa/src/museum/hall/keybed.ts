// The keys of a machine's own keyboard: they go down and light up on the model, and
// a ray finds the one it hits. A key at rest is part of the model as it came; only
// one that moves is drawn on its own.
import {
  Box3, BufferGeometry, Color, Matrix4, Mesh, MeshStandardMaterial, Quaternion, Ray, Vector3,
  type BufferAttribute, type Object3D,
} from 'three';
import { KEY_PLACES, type KeyField, type KeyPlace, type KeyPlaces } from './keyPlaces';

/** How far a modifier that waits for its key stays down. */
export const LATCHED = 0.45;
/** Pieces may reach this far out of their place, in millimetres. */
const SPILL = 0.7;
/** The middle of a stick, where a push is a press. */
const HUB = 2.2;
const STICK_TILT = 0.2;
const DOWN_S = 0.035;
const UP_S = 0.09;
const GLOW = new Color('#6f9fd6');
const GLOW_MOST = 0.5;

interface Cap {
  place: KeyPlace;
  field: KeyField;
  box: Box3;
  middle: Vector3;
  /** The triangles of the key in each mesh, as starts in its index. */
  pieces: { mesh: Mesh; starts: number[] }[];
  /** The key drawn on its own, made when it first moves. */
  loose: Mesh<BufferGeometry, MeshStandardMaterial>[] | null;
  depth: number;
  /** How far down it was last wanted, and how far a press still has to get even if
   *  it was let go of meanwhile. */
  goal: number;
  due: number;
  lean: Vector3;
}

/** Pieces of a mesh that no edge joins, each with its triangles. Corners in the same
 *  place are one: a seam of the texture does not part a key. */
export function islands(mesh: Mesh): { box: Box3; starts: number[] }[] {
  const { index, attributes: { position } } = mesh.geometry;
  if (!index) return [];
  const chief = Uint32Array.from({ length: position.count }, (_, i) => i);
  const find = (at: number) => {
    let i = at;
    while (chief[i] !== i) { chief[i] = chief[chief[i]]; i = chief[i]; }
    return i;
  };
  const step = (value: number) => Math.round(value * 100) + 32768;
  const first = new Map<number, number>();
  for (let i = 0; i < position.count; i += 1) {
    const spot = (step(position.getX(i)) * 65536 + step(position.getY(i))) * 65536 + step(position.getZ(i));
    const same = first.get(spot);
    if (same === undefined) first.set(spot, i);
    else chief[find(i)] = find(same);
  }
  for (let i = 0; i < index.count; i += 3) {
    const one = find(index.getX(i));
    chief[find(index.getX(i + 1))] = one;
    chief[find(index.getX(i + 2))] = one;
  }
  const found = new Map<number, { box: Box3; starts: number[] }>();
  const corner = new Vector3();
  for (let i = 0; i < index.count; i += 3) {
    const root = find(index.getX(i));
    let island = found.get(root);
    if (!island) {
      island = { box: new Box3(), starts: [] };
      found.set(root, island);
    }
    island.starts.push(i);
    for (let k = 0; k < 3; k += 1) island.box.expandByPoint(corner.fromBufferAttribute(position, index.getX(i + k)));
  }
  return [...found.values()];
}

const within = ({ min, max }: Box3, { x, z }: KeyPlace, { y }: KeyField) => (
  min.x > x[0] - SPILL && max.x < x[1] + SPILL && min.z > z[0] - SPILL && max.z < z[1] + SPILL && min.y > y[0] && max.y < y[1]);

/** How far a point is outside a place, seen from above. */
const outside = ({ x, z }: Vector3, place: KeyPlace, field: KeyField) => Math.hypot(
  Math.max(place.x[0] - x, 0, x - place.x[1]), Math.max(place.z[0] - z, 0, z - place.z[1]) / field.up[1],
);

export class KeyBed {
  private inverse = new Matrix4();
  private local = new Ray();
  private whole = new Box3();
  private constructor(private root: Object3D, private caps: Cap[]) {}

  /** Null for a model that has none of these keys, such as the simple one for far away. */
  static of(model: Object3D, { part, fields }: KeyPlaces): KeyBed | null {
    const root = model.getObjectByName(part);
    if (!root) return null;
    const caps = fields.flatMap((field) => field.places.map((place): Cap => ({
      place, field, box: new Box3(), middle: new Vector3(), pieces: [], loose: null, depth: 0, goal: 0, due: 0, lean: new Vector3(),
    })));
    const whole = new Box3();
    root.traverse((mesh) => {
      if (!(mesh instanceof Mesh) || !(mesh.material instanceof MeshStandardMaterial)) return;
      for (const { box, starts } of islands(mesh)) {
        whole.union(box);
        const cap = caps.find(({ place, field }) => within(box, place, field));
        if (!cap) continue;
        cap.box.union(box);
        const piece = cap.pieces.find((other) => other.mesh === mesh);
        if (piece) piece.starts.push(...starts);
        else cap.pieces.push({ mesh, starts });
      }
    });
    const there = caps.filter(({ pieces }) => pieces.length);
    for (const { box, middle } of there) box.getCenter(middle);
    if (!there.length) return null;
    const bed = new KeyBed(root, there);
    bed.whole.copy(whole);
    return bed;
  }

  get ids(): string[] {
    return this.caps.flatMap(({ place: { key } }) => (typeof key === 'string' ? [key] : Object.values(key) as string[]));
  }

  /** The corners of all keys, in the hall's metres. */
  corners(): Vector3[] {
    this.root.updateWorldMatrix(true, false);
    return this.caps.flatMap(({ box: { min, max } }) => [min, max].flatMap(({ x }) => [min, max].flatMap(({ y }) => (
      [min, max].map(({ z }) => new Vector3(x, y, z).applyMatrix4(this.root.matrixWorld))))));
  }

  private aim(ray: Ray) {
    return this.local.copy(ray).applyMatrix4(this.inverse.copy(this.root.matrixWorld).invert());
  }

  /** Whether a ray meets the part that has the keys, on a key or not. */
  touches(ray: Ray) { return this.aim(ray).intersectsBox(this.whole); }

  /** The key a ray hits, or the nearest one no more than `slack` millimetres from it. */
  at(ray: Ray, slack: number): string | null {
    const { origin, direction } = this.aim(ray);
    let best: { cap: Cap; spot: Vector3; far: number } | null = null;
    for (const cap of this.caps) {
      const up = new Vector3(...cap.field.up);
      const towards = direction.dot(up);
      if (towards >= 0) continue;
      const spot = origin.clone().addScaledVector(direction, up.dot(cap.middle.clone().sub(origin)) / towards);
      const far = outside(spot, cap.place, cap.field);
      if (far <= slack && far < (best?.far ?? Infinity)) best = { cap, spot, far };
    }
    if (!best) return null;
    const { cap: { place: { key }, middle }, spot } = best;
    if (typeof key === 'string') return key;
    const [x, z] = [spot.x - middle.x, spot.z - middle.z];
    if (Math.hypot(x, z) < HUB) return key.press;
    if (Math.abs(x) > Math.abs(z)) return x < 0 ? key.left : key.right;
    return z < 0 ? key.up : key.down;
  }

  /** Moves the keys towards how far each is wanted down, and says whether any moved. */
  update(dt: number, wanted: ReadonlyMap<string, number>): boolean {
    let moved = false;
    for (const cap of this.caps) {
      const { place: { key } } = cap;
      const goal = typeof key === 'string' ? wanted.get(key) ?? 0 : this.lean(cap, key, wanted);
      // A tap shorter than a picture is seen too: the key gets down before it comes up.
      if (goal > cap.goal) cap.due = goal;
      cap.goal = goal;
      const to = Math.max(cap.due, goal);
      if (cap.depth === to) continue;
      const step = dt / (to > cap.depth ? DOWN_S : UP_S);
      cap.depth = to > cap.depth ? Math.min(to, cap.depth + step) : Math.max(to, cap.depth - step);
      if (cap.depth >= cap.due) cap.due = 0;
      this.pose(cap);
      moved = true;
    }
    return moved;
  }

  /** All keys up at once, for a keyboard nobody uses any more. */
  rest() {
    for (const cap of this.caps) {
      if (!cap.depth) continue;
      Object.assign(cap, { depth: 0, goal: 0, due: 0 });
      this.pose(cap);
    }
  }

  /** Which way a stick is pushed; it keeps leaning that way while it comes back. */
  private lean(cap: Cap, key: Exclude<KeyPlace['key'], string>, wanted: ReadonlyMap<string, number>) {
    const [up, down, left, right, press] = [key.up, key.down, key.left, key.right, key.press].map((id) => wanted.get(id) ?? 0);
    const goal = Math.max(up, down, left, right, press);
    if (goal) cap.lean.set(right - left, press, down - up);
    return goal;
  }

  private pose(cap: Cap) {
    const { field, depth, lean, place } = cap;
    if (!cap.loose) cap.loose = cap.pieces.map(({ mesh, starts }) => loosen(mesh, starts));
    const resting = depth === 0;
    cap.loose.forEach((piece, i) => {
      if (piece.visible === resting) {
        piece.visible = !resting;
        show(cap.pieces[i].mesh, cap.pieces[i].starts, piece, resting);
      }
      if (typeof place.key === 'string') piece.position.set(...field.up).multiplyScalar(-field.travel * depth);
      else {
        // Round its foot, under the middle of the cap.
        const foot = new Vector3(cap.middle.x, cap.box.min.y, cap.middle.z);
        const axis = new Vector3(lean.z, 0, -lean.x);
        piece.quaternion.copy(axis.lengthSq() ? new Quaternion().setFromAxisAngle(axis.normalize(), STICK_TILT * depth) : new Quaternion());
        piece.position.copy(foot).sub(foot.clone().applyQuaternion(piece.quaternion)).y -= lean.y * field.travel * depth;
      }
      piece.material.emissive.copy(GLOW);
      piece.material.emissiveIntensity = GLOW_MOST * depth;
    });
  }
}

/** A key as a mesh of its own, on the model's own corners: only its triangles are new. It
 *  stays with the model until that is thrown away, because the corners are shared. */
function loosen(mesh: Mesh, starts: number[]): Mesh<BufferGeometry, MeshStandardMaterial> {
  const { index, attributes } = mesh.geometry;
  const geometry = new BufferGeometry();
  for (const [name, attribute] of Object.entries(attributes)) geometry.setAttribute(name, attribute);
  geometry.setIndex(starts.flatMap((start) => [0, 1, 2].map((k) => index!.getX(start + k))));
  const key = new Mesh(geometry, (mesh.material as MeshStandardMaterial).clone());
  key.visible = false;
  mesh.add(key);
  return key;
}

/** Takes a key's triangles out of the model, or puts them back. */
function show(mesh: Mesh, starts: number[], key: Mesh, there: boolean) {
  const index = mesh.geometry.index as BufferAttribute;
  const own = key.geometry.index!;
  starts.forEach((start, i) => {
    for (let k = 0; k < 3; k += 1) index.setX(start + k, own.getX(there ? i * 3 + k : i * 3));
  });
  index.needsUpdate = true;
}

/** The keys of the machine in use, whichever of its models stands there. */
export class KeyBeds {
  private made = new WeakMap<Object3D, { bed: KeyBed | null }>();
  private bed: KeyBed | null = null;
  /** How far each key is wanted down, from 0 to 1. */
  private wanted: ReadonlyMap<string, number> = new Map();
  /** The same with every key that was wanted since the last picture: a quick tap is over by then. */
  private since = new Map<string, number>();

  constructor(private redraw: () => void) {}

  use(station: string, model: Object3D): KeyBed | null {
    const places = KEY_PLACES[station];
    let made = this.made.get(model);
    if (!made) {
      made = { bed: places ? KeyBed.of(model, places) : null };
      this.made.set(model, made);
    }
    if (this.bed !== made.bed) this.bed?.rest();
    this.bed = made.bed;
    return made.bed;
  }

  press(wanted: ReadonlyMap<string, number>) {
    this.wanted = wanted;
    for (const [id, depth] of wanted) this.since.set(id, Math.max(depth, this.since.get(id) ?? 0));
    this.redraw();
  }

  at(ray: Ray, slack: number) { return this.bed?.at(ray, slack) ?? null; }

  touches(ray: Ray) { return this.bed?.touches(ray) ?? false; }

  update(dt: number) {
    const { since } = this;
    this.since = new Map(this.wanted);
    return this.bed?.update(dt, since) ?? false;
  }
}
