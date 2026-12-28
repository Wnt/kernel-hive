// A bundle of papers held before the eyes over a darkened hall. The top sheet is
// drawn aside by hand and bends as it goes; the sheet under it comes to light. One
// put aside is drawn back, and one printed on both sides turns over.
import { Group, Matrix4, Mesh, MeshBasicMaterial, PlaneGeometry, Vector3, type PerspectiveCamera, type Ray, type Raycaster } from 'three';
import { Cloth } from './cloth';
import { oddOf } from './loose';
import type { Pages } from './pages';
import { asItIs } from './picture';
import { A4, rigid, Sheet, type Leaf, type Whereabouts } from './sheet';

const FAR = 0.5; // metres before the eye
const [WIDE, HIGH] = A4;
/** How far aside a sheet goes, in millimetres of its own. */
const ASIDE = WIDE * 1.07;
/** Beside a machine that would be over its screen: there they go out of the picture, past its nearer edge. */
const OUT = WIDE * 1.25;
/** What the page's buttons take of the picture's height, with a little air. */
const TOP = 0.082;
const LAYER = 1.2;
/** And how far before the rest one that was put aside starts on its way back. */
const OVER = 30;
/** Sheets put aside, and those from the top down, that are there to see. */
const [BEFORE, AFTER] = [2, 4];
const POOL = BEFORE + 1 + AFTER;
const TURN_S = 0.6;
/** Read so near, paper has to bend more than it would to look like paper. */
const SOFT = 0.1;
/** A hand that went this far puts a sheet aside, or brings one back. */
const [GO, HOLD] = [38, 4];
/** The one put aside is out of sight on a phone, so it comes faster than the finger. */
const REACH = 1.7;
/** One that is as good as in its place is there once a pen comes down on it. */
const ALMOST = 25;
const still = () => typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
const smooth = (k: number) => { const at = Math.min(1, Math.max(0, k)); return at * at * (3 - 2 * at); };

/** Which of the sheets lies over which, from 0 at the bottom: the bundle, and over it those on their
 *  way aside, the last one on top. */
const layerOf = (on: number) => (on < 0 ? AFTER + 1 + BEFORE + on : AFTER - on);

interface Slot {
  sheet: Sheet;
  /** Which of the leaves it shows. */
  i: number;
  /** 0 with its printed side up, 1 turned over. */
  turned: number;
  rests: boolean;
  /** On its way from where it lay to the hands, with nothing to lie on yet. */
  rises: boolean;
  /** Millimetres that the farthest point of it is from its place. */
  off: number;
}

export class Bundle {
  readonly group = new Group();
  leaves: Leaf[] = [];
  at = 0;
  /** The side of the top sheet that is up. */
  side = 0;
  /** What is before the eyes, in the millimetres of the top sheet from its middle. */
  readonly desk = new Group();
  /** Room for what lies beside the papers, in millimetres; where it is found is `under` them or to their right. */
  beside: { right: number; below: number } | null = null;
  under = false;
  /** The share of the picture's width that the papers have beside a machine in use, at its left if below 0; 0 when they are all one looks at. */
  aside = 0;
  private shown = 0;
  private dark = new Mesh(new PlaneGeometry(20, 20), new MeshBasicMaterial({
    color: '#120d0a', transparent: true, depthTest: false, toneMapped: false,
  }));
  private slots: Slot[];
  /** Where in the hall the papers are picked up. */
  private from: ReadonlyMap<string, Whereabouts> = new Map();
  private fresh = false;
  private hand: { start: Vector3; far: Vector3; grip: Vector3; on: Vector3; slot: Slot | null; back: boolean } | null = null;

