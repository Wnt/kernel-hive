// Sitting down at a machine: the eye leaves the visitor's head and comes so close
// that the screen and the keyboard fill the picture. The visitor stays where they
// stood, so getting up brings the same view back.
import { Box3, Mesh, PerspectiveCamera, Vector3, type Object3D } from 'three';
import type { HallMachine } from './place';
import { closeUp } from './surfaces';

const FOV = 36;
const SIT_S = 0.9;
/** How steeply one looks down over the keyboard. */
const DOWN = 0.25;
/** A screen that lies back further than this is looked at from above, as something in the hand. */
const LYING = 0.6;
/** The part of the picture that the machine may fill. */
const FILL = 0.95;
/** Kept free above a screen, as shares of its height: its frame and a little air, but never a whole tall case. */
const HEAD = [0.12, 0.2];
const AIR = 0.04;
/** Metres from the middle of a screen to the middle of its own keyboard, at most: a second terminal may stand beside it. */
const REACH = 0.75;
const UP = new Vector3(0, 1, 0);
/** Parts that lie before a screen and have no keys on them; `display` is the PDP-1's hood with its light pen. */
const NO_KEYS = new Set(['mouse', 'cables', 'desk', 'display']);
const smooth = (k: number) => k * k * (3 - 2 * k);

/** What of a machine one has to see to use it, in the hall's metres. */
export interface Desk {
  screen: Vector3[];
  keys: Vector3[];
  /** What has to be in the picture above the screen. */
  head?: Vector3[];
  /** The way the screen faces, level with the floor. */
  facing: Vector3;
  /** How steeply one looks down, if not as at a computer. */
  down?: number;
  /** Every key matters, also in a tall narrow picture. */
  whole?: boolean;
}

/** A tube's glass goes on behind its bezel; what one looks at is the picture on it (tube.ts). */
function pictured(mesh: Mesh): Vector3[] {
  const { uv } = mesh.geometry.attributes;
  const all = corners(mesh);
  if (!mesh.userData.tube) return all;
  const on = (share: number) => share > -1e-4 && share < 1 + 1e-4;
  return all.filter((_, i) => on(uv.getX(i)) && on(uv.getY(i)));
}

function corners(mesh: Mesh): Vector3[] {
  // Its place may be newer than the last picture: an old model's screen is made on sitting down.
  mesh.updateWorldMatrix(true, false);
  const { position } = mesh.geometry.attributes;
  return Array.from({ length: position.count }, (_, i) => (
    new Vector3().fromBufferAttribute(position, i).applyMatrix4(mesh.matrixWorld)));
}

function meshes(root: Object3D, wanted: (name: string) => boolean): Mesh[] {
  const found = new Set<Mesh>();
  root.traverse((part) => {
    if (wanted(part.name)) part.traverse((inner) => { if (inner instanceof Mesh) found.add(inner); });
  });
  return [...found];
}

export const screensOf = (model: Object3D, called = 'screen') => meshes(model, (name) => name === called);

/** The part of a machine that one sits before: its screen, or the paper while it answers there. */
export function watchedOn(id: string, model: Object3D, quad: Mesh | null, name: string) {
  const close = quad ? null : closeUp(id, name);
  const panel = close?.parts ? meshes(model, (part) => close.parts!.test(part)) : [];
  if (panel.length) return { screens: [], panel, close };
  const there = quad ? [quad] : screensOf(model, name);
  return there.length ? { screens: there, close } : { screens: screensOf(model) };
}

/** Says where the eye belongs in a picture of this shape, for a machine that is looked at in ways of its own. */
export type Pose = (eye: PerspectiveCamera, aspect: number) => void;

const middleOf = (points: Vector3[]) => new Box3().setFromPoints(points).getCenter(new Vector3());

/** The least and the greatest of a measure; a model has too many points for Math.min(...). */
function range(points: Vector3[], measure: (point: Vector3) => number): [number, number] {
  let [low, high] = [Infinity, -Infinity];
  for (const point of points) {
    const at = measure(point);
    if (at < low) low = at;
    if (at > high) high = at;
  }
  return [low, high];
}

/** Which way a screen faces on average; `front` settles which of its sides is the front. */
function facingOf(screens: Mesh[], front: Vector3) {
  const sum = new Vector3();
  for (const mesh of screens) {
    const at = corners(mesh);
    const { index } = mesh.geometry;
    const count = index?.count ?? at.length;
    const corner = (i: number) => at[index ? index.getX(i) : i];
    for (let i = 0; i < count; i += 3) {
      const [a, b, c] = [corner(i), corner(i + 1), corner(i + 2)];
      sum.add(b.clone().sub(a).cross(c.clone().sub(a)));
    }
  }
  const level = new Vector3(sum.x, 0, sum.z);
  if (level.lengthSq() < 1e-12) return { facing: front.clone(), tilt: 0 };
  const side = level.dot(front) < 0 ? -1 : 1;
  return { facing: level.clone().normalize().multiplyScalar(side), tilt: Math.atan2(sum.y * side, level.length()) };
}

