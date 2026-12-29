// Loose sheets that lie in piles: in the printer's bin or on a table. A hand lifts
// one off its pile, and let go of it falls back or onto another. Millimetres in
// the space of the thing they lie on. At rest they are not worked out at all.
import { MeshStandardMaterial, Matrix4, Plane, Quaternion, Raycaster, Vector3, type Object3D, type Ray } from 'three';
import type { Forces } from './cloth';
import type { Pages } from './pages';
import { rigid, Sheet, type Leaf, type Whereabouts } from './sheet';

/** A sheet lying somewhere: its middle, how far its front edge dips and its size. */
export interface Lying { at: [number, number, number]; dip: number; size: [number, number] }
/** Where a pile lies, how many sheets of it are there to see, how untidy it is (0 to 1), and how
 *  many from the top down are printed while they lie there: the others are white, and their
 *  pictures are not fetched before they are taken in hand. A pile that is `bound` is one
 *  document: its first page is on top, however its leaves came. On a `down` one a sheet lies on
 *  the side that was up before, as on the glass of a scanner, `spin` turned to its left. */
export interface Spread { lying: Lying; most: number; untidy: number; printed: number; bound?: boolean; down?: boolean; spin?: number }

const THICK = 0.6; // mm from one sheet of a pile to the next
const FEED_S = 1.1;
/** A sheet that falls longer than this is put where it belongs. */
const FALL_S = 2.5;
/** Millimetres between two sheets that fall together. */
const APART = 6;
/** And between one that is drawn off a pile and the pile. */
const DRAWN = 2;
/** How eagerly a sheet goes along with the hand that holds it, per second. */
const ALONG = 24;
/** A sheet that is laid on its other side is turned over so long, and lifted so high for it. */
const [FLIP_S, FLIP_UP] = [0.75, 140];
const quarter = Math.PI / 2;
const turnedOver = new Matrix4().makeRotationY(Math.PI);
const still = () => typeof window !== 'undefined' && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/** From falling freely, 0, to being laid straight, 1. */
const settling = (since: number) => Math.min(1, Math.max(0, (since - 0.6) * 2));

/** The same odd number between -1 and 1 for the same sheet each time. */
export function oddOf(key: string, salt: number) {
  let sum = salt * 7919;
  for (const letter of key) sum = (sum * 31 + letter.charCodeAt(0)) % 104729;
  return Math.sin(sum);
}

interface Item<Pile extends string> {
  leaf: Leaf; pile: Pile; sheet: Sheet; home: Matrix4; high: number;
  /** It lies on its printed side, as one put it down. */
  turned: boolean;
  does: 'lie' | 'fall' | 'hang' | 'feed';
  /** Seconds since it does so. */
  since: number;
  /** The pile it is on its way from, and which points of it are off that already. */
  left?: { pile: Pile; off: Uint8Array };
  /** Where it was when a hand took hold of it on its way out of the printer. */
  caught?: Matrix4;
  /** Where the hand let go of it. */
  carried?: Matrix4;
  /** Where it was when it began to be turned over on its way. */
  flips?: Matrix4;
}

export class LooseSheets<Pile extends string> {
  private items = new Map<string, Item<Pile>>();
  private hidden = new Set<string>();
  /** The sheets of each pile from the top down, as they came to it. */
  private orders = new Map<Pile, string[]>();
  private grip: { item: Item<Pile>; from: Vector3; at: Vector3; plane: Plane; eye: Vector3 } | null = null;
  private paper = new MeshStandardMaterial({ color: '#f6f4ee', roughness: 0.92 });

  /** `solid` keeps a point, `high` above the foot of its pile, out of the thing they lie on.
   *  `slot`: where a new sheet comes out of a printer, in the way it slides.
   *  `lift`: how much nearer to the eye a hand has to carry a sheet of a pile to keep it off the thing. */
  constructor(
    private root: Object3D,
    private pages: Pages,
    private spreads: Record<Pile, Spread>,
    private solid: (at: Float32Array, i: number, high: number) => void,
    private slot = 0,
    private lift: ((pile: Pile, at: Vector3, eye: Vector3) => number) | null = null,
  ) {}

  /** What lies on each pile now, the newest first. What comes to a pile lies on top of what is
   *  there, and a sheet that goes from one to another falls there; `fed` has just been printed. */
  lay(piles: Record<Pile, Leaf[]>, fed: string | null = null) {
    const there = new Set<string>();
    for (const pile of Object.keys(piles) as Pile[]) {
      const sorted = this.asTheyLie(piles[pile], pile);
      this.orders.set(pile, sorted.map(({ key }) => key));
      const seen = sorted.slice(0, this.spreads[pile].most);
      seen.forEach((leaf, i) => {
        there.add(leaf.key);
        this.put(leaf, pile, seen.length - 1 - i, leaf.key === fed, i < this.spreads[pile].printed);
      });
    }
    for (const [key, item] of this.items) if (!there.has(key)) this.remove(item);
  }