  constructor(private pages: Pages) {
    this.group.matrixAutoUpdate = false;
    this.group.visible = false;
    this.dark.renderOrder = 20;
    asItIs(this.dark);
    this.dark.position.z = -FAR - 0.3;
    // The papers lie over all that stands in the hall, and over each other as they do.
    this.dark.onAfterRender = (renderer) => renderer.clearDepth();
    this.desk.position.z = -FAR;
    this.group.add(this.dark, this.desk);
    const paint = new MeshBasicMaterial({ transparent: true, toneMapped: false, vertexColors: true });
    this.slots = Array.from({ length: POOL }, () => {
      const sheet = new Sheet(A4, paint, { shaded: true, stiff: SOFT });
      for (const mesh of sheet.meshes) asItIs(mesh);
      // Paper hides what lies under it, however the two bend: each sheet is drawn as if the
      // ones below it were not there. Its two sides are drawn one after the other.
      const [first] = sheet.meshes;
      const { onBeforeRender } = first;
      first.onBeforeRender = (...given) => {
        onBeforeRender.apply(first, given);
        given[0].clearDepth();
      };
      this.desk.add(sheet.group);
      return { sheet, i: NaN, turned: 0, rests: true, rises: false, off: 0 };
    });
  }

  get open() { return this.leaves.length > 0; }

  get leaf(): Leaf | null { return this.leaves[this.at] ?? null; }

  /** Takes papers up from where they lie in the hall, or puts them away with none. */
  show(leaves: Leaf[], from: ReadonlyMap<string, Whereabouts> = new Map()) {
    this.leaves = leaves;
    [this.at, this.side, this.shown, this.hand] = [0, 0, 0, null];
    [this.from, this.fresh] = [from, true];
    for (const slot of this.slots) {
      slot.sheet.cloth.letGo();
      slot.i = NaN;
    }
    this.group.visible = this.open;
    this.deal();
  }

  /** Has the top sheet lie flat before the eyes, to be written on; false while it is still on its way there. */
  flatten(): boolean {
    const slot = this.slotOf(this.at);
    if (!this.open || this.fresh || !slot || slot.sheet.cloth.held || slot.turned !== this.side) return false;
    if (!slot.rests && slot.off > ALMOST) return false;
    if (!slot.rests) this.settle(slot);
    return true;
  }

  /** The top sheet has got other pages. */
  change(leaf: Leaf) {
    this.leaves = this.leaves.map((old, i) => (i === this.at ? leaf : old));
    this.slotOf(this.at)?.sheet.print(this.pages, leaf);
  }

  /** So many sheets on; at either end of the bundle nothing happens. */
  step(by: number) {
    const next = Math.min(this.leaves.length - 1, Math.max(0, this.at + by));
    if (next === this.at) return false;
    [this.at, this.side] = [next, 0];
    this.deal();
    return true;
  }

  /** Turns the top sheet over; false when nothing is on its other side. */
  turn() {
    if ((this.leaf?.pages.length ?? 0) < 2) return false;
    this.side = 1 - this.side;
    for (const slot of this.slots) if (slot.i === this.at) slot.rests = false;
    return true;
  }

  private slotOf(i: number) { return this.slots.find((slot) => slot.i === i) ?? null; }

  /** Gives the sheets near the top their leaves. */
  private deal() {
    for (let i = this.at - BEFORE; i <= this.at + AFTER; i += 1) {
      const slot = this.slots[((i % POOL) + POOL) % POOL];
      const leaf = this.leaves[i] ?? null;
      const known = slot.i === i;
      // Under the top sheet one is only a layer higher now.
      const deep = slot.rests && Math.abs(i - this.at) > 1;
      slot.i = i;
      slot.sheet.meshes.forEach((mesh, side) => { mesh.renderOrder = 21 + 2 * layerOf(i - this.at) + side; });
      slot.sheet.group.visible = leaf !== null;
      if (!leaf) continue;
      // One further on and one back are fetched before they are asked for.
      slot.sheet.print(this.pages, Math.abs(i - this.at) < 2 ? leaf : null);
      slot.rests = false;
      if (!known) slot.turned = 0;
      if (!known || deep) this.settle(slot);
    }
  }