/** A point above the screen, as high as the frame round it goes; `out` is towards the eye. */
function headOf(model: Object3D, screen: Vector3[], out: Vector3): Vector3 {
  const side = new Vector3().crossVectors(UP, out).normalize();
  const up = new Vector3().crossVectors(out, side);
  const [foot, top] = range(screen, (point) => point.dot(up));
  const [left, right] = range(screen, (point) => point.dot(side));
  const [, face] = range(screen, (point) => point.dot(out));
  const [least, most] = HEAD.map((share) => share * (top - foot));
  let high = top;
  for (const point of meshes(model, (name) => name !== 'cables').flatMap(corners)) {
    const at = point.dot(up);
    if (at <= high || at > top + most || Math.abs(point.dot(out) - face) > 0.12) continue;
    const across = point.dot(side);
    if (across > left && across < right) high = at;
  }
  const above = Math.min(top + most, Math.max(top + least, high + AIR * (top - foot)));
  const middle = middleOf(screen);
  return middle.addScaledVector(out, face - middle.dot(out)).addScaledVector(up, above - middle.dot(up));
}

/** Finds the screen and the keyboard of a machine; null when it has no screen. */
export function deskOf(model: Object3D, screens: Mesh[], front: Vector3): Desk | null {
  const screen = screens.flatMap(pictured);
  if (!screen.length) return null;
  const { facing, tilt } = facingOf(screens, front);
  const centre = middleOf(screen);
  let keys = meshes(model, (name) => name === 'keyboard' || name === 'keys' || name === 'deck').map(corners)
    .filter((points) => middleOf(points).distanceTo(centre) < REACH).flat();
  if (!keys.length) {
    // Not named apart from the machine: what lies before the screen and below it.
    const side = new Vector3().crossVectors(UP, facing);
    const [, face] = range(screen, (point) => point.dot(facing));
    const [foot] = range(screen, ({ y }) => y);
    const without = new Set(meshes(model, (name) => NO_KEYS.has(name)));
    keys = meshes(model, () => true)
      .filter((mesh) => !without.has(mesh))
      .flatMap(corners)
      .filter((point) => {
        const ahead = point.dot(facing) - face;
        return ahead > 0.03 && ahead < 0.6 && point.y < foot && point.y > foot - 0.4
          && Math.abs(point.clone().sub(centre).dot(side)) < 0.28;
      });
  }
  const down = tilt > LYING ? tilt : undefined;
  const out = down ? facing.clone().multiplyScalar(Math.cos(down)).addScaledVector(UP, Math.sin(down)) : facing;
  return { screen, keys, facing, down, head: [headOf(model, screen, out)] };
}

/** Puts an eye that looks `ahead` where these points fill a picture of this shape. In a
 *  `turned` one they lie on their side, their left end at the top of the page. */
export function fillPicture(all: Vector3[], ahead: Vector3, aspect: number, eye: PerspectiveCamera, turned = false) {
  const level = new Vector3().crossVectors(ahead, UP).normalize();
  const upright = new Vector3().crossVectors(level, ahead);
  const [right, up] = turned ? [upright, level.negate()] : [level, upright];
  const tall = Math.tan((FOV * Math.PI) / 360) * FILL;
  // For each way across the picture: the eye as near as it can be with all points
  // between the two edges, and the middle that goes with it.
  const fit = (axis: Vector3, half: number) => {
    const [low] = range(all, (point) => point.dot(axis) + point.dot(ahead) * half);
    const [, high] = range(all, (point) => point.dot(axis) - point.dot(ahead) * half);
    return { middle: (low + high) / 2, back: (low - high) / 2 / half };
  };
  const [x, y] = [fit(right, tall * aspect), fit(up, tall)];
  eye.position.set(0, 0, 0)
    .addScaledVector(right, x.middle).addScaledVector(up, y.middle).addScaledVector(ahead, Math.min(x.back, y.back));
  eye.up.copy(up);
  eye.lookAt(eye.position.clone().add(ahead));
}

