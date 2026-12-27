// The keys of a machine's own keyboard: they go down and light up on the model, and
// a ray finds the one it hits. In the model each is a node named after the key of the
// station's device drawing (docs/lab/HQ-MODELS.md, "Keys that go down"). The keys at
// rest are drawn together; only one that moves is drawn on its own.
import {
  Box3, BufferGeometry, Color, Matrix4, Mesh, MeshStandardMaterial, Quaternion, Ray, Vector3, type Object3D,
} from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { boardFor } from '../board';
import { CutKeys } from './cutKeys';
import { RaisedKeys } from './raised';
import { TINT, travel, type Travel } from './travel';

/** How far a modifier that waits for its key stays down. */
export const LATCHED = 0.45;
/** The middle of a stick, where a push is a press; and how far round it one can push, in millimetres. */
const HUB = 2.2;
const ROUND = 2.4;
/** Print on metal shines as the metal does, and would be gone under a lamp: keycaps are matt plastic. */
const PLASTIC = { metalness: 0.05, roughness: 1, roughnessMap: null, metalnessMap: null };
const NONE: ReadonlySet<string> = new Set();
/** One corner of so many is enough to tell how large the case is in the picture. */
const FEW = 4;
/** What is left of the case before the front row when only the keys fill the picture, in millimetres. */
const EDGE = 2.5;

/** A key of the machine, or the one button beside it that its drawing has too: the HotSync button of the PalmPilot's cradle. */
const KEY = /^key_|^button_(?=hotsync$)/;

/** The ways of a stick, and the ends of their ids in the drawing. */
const WAYS = { up: '.u', down: '.d', left: '.l', right: '.r' } as const;
type Way = keyof typeof WAYS;
type Turn = [x: number, y: number, z: number, degrees: number];

interface Cap extends Travel {
  /** Its id in the drawing; a stick has five that begin so. */
  id: string;
  mesh: Mesh<BufferGeometry, MeshStandardMaterial>;
  /** Its picture, where that is a print of its own on the key: always drawn by itself. */
  prints: Mesh[];
  press: Vector3;
  tilt: Record<Way, Turn> | null;
  /** Where it is at rest, in the frame of the model's millimetres. */
  at: Vector3;
  turned: Quaternion;
  box: Box3;
  middle: Vector3;
  up: Vector3;
  /** Its place among the keys drawn together. */
  still: { mesh: Mesh; from: number; count: number } | null;
  /** The colour it has at rest, once it has a material of its own. */
  color: Color | null;
  lean: { way: Way | null; share: number };
}

/** A key of two materials comes as a group: its shapes take the group's place. The key
 *  itself is the one that one cannot see through. */
function shapesOf(node: Object3D): Mesh[] {
  if (node instanceof Mesh) return [node];
  const shapes = node.children.filter((part): part is Mesh => part instanceof Mesh);
  const seeThrough = ({ material }: Mesh) => Number([material].flat().some(({ transparent, alphaTest }) => transparent || alphaTest > 0));
  shapes.sort((a, b) => seeThrough(a) - seeThrough(b));
  for (const shape of shapes) {
    shape.position.copy(node.position);
    shape.quaternion.copy(node.quaternion);
    node.parent!.add(shape);
    shape.updateMatrixWorld(true);
  }
  return shapes;
}

function capOf({ name, userData }: Object3D, [mesh, ...prints]: Mesh[], frame: Matrix4): Cap | null {
  const { hq } = userData as { hq?: string };
  if (!mesh || !(mesh.material instanceof MeshStandardMaterial) || !hq) return null;
  const { press, tilt = null } = JSON.parse(hq) as { press?: [number, number, number]; tilt?: Record<Way, Turn> };
  if (!press) return null;
  const own = new Matrix4().multiplyMatrices(frame, mesh.matrixWorld);
  const box = new Box3().setFromBufferAttribute(mesh.geometry.attributes.position as never).applyMatrix4(own);
  const way = new Vector3(...press);
  return {
    id: name.replace(KEY, '').replace(/_/g, '.'), mesh: mesh as Cap['mesh'], prints, press: way, tilt,
    at: mesh.position.clone(), turned: mesh.quaternion.clone(), box, middle: box.getCenter(new Vector3()),
    up: way.clone().normalize().negate(), still: null, color: null, depth: 0, goal: 0, due: 0, lean: { way: null, share: 0 },
  };
}