  /** Where a sheet of the bundle belongs, on the desk before the eyes. */
  private home({ i, turned }: Slot): Matrix4 {
    const on = i - this.at;
    const odd = (salt: number) => (on ? oddOf(this.leaves[i]?.key ?? '', salt) : 0);
    const angle = Math.PI * smooth(turned);
    return new Matrix4().makeRotationZ(odd(1) * 0.012).multiply(new Matrix4().makeRotationY(angle)).setPosition(
      (on < 0 ? (this.aside ? Math.sign(this.aside) * OUT : -ASIDE) : 0) + odd(2) * 2.5, odd(3) * 2, (on < 0 ? on : -on) * LAYER + Math.sin(angle) * (WIDE / 2 + 4),
    );
  }

  private settle(slot: Slot) {
    [slot.rests, slot.rises] = [true, false];
    slot.sheet.cloth.lay(this.home(slot));
    slot.sheet.write();
    this.light(slot);
  }

  update(dt: number): boolean {
    if (!this.open) return false;
    let moved = this.shown < 1;
    this.shown = still() ? 1 : Math.min(1, this.shown + dt / 0.3);
    let top = false;
    for (const slot of this.slots) {
      if (slot.rests || !slot.sheet.group.visible) continue;
      const { sheet: { cloth }, i } = slot;
      moved = true;
      // What is still to be read lies with its printed side up.
      const goal = i === this.at ? this.side : i > this.at ? 0 : Math.round(slot.turned);
      slot.turned = goal ? Math.min(1, slot.turned + dt / TURN_S) : Math.max(0, slot.turned - dt / TURN_S);
      if (still() && !cloth.held) {
        slot.turned = goal;
        this.settle(slot);
      } else {
        const { speed, off } = cloth.update(dt, this.forces(slot));
        slot.off = off;
        if (off < 2 || cloth.held) slot.rises = false;
        if (off < 0.25 && speed < 6 && slot.turned === goal && !cloth.held) this.settle(slot);
        slot.sheet.write();
        this.light(slot);
      }
      top ||= Math.abs(i - this.at) < 2;
    }
    // What moves above it changes the light on the one below.
    if (top) for (const i of [this.at, this.at + 1]) { const slot = this.slotOf(i); if (slot) this.light(slot); }
    return moved;
  }

  private forces(slot: Slot) {
    const { i, turned, rises, sheet: { cloth } } = slot;
    const on = i - this.at;
    // The sheet comes off the bundle where it is held first, and farther and farther from there.
    const drawn = cloth.held ? this.hand : null;
    const loose = drawn ? drawn.far.length() * 2.6 : 0;
    const grasp = (x: number, y: number) => (drawn ? smooth((Math.hypot(x - drawn.on.x, y - drawn.on.y) - loose) / 90) : 1);
    const turning = turned > 0 && turned < 1;
    const floor = (on <= 0 ? on : -on) * LAYER;
    return {
      home: this.home(slot),
      pull: (x: number, y: number) => grasp(x, y) * (rises ? 13 - Math.max(0, on) - (y / HIGH) * 7 : turning ? 26 - (Math.abs(x) / WIDE) * 20 : y < -HIGH * 0.36 ? 24 : 11 - Math.max(0, on)),
      gravity: cloth.held ? 2500 : 0,
      air: 4,
      solid: rises ? undefined : (at: Float32Array, j: number) => { if (at[j + 2] < floor) at[j + 2] = floor; },
    };
  }

  /** Paper is brightest where it faces the eye and the lamp, and darker under another sheet. */
  private light(slot: Slot) {
    const { normals, at } = slot.sheet.cloth;
    const over = slot.i > this.at ? this.slotOf(slot.i - 1) : null;
    const lid = over?.sheet.cloth.at;
    const row = (Cloth.across + 1) * 3;
    const edges = lid && Array.from({ length: Cloth.down + 1 }, (_, y) => {
      const edge: [number, number] = [Infinity, -Infinity];
      for (let k = y * row; k < (y + 1) * row; k += 3) {
        edge[0] = Math.min(edge[0], lid[k]);
        edge[1] = Math.max(edge[1], lid[k]);
      }
      return edge;
    });
    slot.sheet.shade((i) => {
      const [x, y, z] = [normals[i * 3], normals[i * 3 + 1], normals[i * 3 + 2]];
      const facing = Math.abs(x * -0.3 + y * 0.35 + z * 0.887) / 0.887;
      const light = Math.min(1, 0.42 + 0.58 * facing);
      if (!edges || !lid) return light;
      const [ax, ay] = [at[i * 3], at[i * 3 + 1]];
      const [left, right] = edges[Math.floor(i / (Cloth.across + 1))];
      const lift = lid[i * 3 + 1] - ay;
      const cover = smooth((ax - left) / 36 + 0.5) * smooth((right - ax) / 36 + 0.5) * smooth(1.6 - Math.abs(lift) / 90);
      return light * (1 - 0.28 * cover);
    });
  }

