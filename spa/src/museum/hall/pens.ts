// The ballpoint and the marker beside the printer: how they look, and how they are
// used on a sheet held before the eyes. On the desk of a Bundle all is in the
// millimetres of its top sheet.
import {
  Color, Float32BufferAttribute, Group, LatheGeometry, Mesh, MeshBasicMaterial, MeshStandardMaterial, Points, PointsMaterial, Quaternion,
  Vector2, Vector3,
  BufferGeometry, type Object3D, type Ray,
} from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import type { Bundle } from './bundle';
import { WHOLE, type Ink, type PenName } from './ink';
import type { Pages } from './pages';
import { asItIs } from './picture';
import { A4 } from './sheet';

const [WIDE, HIGH] = A4;
/** Each part of a pen: its colour, and its outline as radius and height over the tip. */
type Part = [color: string, ...outline: [number, number][]];
const PARTS: Record<PenName, Part[]> = {
  ball: [
    ['#c9a25a', [0, 0], [0.5, 0.3], [1.1, 3], [1.2, 5]],
    ['#c9ccd2', [1.2, 5], [2, 7], [3.9, 19], [4.1, 21]],
    ['#1b2f6b', [4.1, 21], [4.7, 24], [4.8, 50], [4.4, 54]],
    ['#2a4db0', [4.4, 54], [4.6, 57], [4.6, 118], [4.3, 121]],
    ['#d7dade', [4.3, 121], [4.8, 122], [4.8, 126], [3.4, 128], [2.1, 129], [2.1, 138], [1.6, 139.5], [0, 140]],
  ],
  marker: [
    ['#17171a', [0, 0], [1.6, 0.8], [2.5, 3], [2.5, 7]],
    ['#8d9096', [2.5, 7], [4.4, 8.5], [5, 18], [6.6, 21]],
    ['#1d1d21', [6.6, 21], [8, 23], [8.2, 48], [8.2, 50]],
    ['#eceae3', [8.2, 50], [8.35, 50.6], [8.35, 92], [8.2, 92.6]],
    ['#1d1d21', [8.2, 92.6], [8.2, 120], [7.4, 124], [5, 125.5], [0, 126]],
  ],
};
const THICK: Record<PenName, number> = { ball: 4.8, marker: 8.4 };
const LONG: Record<PenName, number> = { ball: 140, marker: 126 };
export const PEN_NAMES: PenName[] = ['ball', 'marker'];
export const PEN_WORDS: Record<PenName, string> = { ball: 'Ballpoint pen', marker: 'Marker' };

/** `lit`: no lamp shines on it where it is, and its light and shade are painted on. */
function penShape(name: PenName, lit: boolean): BufferGeometry {
  const clip = name === 'ball' ? 1 : 0;
  const parts = PARTS[name].map(([paint, ...outline]) => {
    const shape = new LatheGeometry(outline.map(([r, y]) => new Vector2(r, y)), 20);
    const { normal } = shape.attributes;
    const color = new Color(paint);
    const shade = (i: number) => {
      if (!lit) return 1;
      const [x, z] = [normal.getX(i), normal.getZ(i)];
      // From the upper left before it, with a thin gleam along it.
      const facing = Math.max(0, x * -0.55 + z * 0.84);
      return 0.42 + 0.62 * facing + (facing > 0.97 ? 0.35 : 0);
    };
    shape.setAttribute('color', new Float32BufferAttribute(Array.from({ length: normal.count }, (_, i) => color.toArray().map((part) => part * shade(i))).flat(), 3));
    return shape;
  });
  if (clip) {
    const strip = new LatheGeometry([new Vector2(1.2, 84), new Vector2(1.3, 124)], 8).translate(0, 0, 5.4);
    const steel = new Color('#d7dade').toArray();
    strip.setAttribute('color', new Float32BufferAttribute(Array.from({ length: strip.attributes.position.count }, () => steel).flat(), 3));
    parts.push(strip);
  }
  const whole = mergeGeometries(parts);
  for (const part of parts) part.dispose();
  return whole;
}

/** Where the two lie on the table, to the right of the printed sheets. Their tips are at the back. */
const ON_THE_TABLE: Record<PenName, { at: [number, number]; turn: number }> = {
  ball: { at: [62, 268], turn: 0.05 }, marker: { at: [92, 272], turn: -0.04 },
};

/** A pen lying on the table before the printer. */
export function penOnTable(name: PenName): Mesh<BufferGeometry, MeshStandardMaterial> {
  const pen = new Mesh(penShape(name, false), new MeshStandardMaterial({ vertexColors: true, roughness: 0.42 }));
  const { at: [x, z], turn } = ON_THE_TABLE[name];
  pen.position.set(x, THICK[name] + 0.6, z);
  pen.quaternion.setFromUnitVectors(new Vector3(0, 1, 0), new Vector3(Math.sin(turn), 0, Math.cos(turn)));
  return pen;
}