/** How far a point is outside a key, seen from above. */
function outside({ x, z }: Vector3, { box: { min, max }, up, tilt }: Cap) {
  const more = tilt ? ROUND : 0;
  return Math.hypot(Math.max(min.x - more - x, 0, x - max.x - more), Math.max(min.z - more - z, 0, z - max.z - more) / up.y);
}

function within(node: Object3D) {
  const all: Object3D[] = [];
  node.traverse((part) => { all.push(part); });
  return all;
}

/** So few keys are the buttons of a device: they are large enough with the whole device in the picture. */
const BUTTONS = 16;

export class KeyBed {
  private inverse = new Matrix4();
  private local = new Ray();
  private raised: RaisedKeys;

  /** `body` is what the keys are in. */
  private constructor(private home: Object3D, private caps: Cap[], private body: Mesh[], private whole: Box3) {
    const { min, max } = this.keysBox();
    this.raised = new RaisedKeys(min.x, max.x);
  }

  private keysBox() {
    return this.caps.reduce((all, { box }) => all.union(box), new Box3());
  }

  /** Null for a model without such keys, as the simple one for far away. */
  static of(model: Object3D): KeyBed | null {
    model.updateMatrixWorld(true);
    const nodes: Object3D[] = [];
    model.traverse((node) => { if (KEY.test(node.name)) nodes.push(node); });
    // The keys hang under empty nodes, all in the frame of the machine itself.
    const home = nodes.find(({ name }) => name.startsWith('key_'))?.parent?.parent;
    if (!home) return null;
    const frame = home.matrixWorld.clone().invert();
    const shapes = nodes.map(shapesOf);
    const caps = nodes.map((node, i) => capOf(node, shapes[i], frame)).filter((cap) => cap !== null);
    if (!caps.length) return null;
    const whole = new Box3();
    for (const { box } of caps) whole.union(box);
    // What meets the keys is their case; a charger or a cord lies beside it, and a cradle holds it.
    const not = new Set<Object3D>([...shapes.flat(), ...home.children.filter(({ name }) => name === 'cables').flatMap(within)]);
    const body: Mesh[] = [];
    const boxes: Box3[] = [];
    home.traverse((part) => {
      if (!(part instanceof Mesh) || not.has(part)) return;
      const box = new Box3().setFromBufferAttribute(part.geometry.attributes.position as never)
        .applyMatrix4(frame.clone().multiply(part.matrixWorld));
      if (!box.intersectsBox(whole)) return;
      body.push(part);
      boxes.push(box);
    });
    for (const box of boxes) whole.union(box);
    const bed = new KeyBed(home, caps, body, whole);
    bed.join(frame);
    return bed;
  }

  /** One drawing for all keys of a material, instead of one for each. */
  private join(frame: Matrix4) {
    for (const material of new Set(this.caps.map(({ mesh }) => mesh.material))) {
      // A stick has no print to read: it keeps its shine, and is drawn by itself.
      const caps = this.caps.filter(({ mesh, tilt }) => mesh.material === material && !tilt);
      if (!caps.length) continue;
      const shapes = caps.map(({ mesh }) => mesh.geometry.clone().applyMatrix4(frame.clone().multiply(mesh.matrixWorld)));
      const geometry = mergeGeometries(shapes) as BufferGeometry | null;
      if (!geometry?.index) continue; // they go on being drawn one by one
      const plain = material.clone();
      Object.assign(plain, PLASTIC);
      for (const { mesh } of caps) mesh.material = plain;
      const joined = new Mesh(geometry, plain);
      this.home.add(joined);
      let from = 0;
      caps.forEach((cap, i) => {
        const count = shapes[i].index!.count;
        cap.still = { mesh: joined, from, count };
        cap.mesh.visible = false;
        from += count;
      });
    }
  }

  get ids() { return this.caps.flatMap(({ id, tilt }) => (tilt ? [...Object.values(WAYS), '.c'].map((end) => id + end) : [id])); }