  /** Papers to take up: the piles' own as they lie, one pile after the other, and then the rest. */
  asTaken(leaves: Leaf[]): Leaf[] {
    const all = [...this.orders.values()].flat();
    const at = ({ key }: Leaf) => { const i = all.indexOf(key); return i < 0 ? Infinity : i; };
    return [...leaves].sort((a, b) => (at(a) === at(b) ? 0 : at(a) - at(b)));
  }

  /** Those of a pile from the top down; those that are new to it first. */
  private asTheyLie(leaves: Leaf[], pile: Pile): Leaf[] {
    if (this.spreads[pile].bound) return leaves;
    const at = (key: string) => (this.orders.get(pile) ?? []).indexOf(key);
    return [...leaves].sort((a, b) => at(a.key) - at(b.key));
  }

  private put(leaf: Leaf, pile: Pile, order: number, fed: boolean, printed: boolean) {
    const { lying: { at: [x, y, z], dip, size }, untidy, down = false, spin = 0 } = this.spreads[pile];
    const odd = (salt: number) => oddOf(leaf.key, salt) * untidy;
    const known = this.items.get(leaf.key);
    const home = new Matrix4().makeRotationX(dip - quarter).multiply(new Matrix4().makeRotationZ(odd(1) * 0.05 + spin))
      .setPosition(x + odd(2) * 5, y + order * THICK, z + odd(3) * 5);
    const over = known !== undefined && down !== Boolean(this.spreads[known.pile].down);
    const turned = known ? known.turned !== over : down;
    if (turned) home.multiply(turnedOver);
    const high = order * THICK;
    if (known) {
      const moves = known.pile !== pile;
      if (moves) known.left = { pile: known.pile, off: new Uint8Array(known.sheet.cloth.at.length / 3) };
      if (over) [known.flips, known.left] = [known.does === 'fall' && known.carried ? known.carried : known.home, undefined];
      Object.assign(known, { leaf, pile, home, high, turned });
      if (moves && known.does !== 'hang') this.drop(known);
      if (known.does === 'lie') this.rest(known);
    } else {
      const sheet = new Sheet(size, this.paper);
      const item: Item<Pile> = { leaf, pile, sheet, home, high, turned, does: 'lie', since: 0 };
      this.items.set(leaf.key, item);
      this.root.add(sheet.group);
      sheet.group.updateMatrixWorld(true);
      this.rest(item);
      if (fed && !still()) {
        [item.does, item.since] = ['feed', 0];
        sheet.cloth.lay(this.fed(item));
        sheet.write();
      }
    }
    const { sheet } = this.items.get(leaf.key)!;
    sheet.print(this.pages, printed ? leaf : null);
    sheet.group.visible = !this.hidden.has(leaf.key);
  }

  private remove(item: Item<Pile>) {
    if (this.grip?.item === item) this.grip = null;
    this.items.delete(item.leaf.key);
    item.sheet.dispose();
  }

  private rest(item: Item<Pile>) {
    item.does = 'lie';
    [item.left, item.flips] = [undefined, undefined];
    item.sheet.cloth.lay(item.home);
    item.sheet.write();
  }

  private drop(item: Item<Pile>) {
    [item.does, item.since] = ['fall', 0];
    if (still()) this.rest(item);
  }

  /** Where a sheet on its way out of the printer is: behind its place, and above it. */
  private fed({ home, since }: Item<Pile>) {
    const back = (1 - Math.min(1, since / FEED_S)) * 297;
    const { elements: m } = home;
    const up = 14;
    return home.clone().setPosition(m[12] + m[4] * back + m[8] * up, m[13] + m[5] * back + m[9] * up, m[14] + m[6] * back + m[10] * up);
  }

  /** A sheet comes to lie on top of its pile the next time they are laid. */
  raise(key: string) {
    for (const [pile, order] of this.orders) {
      if (order.includes(key)) this.orders.set(pile, [key, ...order.filter((other) => other !== key)]);
    }
  }

  /** Those in a visitor's hands are not here. */
  hide(keys: Iterable<string>) {
    this.hidden = new Set(keys);
    for (const [key, { sheet }] of this.items) sheet.group.visible = !this.hidden.has(key);
  }