type Rest = { at: Vector3; way: Vector3 };
/** Beside the sheet, or under it on a page higher than wide. */
const restOf = (name: PenName, under: boolean): Rest => {
  const i = PEN_NAMES.indexOf(name);
  return under ? { at: new Vector3(-LONG[name] / 2, -HIGH / 2 - 17 - i * 24, 6), way: new Vector3(1, 0, 0).applyAxisAngle(new Vector3(0, 0, 1), i ? -0.03 : 0.03) }
    : { at: new Vector3(WIDE / 2 + 24 + i * 26, -70, 6), way: new Vector3(i ? -0.03 : 0.02, 1, 0).normalize() };
};
/** How it leans in the hand, and how high it is over the paper between two strokes. */
const LEAN = new Vector3(0.5, 0.72, 0.5).normalize();
const OVER = 9;
/** Room for a finger round one that lies there. */
const ROUND = 12;
const UP = new Vector3(0, 1, 0);

/** The point where a pen would touch the paper: pixels of the page, whatever its size, on a white one that keeps it off the text. */
const POINT: [color: string, wide: number][] = [['#ffffff', 5], ['#e0261b', 2.5]];

/** It is part of the picture, not of the paper: nothing of it is written, scanned or copied. */
function touchPoint(): Group {
  const point = new Group();
  POINT.forEach(([color, wide], i) => {
    const dot = new Points(new BufferGeometry().setAttribute('position', new Float32BufferAttribute([0, 0, 0], 3)), new PointsMaterial({
      color, size: wide, sizeAttenuation: false, transparent: true, depthTest: false, toneMapped: false, fog: false,
    }));
    dot.renderOrder = 41 + i;
    dot.frustumCulled = false;
    asItIs(dot);
    const { onBeforeRender } = dot;
    dot.onBeforeRender = (...given) => {
      onBeforeRender.apply(dot, given);
      // A picture that moves may be drawn smaller than the page shows it.
      const [renderer] = given;
      dot.material.size = wide * ((renderer.getRenderTarget()?.height ?? NaN) / renderer.getDrawingBufferSize(new Vector2()).y || 1);
    };
    point.add(dot);
  });
  point.visible = false;
  return point;
}

/** The pens at the sheet in hand, and the one a visitor writes with. */
export class Writer {
  /** The one in hand. */
  pen: PenName | null = null;
  private pens = new Map<PenName, { mesh: Mesh<BufferGeometry, MeshBasicMaterial>; at: Vector3; way: Quaternion }>();
  private group = new Group();
  /** Where the hand is with it; null: it waits beside the sheet. */
  private hand: Vector3 | null = null;
  /** Where the eye is. */
  private eye = new Vector3(0, 0, 1);
  private point = touchPoint();
  private down = false;
  private ready: unknown = null;
  private laid = false;

  constructor(private held: Bundle, private pages: Pages, private ink: Ink, private redraw: () => void) {
    for (const name of PEN_NAMES) {
      const mesh = new Mesh(penShape(name, true), new MeshBasicMaterial({ transparent: true, toneMapped: false, vertexColors: true }));
      mesh.renderOrder = 40;
      asItIs(mesh);
      const { onBeforeRender } = mesh;
      mesh.onBeforeRender = (...given) => {
        onBeforeRender.apply(mesh, given);
        given[0].clearDepth();
      };
      this.group.add(mesh);
      this.pens.set(name, { mesh, at: mesh.position, way: mesh.quaternion });
    }
    this.group.add(this.point);
    this.group.visible = false;
    held.desk.add(this.group);
  }

  get open() { return this.group.visible; }

  /** Lays the pens beside the sheets that were taken up, or takes them away. */
  show(there: boolean) {
    this.lift();
    [this.pen, this.hand, this.ready, this.laid] = [null, null, null, false];
    this.group.visible = there;
    this.held.beside = there ? { right: 62, below: 56 } : null;
  }

  /** The pen whose place a ray goes through: where one takes it, and puts it back. */
  at(ray: Ray): PenName | null {
    if (!this.open) return null;
    const { x, y } = this.held.spot(ray);
    return PEN_NAMES.find((name) => {
      const { at, way } = restOf(name, this.held.under);
      const [dx, dy] = [x - at.x, y - at.y];
      const along = dx * way.x + dy * way.y;
      return along > -ROUND && along < LONG[name] + ROUND && Math.abs(dx * way.y - dy * way.x) < ROUND;
    }) ?? null;
  }