  /** Keeps the papers before the eye, wherever it is. */
  hold(camera: PerspectiveCamera, [across, down]: number[] = [0, 0]) {
    if (!this.open || !this.group.parent) return;
    const tall = 2 * FAR * Math.tan((camera.fov * Math.PI) / 360);
    // At some machines nothing is seen as near as FAR.
    const far = Math.max(1, (camera.near * 1.3) / FAR);
    if (this.aside) {
      // The picture is moved aside to make room for them, which they are not; up, over a
      // keyboard of the page, they go with it.
      const wide = tall * camera.aspect;
      const scale = Math.min((wide * Math.abs(this.aside) * 0.93) / WIDE, (tall * (1 - 2 * down) * 0.94) / HIGH);
      this.desk.scale.setScalar(far * scale);
      // At the right they lie right under the page's buttons, for the mouse to be seen below them.
      const up = this.aside > 0 && !down ? Math.max(0, (0.5 - TOP) * tall - (scale * HIGH) / 2) : 0;
      this.desk.position.set((Math.sign(this.aside) * 0.5 - this.aside / 2 + across) * wide * far, up * far, -FAR * far);
      this.dark.material.opacity = 0;
      this.place(camera);
      return;
    }
    // A millimetre of paper is as large as the page has room for, with what lies to the right of it or under it.
    const fits = (right: number, below: number) => Math.min((tall * 0.94) / (HIGH + below), (tall * camera.aspect * 0.92) / (WIDE + right));
    const { right, below } = this.beside ?? { right: 0, below: 0 };
    this.under = fits(0, below) > fits(2 * right, 0);
    const scale = this.under ? fits(0, below) : fits(2 * right, 0);
    // Over a machine in use they lie in the middle of the page, wherever its picture is moved to; enlarged (loupe.ts), it is moved no further.
    const enlarged = camera.view ? camera.view.fullHeight / camera.view.height : 1;
    this.desk.scale.setScalar(scale * far);
    this.desk.position.set((across / enlarged) * tall * camera.aspect * far, ((this.under ? (scale * below) / 2 : 0) - (down / enlarged) * tall) * far, -FAR * far);
    this.dark.position.z = -FAR * far - 0.3;
    this.dark.material.opacity = 0.78 * smooth(this.shown);
    this.place(camera);
  }

  private place(camera: PerspectiveCamera) {
    this.group.parent!.updateWorldMatrix(true, false);
    this.group.matrix.copy(this.group.parent!.matrixWorld).invert().multiply(camera.matrixWorld);
    this.group.updateMatrixWorld(true);
    if (this.fresh) this.pickUp();
  }

  /** The papers start where they lay, or from below. */
  private pickUp() {
    this.fresh = false;
    if (still()) return;
    const into = this.desk.matrixWorld.clone().invert();
    for (const slot of this.slots) {
      if (!slot.sheet.group.visible || slot.i < this.at) continue;
      // One too deep in the pile to be seen there comes from its top.
      const lay = this.from.get(this.leaves[slot.i].key) ?? this.from.get(this.leaves[0].key);
      const start = lay ? rigid(into.clone().multiply(lay.at)) : new Matrix4().makeRotationX(-0.6).setPosition(0, -HIGH * 1.3, 0);
      slot.turned = Number(lay?.turned ?? false);
      slot.sheet.cloth.lay(start);
      slot.sheet.write();
      [slot.rests, slot.rises, slot.off] = [false, true, Infinity];
    }
  }

