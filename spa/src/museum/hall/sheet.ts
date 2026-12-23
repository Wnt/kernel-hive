// A sheet of paper to look at: the grid of points of cloth.ts with a page on each side.
import { BackSide, BufferAttribute, BufferGeometry, FrontSide, Group, Mesh, PlaneGeometry, type Matrix4 } from 'three';
import { Cloth } from './cloth';
import type { Page, Pages, Paper } from './pages';

/** One sheet: its one or two sides, and the words it is known by. */
export interface Leaf { key: string; pages: Page[]; words: string }

/** Where a sheet is in the hall, and whether it lies on its printed side. */
export interface Whereabouts { at: Matrix4; turned: boolean }

export const A4: [number, number] = [210, 297];

/** A flat sheet whose picture starts at its top left, as all pictures here do. */
export function sheetShape(wide: number, high: number) {
  const shape = new PlaneGeometry(wide, high);
  const { uv } = shape.attributes;
  for (let i = 0; i < uv.count; i += 1) uv.setY(i, 1 - uv.getY(i));
  return shape;
}

/** The place and the turn of a matrix, without what makes things larger or smaller. */
export function rigid(matrix: Matrix4): Matrix4 {
  const made = matrix.clone();
  const { elements: m } = made;
  for (const i of [0, 4, 8]) {
    const long = Math.hypot(m[i], m[i + 1], m[i + 2]) || 1;
    for (let k = i; k < i + 3; k += 1) m[k] /= long;
  }
  return made;
}

export class Sheet {
  readonly group = new Group();
  readonly cloth: Cloth;
  /** The printed side and the other one. */
  private sides: Paper[];
  private tint: BufferAttribute | null = null;

  /** `shaded`: paper that no lamp shines on gets its light and shade by `shade`. */
  constructor([wide, high]: [number, number], material: Paper['material'], { stiff = undefined as number | undefined, shaded = false } = {}) {
    this.cloth = new Cloth(wide, high, stiff);
    const { at, normals, own } = this.cloth;
    const [across, down] = [Cloth.across, Cloth.down];
    const corners: number[] = [];
    for (let y = 0; y < down; y += 1) {
      for (let x = 0; x < across; x += 1) {
        const [a, b] = [y * (across + 1) + x, (y + 1) * (across + 1) + x];
        corners.push(a, b, a + 1, b, b + 1, a + 1);
      }
    }
    const [position, normal] = [new BufferAttribute(at, 3), new BufferAttribute(normals, 3)];
    if (shaded) this.tint = new BufferAttribute(new Float32Array(at.length).fill(1), 3);
    this.sides = [1, -1].map((way) => {
      const shape = new BufferGeometry();
      // All pictures here start at their top left.
      const uv = Float32Array.from({ length: (at.length / 3) * 2 }, (_, i) => {
        const j = Math.floor(i / 2) * 3;
        return i % 2 ? 0.5 - own[j + 1] / high : 0.5 + (way * own[j]) / wide;
      });
      shape.setIndex(corners).setAttribute('position', position).setAttribute('normal', normal)
        .setAttribute('uv', new BufferAttribute(uv, 2));
      if (this.tint) shape.setAttribute('color', this.tint);
      const paint = material.clone();
      paint.side = way > 0 ? FrontSide : BackSide;
      return new Mesh(shape, paint);
    });
    this.group.add(...this.sides);
  }

  get meshes(): readonly Paper[] { return this.sides; }

  print(pages: Pages, leaf: Leaf | null) { this.sides.forEach((side, i) => pages.print(side, leaf?.pages[i] ?? null)); }

  /** After the paper has moved. */
  write() {
    for (const { geometry } of this.sides) {
      geometry.attributes.position.needsUpdate = true;
      geometry.attributes.normal.needsUpdate = true;
    }
    const [front, back] = this.sides;
    front.geometry.computeBoundingSphere();
    back.geometry.boundingSphere = front.geometry.boundingSphere;
  }

  /** How bright each point of it is, 0 to 1. */
  shade(bright: (i: number) => number) {
    const { tint } = this;
    if (!tint) return;
    for (let i = 0; i < tint.count; i += 1) {
      const light = bright(i);
      tint.setXYZ(i, light, light, light);
    }
    tint.needsUpdate = true;
  }

  dispose() {
    this.group.removeFromParent();
    for (const { geometry, material } of this.sides) { geometry.dispose(); material.dispose(); }
  }
}