/** Puts an eye where the desk fills a picture of this shape. */
export function lookAtDesk({ screen, keys, head = [], facing, down: lying, whole }: Desk, aspect: number, eye: PerspectiveCamera, turned = false) {
  const down = lying ?? (keys.length ? DOWN : 0);
  const ahead = facing.clone().multiplyScalar(-Math.cos(down)).addScaledVector(UP, -Math.sin(down));
  const right = new Vector3().crossVectors(ahead, UP).normalize();
  let shown = keys;
  if (aspect < 1 && !whole) {
    // A tall narrow picture gives its width to the screen, not to the keyboard's ends.
    const [low, high] = range(screen, (point) => point.dot(right));
    const spare = (high - low) * 0.06;
    shown = keys.filter((point) => {
      const at = point.dot(right);
      return at > low - spare && at < high + spare;
    });
  }
  fillPicture([...screen, ...head, ...shown], ahead, aspect, eye, turned);
}

/** Metres before the eye that nothing is seen in. */
export const NEAREST = 0.05;

export class Seat {
  private machine: HallMachine | null = null;
  private desk: Desk | null = null;
  /** The model the desk was measured from: the near one may arrive later. */
  private measured: Object3D | null = null;
  /** What one looks at: a machine may send the eye from its paper to its screen. */
  private on: Mesh | undefined;
  private leaving = false;
  /** 0 in the visitor's head, 1 at the machine. */
  private near = 0;
  private eye = new PerspectiveCamera();
  /** Its `near`: how far from it the first thing is that belongs to what one uses. */
  private goal = new PerspectiveCamera(FOV, 1, NEAREST);
  /** The desk and the shape of the picture that `goal` was made for. */
  private made: { desk: Desk; aspect: number; turned: boolean; bare: boolean } | null = null;
  private pose: Pose | null = null;
  /** The page shows this machine's keyboard itself: what is left free is for the screen alone. */
  bare = false;
  /** What a keyboard on the page hides of the picture, in pixels from its foot. */
  covered = 0;
  /** What the buttons hide, in pixels from its top. */
  over = 0;
  /** What a paper guide takes of the picture, as a share of its width: at its right, or below 0 at its left. */
  beside = 0;
  /** In a tall picture the machine lies on its side, as large as in a wide one. */
  turned = false;
  private touched = window.matchMedia('(pointer: coarse)');
  private still = window.matchMedia('(prefers-reduced-motion: reduce)');

  /** `look` gives a machine's model as it stands there now, and its screens, or the panel one looks at instead.
   *  `elsewhere`: the machine has sent the eye to another part of it. */
  constructor(
    private look: (machine: HallMachine) => { model: Object3D; screens: Mesh[]; panel?: Mesh[]; close?: { low: number; down: number } | null; pose?: Pose | null; keys?: (close: boolean) => Vector3[] } | null,
    private redraw: () => void,
    private elsewhere: () => void = () => {},
  ) {}

  get active() { return this.machine !== null; }

  /** The eye has come to rest, so a point of the page is a point of the screen. */
  get settled() { return this.active && !this.leaving && this.near === 1; }

  get screens(): Mesh[] { return (this.machine && this.look(this.machine)?.screens) || []; }

  get middle(): Vector3 | null { return this.desk && middleOf(this.desk.screen); }

  /** The points of the machine's own keyboard. */
  get keys(): Vector3[] { return this.desk?.keys ?? []; }

  /** What of the page these points of the machine take; `box` is where the picture is. */
  private onPage(points: Vector3[], camera: PerspectiveCamera, box: DOMRect) {
    const [low, high] = [[Infinity, Infinity], [-Infinity, -Infinity]];
    for (const key of points) {
      const at = key.clone().project(camera);
      [((at.x + 1) / 2) * box.width, ((1 - at.y) / 2) * box.height].forEach((value, i) => {
        low[i] = Math.min(low[i], value);
        high[i] = Math.max(high[i], value);
      });
    }
    return { left: box.left + low[0], top: box.top + low[1], right: box.left + high[0], bottom: box.top + high[1] };
  }

  /** Whether what one looks at is a panel of levers and buttons, which has no picture. */
  get atPanel() { return this.machine !== null && Boolean(this.look(this.machine)?.panel); }

  /** Whether a point of the page is on it. */
  overPanel([x, y]: [number, number], camera: PerspectiveCamera, box: DOMRect) {
    const at = this.atPanel ? this.screenBox(camera, box) : null;
    return at !== null && x > at.left && x < at.right && y > at.top && y < at.bottom;
  }

  /** Whether a point of the page is on that keyboard. */
  overKeys([x, y]: [number, number], camera: PerspectiveCamera, box: DOMRect) {
    const { left, top, right, bottom } = this.onPage(this.keys, camera, box);
    return x > left - 8 && x < right + 8 && y > top - 8 && y < bottom + 8;
  }

  /** Where on the page the screen is. */
  screenBox(camera: PerspectiveCamera, box: DOMRect) { return this.desk && this.onPage(this.desk.screen, camera, box); }