  /** Where the sheets are in the hall, for whoever takes them out of the hands. */
  places(): Map<string, Whereabouts> {
    const { matrixWorld } = this.desk;
    const found = new Map<string, Whereabouts>();
    for (let i = 0; i <= Math.min(this.at + AFTER, this.leaves.length - 1); i += 1) {
      // Those put aside go back over the rest, and those no longer there to see with them.
      const slot = this.slotOf(Math.max(i, this.at - BEFORE));
      if (!slot) continue;
      // The one that was read last lies on top of them all.
      const over = i < this.at ? OVER + (this.at - 1 - i) * 10 : this.at ? OVER + this.at * 10 : 0;
      found.set(this.leaves[i].key, {
        at: matrixWorld.clone().multiply(new Matrix4().makeTranslation(0, 0, over)).multiply(this.home(slot)), turned: slot.turned > 0.5,
      });
    }
    return found;
  }

  /** Which sheet of the bundle a ray hits; all that lie under the top one count as it. */
  hit(ray: Raycaster): number | null {
    const meshes = new Map(this.slots.filter(({ sheet }) => sheet.group.visible)
      .flatMap(({ sheet, i }) => sheet.meshes.map((mesh) => [mesh as unknown, i] as const)));
    const [found] = ray.intersectObjects(this.slots.filter(({ sheet }) => sheet.group.visible).map(({ sheet }) => sheet.group), true);
    return found ? Math.min(this.at, meshes.get(found.object)!) : null;
  }

  // --- the hand --------------------------------------------------------------------
  /** Where a ray in the hall meets the desk. */
  spot(ray: Ray): Vector3 {
    const { origin, direction } = ray.clone().applyMatrix4(this.desk.matrixWorld.clone().invert());
    return origin.addScaledVector(direction, -origin.z / direction.z);
  }

  /** How far from its left edge a ray meets the top sheet, as a share of its width. */
  shareOf(ray: Ray) { return this.spot(ray).x / WIDE + 0.5; }

  /** A finger or the mouse is put on the papers. */
  grab(ray: Ray) { this.hand = { start: this.spot(ray), far: new Vector3(), grip: new Vector3(), on: new Vector3(), slot: null, back: false }; }

  drag(ray: Ray) {
    const { hand } = this;
    if (!hand) return;
    const far = hand.far.copy(this.spot(ray)).sub(hand.start);
    if (!hand.slot) {
      if (far.length() < HOLD) return;
      hand.back = far.x > Math.abs(far.y) && this.at > 0;
      hand.slot = this.slotOf(hand.back ? this.at - 1 : this.at);
      if (!hand.slot) { this.hand = null; return; }
      hand.grip.copy(hand.start);
      if (hand.back) hand.grip.x = -ASIDE + WIDE * 0.45;
      hand.on.copy(hand.grip);
      if (hand.back) hand.on.x += ASIDE;
      hand.slot.sheet.cloth.grab(hand.grip);
      hand.slot.rests = false;
    }
    const by = hand.back ? REACH : 1;
    hand.slot.sheet.cloth.drag(new Vector3(
      hand.grip.x + far.x * by, hand.grip.y + far.y, Math.min(85, far.length() * 0.8),
    ));
  }

  /** Lets go: 1 when the top sheet was put aside, -1 when the last one was brought back. */
  letGo(): -1 | 0 | 1 {
    const { hand } = this;
    this.hand = null;
    if (!hand?.slot) return 0;
    hand.slot.sheet.cloth.letGo();
    if (hand.far.length() < GO) return 0;
    if (hand.back) return hand.far.x > GO ? -1 : 0;
    // To the right is the way back, of which there is none here.
    return hand.far.x > Math.abs(hand.far.y) ? 0 : 1;
  }

  dispose() {
    this.group.removeFromParent();
    for (const { sheet } of this.slots) sheet.dispose();
    this.dark.geometry.dispose();
    this.dark.material.dispose();
  }
}