  /** Where the keys and their case are, in the hall's metres; `close` leaves out the case of a keyboard. */
  corners(close = false): Vector3[] {
    this.home.updateWorldMatrix(true, false);
    const keys = this.caps.flatMap(({ box: { min, max } }) => [min, max].flatMap(({ x }) => [min, max].flatMap(({ y }) => (
      [min, max].map(({ z }) => new Vector3(x, y, z).applyMatrix4(this.home.matrixWorld))))));
    if (close && this.caps.length > BUTTONS) {
      const { min, max } = this.keysBox();
      const front = Math.max(...this.caps.filter(({ box }) => box.max.z === max.z).map(({ middle }) => middle.y));
      return [...keys, ...[min.x, max.x].map((x) => new Vector3(x, front, max.z + EDGE).applyMatrix4(this.home.matrixWorld))];
    }
    const cases = this.body.flatMap((part) => {
      part.updateWorldMatrix(true, false);
      const { position } = part.geometry.attributes;
      return Array.from({ length: Math.ceil(position.count / FEW) }, (_, i) => (
        new Vector3().fromBufferAttribute(position, i * FEW).applyMatrix4(part.matrixWorld)));
    });
    return [...keys, ...cases];
  }

  private aim(ray: Ray) {
    return this.local.copy(ray).applyMatrix4(this.inverse.copy(this.home.matrixWorld).invert());
  }

  /** Whether a ray meets the machine the keys are in. */
  touches(ray: Ray) { return this.aim(ray).intersectsBox(this.whole); }

  /** The key a ray hits, or the nearest one no more than `slack` millimetres from it.
   *  With `stick` only the way that stick is pushed, however far off the ray is. */
  at(ray: Ray, slack: number, stick?: string): string | null {
    const { origin, direction } = this.aim(ray);
    let best: { cap: Cap; spot: Vector3; far: number } | null = null;
    for (const cap of this.caps) {
      if (stick !== undefined && cap.id !== stick) continue;
      const towards = direction.dot(cap.up);
      if (towards >= 0) continue;
      const spot = origin.clone().addScaledVector(direction, cap.up.dot(cap.middle.clone().sub(origin)) / towards);
      const far = outside(spot, cap);
      if (far <= slack && far < (best?.far ?? Infinity)) best = { cap, spot, far };
    }
    if (!best) return null;
    const { cap: { id, tilt, middle }, spot } = best;
    if (!tilt) return id;
    const [x, z] = [spot.x - middle.x, spot.z - middle.z];
    if (Math.hypot(x, z) < HUB) return `${id}.c`;
    if (Math.abs(x) > Math.abs(z)) return id + (x < 0 ? WAYS.left : WAYS.right);
    return id + (z < 0 ? WAYS.up : WAYS.down);
  }

  /** Moves the keys towards how far each is wanted down, and says whether any moved. */
  update(dt: number, wanted: ReadonlyMap<string, number>, raised: ReadonlySet<string> = NONE): boolean {
    let moved = this.raised.update(dt, this.caps.filter(({ id, tilt }) => !tilt && raised.has(id)).map(({ id, mesh, still, at, box }) => ({
      // The keys drawn together keep the colour of a key at rest.
      id, shape: mesh, material: (still?.mesh ?? mesh).material as MeshStandardMaterial, at, size: box.getSize(new Vector3()),
    })));
    for (const cap of this.caps) {
      const goal = cap.tilt ? this.lean(cap, wanted) : wanted.get(cap.id) ?? 0;
      if (!travel(cap, goal, dt)) continue;
      this.pose(cap);
      moved = true;
    }
    return moved;
  }

  /** All keys up at once, for a keyboard nobody uses any more. */
  rest() {
    this.raised.clear();
    for (const cap of this.caps) {
      if (!cap.depth) continue;
      Object.assign(cap, { depth: 0, goal: 0, due: 0 });
      this.pose(cap);
    }
  }

  /** Which way a stick is pushed; it keeps leaning that way while it comes back. */
  private lean(cap: Cap, wanted: ReadonlyMap<string, number>) {
    const press = wanted.get(`${cap.id}.c`) ?? 0;
    const way = (Object.keys(WAYS) as Way[]).find((one) => wanted.get(cap.id + WAYS[one])) ?? null;
    if (way || press) cap.lean = { way, share: press };
    return way ? 1 : press;
  }

