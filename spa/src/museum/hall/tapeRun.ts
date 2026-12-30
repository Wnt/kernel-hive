// A tape that runs through vacuum columns, drawn anew as its two loops go up and down. The model tells where the rollers
// are; its own drawing of the tape follows the same rules (blender/hq/machines/tape_ibm7094/run.py) and stands still.
import { BufferAttribute, BufferGeometry, Mesh, Sphere, Vector3, type Object3D } from 'three';
import type { Panel } from './lightPanels';

type Two = [number, number];
type Circle = [x: number, y: number, radius: number];
/** Millimetres from the middle of the unit, seen from the front; the right half, of which the left one is the mirror. */
export interface Runs {
  reel: Two;
  /** Radius of the tape on the file reel at the left and on the machine reel at the right. */
  packs: Two;
  outer: Circle;
  idler: Circle;
  guide: Circle;
  head: Two;
  /** The two legs of a loop, and the top and bottom of a column. */
  column: Two;
  span: Two;
  wide: number;
  edge: number;
}

/** Radians between two points of a bend, and the least change of a loop that is drawn, as a share of its column. */
const [BEND, LEAST] = [0.26, 5e-4];

/** From the head to a reel. A positive radius is passed with the circle on the left, a negative one with it on the right. */
function halfRun({ reel, outer, idler: [ix, iy, ir], guide, head, column: [a, b], span: [top, bottom] }: Runs, pack: number, share: number): Two[] {
  const r = (b - a) / 2;
  const ring: Circle[] = [
    [...head, 0], guide, [ix, iy, -ir], [(a + b) / 2, top + (bottom - top) * share + r, r], outer, [...reel, -pack],
  ];
  const ways = ring.slice(1).map(([x, y, to], i) => {
    const [fromX, fromY, from] = ring[i];
    const [dx, dy] = [x - fromX, y - fromY];
    return Math.atan2(dy, dx) + Math.asin((from - to) / Math.hypot(dx, dy));
  });
  const out: Two[] = [head];
  ring.slice(1).forEach(([x, y, radius], i) => {
    const way = ways[i];
    const full = 2 * Math.PI;
    let turn = i + 1 < ways.length ? (((ways[i + 1] - way) % full) + full) % full : 0;
    if (radius < 0 && turn) turn -= full;
    const steps = turn ? 1 + Math.ceil(Math.abs(turn) / BEND) : 0;
    for (let j = 0; j <= steps; j += 1) {
      const at = way + (steps ? (turn * j) / steps : 0);
      out.push([x + radius * Math.sin(at), y - radius * Math.cos(at)]);
    }
  });
  return out;
}

/** From the file reel to the machine reel, with the loops so far down their columns. */
export function tapePath(runs: Runs, [left, right]: Two): Two[] {
  const mirrored = halfRun(runs, runs.packs[0], left).reverse().map(([x, y]): Two => [-x, y]);
  return [...mirrored, ...halfRun(runs, runs.packs[1], right)];
}

/** The mesh of the model keeps its material. All of the new tape has the colour and the shade of one place of the old. */
export class TapeRun {
  private mesh: Mesh | null = null;
  private shown: Two = [NaN, NaN];
  private paints: { name: string; size: number; face: ArrayLike<number>; rim: ArrayLike<number> }[] = [];

  constructor(readonly node: Object3D, private runs: Runs) {
    node.traverse((part) => { if (part instanceof Mesh) this.mesh ??= part; });
    if (this.mesh) this.sample(this.mesh.geometry as BufferGeometry);
  }

  /** The rim faces the visitor, the tape itself does not. */
  private sample({ index, attributes }: BufferGeometry) {
    const { position, normal } = attributes;
    const [a, b] = this.runs.column;
    // Where a loop turns at its lowest, light comes in from the front.
    const middle = (facing: boolean) => {
      let [best, far] = [0, Infinity];
      for (let i = 0; i < (index?.count ?? position.count); i += 3) {
        const at = index ? index.getX(i) : i;
        if (Math.abs(normal.getZ(at)) > 0.7 !== facing) continue;
        const away = Math.hypot(position.getX(at) - (a + b) / 2, (position.getY(at) - this.runs.span[1]) / 4);
        if (away < far) [best, far] = [i, away];
      }
      return [0, 1, 2].map((i) => (index ? index.getX(best + i) : best + i));
    };
    const [face, rim] = [middle(false), middle(true)];
    for (const [name, attribute] of Object.entries(attributes)) {
      if (name === 'position' || name === 'normal') continue;
      const mean = (corners: number[]) => Array.from({ length: attribute.itemSize }, (_, k) => (
        corners.reduce((sum, at) => sum + attribute.getComponent(at, k), 0) / corners.length));
      this.paints.push({ name, size: attribute.itemSize, face: mean(face), rim: mean(rim) });
    }
  }

  show(panel: Panel): boolean {
    const loops = panel.loopsOf?.(this.node.name);
    if (!loops || !this.mesh || loops.every((share, i) => Math.abs(share - this.shown[i]) < LEAST)) return false;
    this.shown = loops;
    this.draw(tapePath(this.runs, loops));
    return true;
  }

  /** Four points for each of the path: the tape from front to back, and its rim. */
  private draw(path: Two[]) {
    const { mesh, runs: { wide, edge } } = this;
    const had = mesh!.geometry as BufferGeometry;
    const kept = had.userData.path === path.length;
    const geometry = kept ? had : this.make(path.length);
    const { position, normal } = geometry.attributes;
    path.forEach(([x, y], i) => {
      const [[ax, ay], [bx, by]] = [path[Math.max(0, i - 1)], path[Math.min(path.length - 1, i + 1)]];
      const long = Math.hypot(bx - ax, by - ay) || 1;
      const [nx, ny] = [(ay - by) / long, (bx - ax) / long];
      const at = 4 * i;
      const half = edge / 2;
      position.setXYZ(at, x, y, 0);
      position.setXYZ(at + 1, x, y, -wide);
      position.setXYZ(at + 2, x - nx * half, y - ny * half, 0);
      position.setXYZ(at + 3, x + nx * half, y + ny * half, 0);
      normal.setXYZ(at, nx, ny, 0);
      normal.setXYZ(at + 1, nx, ny, 0);
    });
    position.needsUpdate = true;
    normal.needsUpdate = true;
    if (kept) return;
    mesh!.geometry = geometry;
    had.dispose();
  }

  private make(count: number) {
    const geometry = new BufferGeometry();
    const fresh = (size: number) => new BufferAttribute(new Float32Array(4 * count * size), size);
    geometry.setAttribute('position', fresh(3));
    const normal = fresh(3);
    for (let i = 0; i < 4 * count; i += 1) normal.setXYZ(i, 0, 0, 1);
    geometry.setAttribute('normal', normal);
    for (const { name, size, face, rim } of this.paints) {
      const paint = fresh(size);
      for (let i = 0; i < 4 * count; i += 1) paint.array.set(i % 4 < 2 ? face : rim, i * size);
      geometry.setAttribute(name, paint);
    }
    const corners: number[] = [];
    for (let i = 0; i + 1 < count; i += 1) {
      for (const at of [4 * i, 4 * i + 2]) corners.push(at, at + 1, at + 5, at, at + 5, at + 4);
    }
    geometry.setIndex(corners);
    const { reel: [x, y], span: [, bottom] } = this.runs;
    geometry.boundingSphere = new Sphere(new Vector3(0, (y + bottom) / 2, 0), Math.hypot(x, y - bottom));
    geometry.userData.path = count;
    return geometry;
  }
}