  sit(machine: HallMachine): boolean {
    const { near } = this;
    this.clear();
    this.machine = machine;
    this.measure();
    if (!this.desk) { this.clear(); return false; }
    // From one machine to the next without going back in between.
    this.near = near;
    this.redraw();
    return true;
  }

  rise() {
    this.leaving = true;
    this.redraw();
  }

  private measure() {
    const seen = this.machine && this.look(this.machine);
    const on = seen && (seen.panel ?? seen.screens)[0];
    if (!this.machine || !seen || (seen.model === this.measured && on === this.on)) return;
    if (this.on && seen.model === this.measured) this.elsewhere();
    const { elements } = this.machine.holder.matrixWorld;
    this.measured = seen.model;
    this.on = on ?? undefined;
    const front = new Vector3(elements[8], 0, elements[10]).normalize();
    this.pose = seen.pose ?? null;
    if (seen.panel && !this.pose) {
      this.desk = { screen: seen.panel.flatMap(corners), keys: [], facing: front, down: seen.close?.down, whole: true };
      return;
    }
    this.desk = this.pose ? { screen: seen.screens.flatMap(corners), keys: [], facing: front }
      : deskOf(seen.model, seen.screens, front) ?? this.desk;
    if (this.desk && seen.close && !this.pose) {
      const [foot, top] = range(this.desk.screen, ({ y }) => y);
      const screen = this.desk.screen.filter(({ y }) => y <= foot + (top - foot) * seen.close!.low);
      this.desk = { screen, keys: [], facing: this.desk.facing, down: seen.close.down, whole: true };
      return;
    }
    if (!this.desk || !seen.keys || this.pose) return;
    // Fingers need the keys as large as they get, without the case round them. Seen more
    // from above they would hardly grow, but the lamps would shine in the screen.
    this.desk = { ...this.desk, keys: seen.keys(this.touched.matches), whole: true };
  }

  /** Moves on by dt seconds and says whether anything moved. */
  update(dt: number): boolean {
    if (!this.machine) return false;
    this.measure();
    const wanted = this.leaving ? 0 : 1;
    let moved = this.near !== wanted;
    const stride = this.still.matches ? 1 : dt / SIT_S;
    this.near = wanted ? Math.min(1, this.near + stride) : Math.max(0, this.near - stride);
    if (this.pose && this.made) this.pose(this.goal, this.made.aspect);
    const share = this.still.matches ? 1 : 1 - Math.exp(-9 * dt);
    if (this.eye.position.distanceTo(this.goal.position) > 2e-4) {
      this.eye.position.lerp(this.goal.position, share);
      moved = true;
    }
    if (this.eye.quaternion.angleTo(this.goal.quaternion) > 1e-3) {
      this.eye.quaternion.slerp(this.goal.quaternion, share);
      moved = true;
    }
    if (this.leaving && this.near === 0) this.clear();
    return moved;
  }

  /** Takes the camera from the visitor's eyes to the machine. */
  place(camera: PerspectiveCamera, wide: number, high: number) {
    if (!this.desk) return;
    // Only what the page leaves free is there to be filled.
    const free = Math.max(0.35, 1 - (this.covered + this.over) / high);
    const fov = (2 * Math.atan(Math.tan((FOV * Math.PI) / 360) / free) * 180) / Math.PI;
    const aspect = (wide * (1 - Math.abs(this.beside))) / (high * free);
    const turned = this.turned && aspect < 1;
    const { made, bare } = this;
    if (made?.desk !== this.desk || made.aspect !== aspect || made.turned !== turned || made.bare !== bare) {
      this.goal.near = NEAREST; // a printer used before this machine may have left its own
      if (this.pose) this.pose(this.goal, aspect);
      else lookAtDesk(bare ? { ...this.desk, keys: [] } : { ...this.desk, whole: this.desk.whole || this.beside !== 0 }, aspect, this.goal, turned);
      if (!made || (!this.pose && made.turned === turned && made.bare === bare)) this.eye.quaternion.copy(this.goal.quaternion);
      if (!made) this.eye.position.copy(this.goal.position);
      this.made = { desk: this.desk, aspect, turned, bare };
      this.redraw();
    }
    const k = smooth(this.near);
    camera.position.lerp(this.eye.position, k);
    camera.quaternion.slerp(this.eye.quaternion, k);
    camera.fov += (fov - camera.fov) * k;
    // What hangs before the machine, such as a lamp, is not seen from where one uses it.
    camera.near = k === 1 ? Math.max(NEAREST, this.goal.near - this.eye.position.distanceTo(this.goal.position)) : NEAREST;
    camera.updateProjectionMatrix();
  }

  private clear() {
    Object.assign(this, { machine: null, desk: null, measured: null, on: undefined, leaving: false, near: 0, made: null, pose: null });
  }
}
