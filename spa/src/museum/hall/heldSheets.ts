// Sheets of paper held before the eyes: a row of them, one in the middle, over
// a darkened hall. The next one is a swipe away, and a sheet printed on both
// sides turns over.
import { Group, Mesh, MeshBasicMaterial, PlaneGeometry, type PerspectiveCamera, type Raycaster } from 'three';
import type { Pages, Paper } from './pages';
import { asItIs } from './picture';

/** One sheet: its sides, and the words it is known by. */
export interface Leaf { key: string; pages: string[]; words: string }

const FAR = 0.5; // metres before the eye
const SHAPE = 210 / 297;
const GAP = 1.07;
/** The sheet in the middle and those on its way in from both sides. */
const POOL = 7;
const still = () => window.matchMedia('(prefers-reduced-motion: reduce)').matches;

/** A plane whose picture starts at its top left, as all pictures here do. */
export function sheetShape(wide: number, high: number) {
  const shape = new PlaneGeometry(wide, high);
  const { uv } = shape.attributes;
  for (let i = 0; i < uv.count; i += 1) uv.setY(i, 1 - uv.getY(i));
  return shape;
}

export class HeldSheets {
  readonly group = new Group();
  leaves: Leaf[] = [];
  at = 0;
  /** The side of the middle sheet that is up. */
  side = 0;
  private slide = 0;
  private shown = 0;
  private turned = 1;
  private dark = new Mesh(new PlaneGeometry(20, 20), new MeshBasicMaterial({
    color: '#120d0a', transparent: true, depthTest: false, depthWrite: false, toneMapped: false,
  }));
  private pool: Paper[];

  constructor(private pages: Pages) {
    this.group.matrixAutoUpdate = false;
    this.group.visible = false;
    this.dark.renderOrder = 20;
    asItIs(this.dark);
    this.dark.position.z = -FAR - 0.01;
    this.group.add(this.dark);
    const shape = sheetShape(1, 1);
    this.pool = Array.from({ length: POOL }, () => {
      const paper = new Mesh(shape, new MeshBasicMaterial({
        transparent: true, depthTest: false, depthWrite: false, toneMapped: false,
      }));
      paper.renderOrder = 21;
      asItIs(paper);
      this.group.add(paper);
      return paper;
    });
  }

  get open() { return this.leaves.length > 0; }

  get leaf(): Leaf | null { return this.leaves[this.at] ?? null; }

  show(leaves: Leaf[], at = 0) {
    this.leaves = leaves;
    this.at = Math.min(Math.max(0, at), Math.max(0, leaves.length - 1));
    [this.slide, this.side, this.turned] = [this.at, 0, 1];
    this.shown = 0;
    this.group.visible = this.open;
    this.lay();
  }

  /** The sheet so many further on; at the end of the row nothing happens. */
  step(by: number) {
    const next = Math.min(this.leaves.length - 1, Math.max(0, this.at + by));
    if (next === this.at) return false;
    [this.at, this.side, this.turned] = [next, 0, 1];
    this.lay();
    return true;
  }

  /** Turns the middle sheet over; false when nothing is on its other side. */
  turn() {
    if ((this.leaf?.pages.length ?? 0) < 2) return false;
    this.side = 1 - this.side;
    this.turned = 0;
    return true;
  }

  /** Gives the sheets near the middle their pictures. */
  private lay() {
    for (let i = this.at - 3; i <= this.at + 3; i += 1) {
      const paper = this.pool[((i % POOL) + POOL) % POOL];
      const leaf = this.leaves[i];
      paper.userData.at = i;
      paper.visible = leaf !== undefined;
      // One ahead and one behind are fetched before they are asked for.
      if (leaf && Math.abs(i - this.at) < 2) this.pages.print(paper, leaf.pages[i === this.at ? this.side : 0] ?? null);
    }
  }

  update(dt: number): boolean {
    if (!this.open) return false;
    const before = [this.slide, this.shown, this.turned];
    const towards = (from: number, to: number) => {
      const next = from + (to - from) * (1 - Math.exp(-11 * dt));
      return still() || Math.abs(next - to) < 2e-3 ? to : next;
    };
    const half = this.turned < 0.5;
    this.slide = towards(this.slide, this.at);
    this.shown = towards(this.shown, 1);
    this.turned = Math.min(1, this.turned + dt / 0.35);
    // On its edge the sheet shows neither side: there the picture changes.
    if (half && this.turned >= 0.5) this.lay();
    return [this.slide, this.shown, this.turned].some((value, i) => value !== before[i]);
  }

  /** Keeps the sheets before the eye, wherever it is. */
  hold(camera: PerspectiveCamera) {
    if (!this.open || !this.group.parent) return;
    const tall = 2 * FAR * Math.tan((camera.fov * Math.PI) / 360);
    const wide = tall * camera.aspect;
    const high = Math.min(tall * 0.94, (wide * 0.92) / SHAPE);
    this.dark.material.opacity = 0.78 * this.shown;
    for (const paper of this.pool) {
      const off = (paper.userData.at as number) - this.slide;
      const middle = paper.userData.at === this.at;
      const edge = middle ? Math.max(0.01, Math.abs(Math.cos(Math.PI * this.turned))) : 1;
      paper.position.set(off * high * SHAPE * GAP, (this.shown - 1) * tall * 0.4, -FAR);
      paper.scale.set(high * SHAPE * edge, high, 1);
      paper.material.opacity = this.shown * (middle ? 1 : 0.62);
    }
    this.group.parent.updateWorldMatrix(true, false);
    this.group.matrix.copy(this.group.parent.matrixWorld).invert().multiply(camera.matrixWorld);
    this.group.updateMatrixWorld(true);
  }

  /** Which sheet of the row a ray hits. */
  hit(ray: Raycaster): number | null {
    const [found] = ray.intersectObjects(this.pool.filter(({ visible }) => visible), false);
    return found ? found.object.userData.at as number : null;
  }
}