  /** Takes a pen in hand; the one that is in it is put back. */
  take(pen: PenName | null) {
    this.lift();
    this.pen = pen === this.pen ? null : pen;
    this.hand = null;
    this.prepare();
    this.redraw();
  }

  /** What is written on has to be there to draw on before the pen comes down. */
  private prepare() {
    const { held, pen } = this;
    const { leaf } = held;
    if (!pen || !leaf || this.ready === leaf) return;
    const made = { ...leaf, pages: leaf.pages.map((page) => this.ink.toWrite(page)) };
    this.ready = made;
    held.change(made);
  }

  /** Where on the page before the eyes a ray goes through, 0 to 10000 from its top left; null beside it. */
  private on(ray: Ray): [number, number] | null {
    const { x, y } = this.held.spot(ray);
    const [u, v] = [x / WIDE + 0.5, 0.5 - y / HIGH];
    return u < 0 || u > 1 || v < 0 || v > 1 ? null : [u * WHOLE, v * WHOLE];
  }

  over(ray: Ray) { return this.pen !== null && this.on(ray) !== null; }

  private get page() { return this.held.leaf?.pages[this.held.side] ?? null; }

  /** The hand moves with the pen over the sheet, or beside it, where the pen waits. */
  hover(ray: Ray) {
    if (!this.pen) return;
    this.reach(ray);
    if (!this.on(ray)) this.hand = null;
    this.redraw();
  }

  private reach(ray: Ray) {
    this.hand = this.held.spot(ray);
    this.eye = this.held.desk.worldToLocal(ray.origin.clone());
  }

  /** So high over the paper at the hand, and seen from the eye right where it will touch. */
  private above(hand: Vector3, high: number) { return hand.clone().lerp(this.eye, high / this.eye.z); }

  /** Puts the pen on the paper; false when there is no pen in hand or no paper under it. */
  write(ray: Ray): boolean {
    if (!this.pen || !this.on(ray)) return false;
    this.prepare();
    this.go(ray);
    // It comes down at once, or its first line would run before it.
    this.pens.get(this.pen)!.at.copy(this.held.spot(ray));
    return true;
  }

  /** And draws on; over the edge of the sheet it leaves the paper. */
  go(ray: Ray) {
    const at = this.on(ray);
    this.reach(ray);
    if (!at) {
      this.ink.end();
      this.down = false;
    } else if (this.down) this.ink.go(this.pages, ...at);
    else if (this.pen && this.page && this.held.flatten()) {
      this.ink.begin(this.pages, this.page, this.pen, ...at);
      this.down = true;
    }
    this.redraw();
  }

  /** `stays`: a mouse is still there with it, a finger is not. */
  lift(stays = false) {
    this.ink.end();
    this.down = false;
    if (!stays) this.hand = null;
  }

  undo() {
    this.ink.undo(this.pages);
    this.lift();
  }

  update(dt: number): boolean {
    if (!this.open) return false;
    this.prepare();
    this.point.visible = this.pen !== null && this.hand !== null && !this.down;
    if (this.hand) this.point.position.copy(this.hand);
    let moved = false;
    for (const [name, { at, way }] of this.pens) {
      const mine = name === this.pen;
      const rest = restOf(name, this.held.under);
      const to = mine && this.hand ? this.above(this.hand, this.down ? 1.2 : OVER) : rest.at.clone();
      // The one in hand that waits is lifted a little out of its place.
      if (mine && !this.hand) to.add(this.held.under ? new Vector3(14, 5, 24) : new Vector3(-9, 14, 24));
      const lean = new Quaternion().setFromUnitVectors(UP, mine && this.hand ? LEAN : rest.way);
      const share = this.laid ? 1 - Math.exp(-(mine && this.down ? 60 : 16) * dt) : 1;
      if (at.distanceToSquared(to) > 0.01 || way.angleTo(lean) > 0.004) moved = this.laid || moved;
      at.lerp(to, share);
      way.slerp(lean, share);
    }
    this.laid = true;
    return moved;
  }

  dispose() {
    this.group.removeFromParent();
    for (const { mesh } of this.pens.values()) { mesh.geometry.dispose(); mesh.material.dispose(); }
    for (const dot of this.point.children as Points<BufferGeometry, PointsMaterial>[]) { dot.geometry.dispose(); dot.material.dispose(); }
  }
}

export const disposePen = (pen: Object3D) => {
  if (pen instanceof Mesh) { pen.geometry.dispose(); (pen.material as MeshStandardMaterial).dispose(); }
};