  private pose(cap: Cap) {
    const { mesh, prints, press, tilt, at, turned, still, depth, lean } = cap;
    if (!cap.color) {
      // The pictures stay shared with the other keys; only the colour is its own.
      mesh.material = mesh.material.clone();
      cap.color = mesh.material.color.clone();
    }
    if (still && mesh.visible === !depth) {
      mesh.visible = depth > 0;
      const index = still.mesh.geometry.index!;
      const own = mesh.geometry.index!;
      // The corners of the keys follow each other in the joined shape as their triangles do.
      const first = still.mesh.userData as { corners?: number[] };
      first.corners ??= Array.from(index.array);
      for (let i = 0; i < own.count; i += 1) {
        index.setX(still.from + i, first.corners[depth ? still.from : still.from + i]);
      }
      index.needsUpdate = true;
    }
    mesh.position.copy(at).addScaledVector(press, depth * (tilt ? lean.share : 1));
    mesh.quaternion.copy(turned);
    if (tilt && lean.way) {
      const [x, y, z, degrees] = tilt[lean.way];
      mesh.quaternion.premultiply(new Quaternion().setFromAxisAngle(new Vector3(x, y, z).normalize(), (degrees * depth * Math.PI) / 180));
    }
    for (const print of prints) {
      print.position.copy(mesh.position);
      print.quaternion.copy(mesh.quaternion);
    }
    mesh.material.color.copy(cap.color).lerp(TINT, depth);
  }
}

/** The keys of the machine in use, whichever of its models stands there. */
export class KeyBeds {
  private made = new WeakMap<Object3D, KeyBed | CutKeys | null>();
  private bed: KeyBed | CutKeys | null = null;
  /** How far each key is wanted down, from 0 to 1. */
  private wanted: ReadonlyMap<string, number> = new Map();
  /** The same with every key that was wanted since the last picture: a quick tap is over by then. */
  private since = new Map<string, number>();
  /** The keys shown large above the finger on them, and those that were since the last picture. */
  private raised: ReadonlySet<string> = NONE;
  private raisedSince = new Set<string>();

  /** Fingers have a keyboard of their own on the page. */
  private mouse = window.matchMedia('(any-pointer: fine)');

  constructor(private redraw: () => void) {}

  /** Makes the keys of a model that has just arrived ready to move. */
  prepare(model: Object3D) {
    const bed = KeyBed.of(model);
    if (bed) this.made.set(model, bed);
  }

  has(model: Object3D) { return Boolean(this.made.get(model)); }

  /** The keys of a model that was made with them. Of another one, the keyboard is cut into keys as soon as `station`
   *  says whose it is: that takes a moment, which is not seen once the eye has come to rest. */
  use(model: Object3D, station: string | null = null): KeyBed | null {
    if (station && this.mouse.matches && !this.made.has(model)) {
      const board = boardFor(station);
      this.made.set(model, board ? CutKeys.of(model, board.full.keys, station) : null);
    }
    const bed = this.made.get(model) ?? null;
    if (this.bed !== bed) this.bed?.rest();
    this.bed = bed;
    return bed instanceof KeyBed ? bed : null;
  }

  press(wanted: ReadonlyMap<string, number>, raised: ReadonlySet<string> = NONE) {
    this.wanted = wanted;
    this.raised = raised;
    for (const id of raised) this.raisedSince.add(id);
    for (const [id, depth] of wanted) this.since.set(id, Math.max(depth, this.since.get(id) ?? 0));
    this.redraw();
  }

  /** Whether the machine in use has keys to press. */
  get ready() { return this.bed !== null; }

  at(ray: Ray, slack: number, stick?: string) { return this.bed?.at(ray, slack, stick) ?? null; }

  touches(ray: Ray) { return this.bed?.touches(ray) ?? false; }

  update(dt: number) {
    const { since, raisedSince } = this;
    this.since = new Map(this.wanted);
    this.raisedSince = new Set(this.raised);
    return this.bed?.update(dt, since, raisedSince) ?? false;
  }
}