  /** They fall back from where the hands had them (Bundle.places), with the side up that was up. */
  comeBack(from: ReadonlyMap<string, Whereabouts>) {
    this.root.updateWorldMatrix(true, false);
    const into = this.root.matrixWorld.clone().invert();
    for (const key of this.hidden) {
      const [item, at] = [this.items.get(key), from.get(key)];
      if (!item || !at) continue;
      if (item.turned !== at.turned) item.home.multiply(turnedOver);
      item.turned = at.turned;
      item.sheet.cloth.lay(rigid(into.clone().multiply(at.at)));
      item.sheet.write();
      [item.left, item.flips] = [undefined, undefined];
      this.drop(item);
    }
    this.hide([]);
  }

  /** Where each sheet lies in the hall, for the hands that take them up (Bundle.show). */
  places(): Map<string, Whereabouts> {
    this.root.updateWorldMatrix(true, false);
    return new Map([...this.items].map(([key, { home, turned }]) => [key, { at: this.root.matrixWorld.clone().multiply(home), turned }]));
  }

  /** All of them, those in a visitor's hands too. */
  get sheets(): Object3D[] { return [...this.items.values()].map(({ sheet }) => sheet.group); }

  shapesOf(pile: Pile): Object3D[] {
    return [...this.items.values()].filter((item) => item.pile === pile && item.sheet.group.visible).map(({ sheet }) => sheet.group);
  }

  /** The sheet a ray hits first. */
  hit(ray: Raycaster): { pile: Pile; key: string; distance: number; point: Vector3 } | null {
    const meshes = new Map([...this.items.values()].filter(({ sheet }) => sheet.group.visible)
      .flatMap((item) => item.sheet.meshes.map((mesh) => [mesh as Object3D, item] as const)));
    const [found] = ray.intersectObjects([...meshes.keys()], false);
    const item = found && meshes.get(found.object);
    return item ? { pile: item.pile, key: item.leaf.key, distance: found.distance, point: found.point } : null;
  }

  // --- the hand ------------------------------------------------------------------
  private rayHere(ray: Ray) { return ray.clone().applyMatrix4(this.root.matrixWorld.clone().invert()); }

  /** Takes hold of the sheet under a ray in the hall. */
  grab(ray: Ray): boolean {
    const found = this.hit(new Raycaster(ray.origin, ray.direction));
    const item = found && this.items.get(found.key);
    if (!item) return false;
    item.caught = item.does === 'feed' ? this.fed(item) : undefined;
    const from = this.root.worldToLocal(found.point.clone());
    const eye = this.rayHere(ray).direction.normalize().negate();
    item.sheet.cloth.grab(from);
    item.does = 'hang';
    this.grip = { item, from, at: from.clone(), plane: new Plane().setFromNormalAndCoplanarPoint(eye, from), eye };
    return true;
  }

  /** The hand goes on, and lifts the sheet towards the eye the farther it goes. */
  drag(ray: Ray) {
    const { grip } = this;
    const to = grip && this.rayHere(ray).intersectPlane(grip.plane, new Vector3());
    if (!to) return;
    to.addScaledVector(grip.eye, Math.min(60, to.distanceTo(grip.from) * 0.4));
    // Nearer to the eye it is still under the finger.
    to.addScaledVector(grip.eye, this.lift?.(grip.item.pile, to, grip.eye) ?? 0);
    const point = new Float32Array(to.toArray());
    this.solid(point, 0, 0);
    to.fromArray(point);
    grip.item.sheet.cloth.drag(grip.at.copy(to));
  }

  /** The sheet in the hand, and whether its printed side is down. */
  get inHand(): { key: string; pile: Pile; turned: boolean } | null {
    const { item } = this.grip ?? {};
    return item ? { key: item.leaf.key, pile: item.pile, turned: item.turned } : null;
  }

  /** Lets go of it, and says which sheet it was, from which pile, and how far it was carried. */
  letGo(): { key: string; pile: Pile; far: number } | null {
    const { grip } = this;
    if (!grip) return null;
    const { item, from, at } = grip;
    this.grip = null;
    item.sheet.cloth.letGo();
    [item.carried, item.flips] = [this.whither(item, from, at), undefined];
    this.drop(item);
    return { key: item.leaf.key, pile: item.pile, far: from.distanceTo(at) };
  }

  /** Moves on by dt seconds and says whether anything moved. */
  update(dt: number): boolean {
    let moved = false;
    const under: Partial<Record<Pile, Item<Pile>>> = {};
    const tops: Partial<Record<Pile, Item<Pile>>> = {};
    for (const item of this.items.values()) {
      if (item.does === 'lie' && item.sheet.group.visible && item.high >= (tops[item.pile]?.high ?? 0)) tops[item.pile] = item;
    }
    // From the lowest up, as each stays over the one below.
    for (const item of [...this.items.values()].sort((a, b) => a.high - b.high)) {
      if (item.does === 'lie') {
        if (item.sheet.group.visible) under[item.pile] = item;
        continue;
      }
      moved = true;
      item.since += dt;
      if (item.flips && item.since > FLIP_S) [item.flips, item.since] = [undefined, 0.6];
      const { since, sheet, high } = item;
      const forces = this.forces(item);
      const { speed, off } = sheet.cloth.update(dt, { ...forces, solid: item.flips ? undefined : (at, i) => this.solid(at, i, high) });
      const below = under[item.pile];
      if (below && !item.flips) {
        const gap = item.does === 'fall' ? APART + (high - below.high - APART) * settling(since) : item.does === 'hang' ? DRAWN : THICK;
        sheet.cloth.stayOver(below.sheet.cloth, gap, { under: below.turned });
      }
      if (item.does !== 'hang') under[item.pile] = item;
      this.passOver(item, tops);
      if (item.does === 'feed' && since > FEED_S) this.drop(item);
      else if (item.does === 'fall' && !item.flips && ((off < 1 && speed < 40) || since > FALL_S)) this.rest(item);
      sheet.write();
    }
    return moved;
  }

  /** On its way it stays over the pile it comes from, until it has slid off that, and in the hand
   *  over what lies below its own. */
  private passOver({ sheet: { cloth }, pile, does, left }: Item<Pile>, tops: Partial<Record<Pile, Item<Pile>>>) {
    const from = left && tops[left.pile];
    if (from) cloth.stayOver(from.sheet.cloth, DRAWN, { under: from.turned }, left.off);
    if (does !== 'hang') return;
    for (const top of Object.values(tops) as Item<Pile>[]) {
      if (this.spreads[top.pile].lying.at[1] < this.spreads[pile].lying.at[1]) cloth.stayOver(top.sheet.cloth, DRAWN, { under: top.turned });
    }
  }

  /** Where the hand has brought a sheet, all of it as far as the point it is held at. */
  private whither({ home, caught }: Item<Pile>, from: Vector3, at: Vector3) { return new Matrix4().makeTranslation(at.clone().sub(from)).multiply(caught ?? home); }

  /** On its way over to its other side, lifted so that it does not turn through what it lies on. */
  private flipping({ home, since }: Item<Pile>, from: Matrix4) {
    const k = Math.min(1, since / (FLIP_S - 0.1));
    const along = k * k * (3 - 2 * k);
    const [start, end] = [new Vector3().setFromMatrixPosition(from), new Vector3().setFromMatrixPosition(home)];
    const at = start.clone().lerp(end, along);
    // High up while it passes over the printer.
    const [low, high] = [Math.min(start.y, end.y), Math.max(start.y, end.y)];
    const share = end.y > start.y ? along : 1 - along;
    at.y = low + (high - low) * Math.min(1, share * 2.5) + Math.sin(along * Math.PI) * FLIP_UP + 4;
    return new Matrix4().makeRotationFromQuaternion(new Quaternion().setFromRotationMatrix(from).slerp(new Quaternion().setFromRotationMatrix(home), along)).setPosition(at);
  }

  private forces(item: Item<Pile>): Forces {
    const { does, since, home } = item;
    const falls = { gravity: 9810, air: 7 };
    if (does === 'hang') {
      // The whole of it goes the way the hand goes, or it would fold when it is pushed.
      return { home: this.grip ? this.whither(item, this.grip.from, this.grip.at) : home, pull: () => ALONG, lift: 0, ...falls };
    }
    if (item.flips) return { home: this.flipping(item, item.flips), pull: () => 34, gravity: 0, air: 0 };
    if (does === 'fall') {
      const eager = Math.min(24, 5 + since * 9);
      // Once it lies there it is laid straight, and its corners stand up again.
      const lift = settling(since);
      return { home, pull: () => eager, lift, gravity: falls.gravity * (1 - lift), air: falls.air };
    }
    // Only what is still between the printer's rollers is held.
    const at = this.fed(item);
    const { elements: m } = at;
    return { home: at, pull: (x, y) => (m[2] * x + m[6] * y + m[14] < this.slot ? 90 : 0), ...falls };
  }

  dispose() {
    for (const item of [...this.items.values()]) this.remove(item);
    this.paper.dispose();
  }
}
