// A machine that comes apart: the named parts of <unit>.open.glb (blender/hq/openable.py)
// and the steps that move them. Lengths are millimetres in the file's own axes.
// blender/hq/view/exploder.js plays the same files on the viewer pages.
import {
  BufferAttribute, BufferGeometry, Color, DoubleSide, Matrix3, Matrix4, Mesh, MeshStandardMaterial, Quaternion,
  Vector3, type Object3D,
} from 'three';

type Three = [number, number, number];
interface Motion {
  /** Counted from 1, and the share of it this motion takes. */
  step: number;
  span: [number, number];
  move?: Three;
  at?: Three;
  axis?: Three;
  deg?: number;
}
interface CableEnd { node: string; at: Three; dir: Three; spread: Three }
/** `flat`: a ribbon, its wires side by side and `r` half its thickness. `reach`: mm each end runs straight on before it bends. */
interface CableInfo { wires: string[]; r: number; a: CableEnd; b: CableEnd; flat?: boolean; reach?: [number, number] }
interface RootInfo { steps: string[]; cables?: CableInfo[]; motions: Motion[] }
interface PartInfo { name: string; note?: string; motions: Motion[] }

interface Moving { node: Object3D; rest: Vector3; scale: number; motions: Motion[] }
export interface KitPart { id: string; name: string; note: string; node: Object3D }

const clamp = (x: number) => Math.min(1, Math.max(0, x));
const ease = (x: number) => x * x * (3 - 2 * x);

/** How far a motion has come when `t` steps are done, 0 to 1. */
export function share({ step, span: [from, to] }: Pick<Motion, 'step' | 'span'>, t: number) {
  return ease(clamp((clamp(t - step + 1) - from) / (to - from)));
}

const read = (node: Object3D): unknown => {
  const { hq } = node.userData as { hq?: unknown };
  return typeof hq === 'string' ? JSON.parse(hq) : hq;
};

export class Kit {
  readonly steps: string[];
  readonly parts: KitPart[] = [];
  private moving: Moving[] = [];
  private wires: Cable[];

  constructor(readonly scene: Object3D) {
    let root: Object3D | null = null;
    let info: RootInfo | null = null;
    scene.traverse((node) => {
      const about = read(node) as RootInfo | PartInfo | undefined;
      if (!about) return;
      const whole = 'steps' in about;
      this.moving.push({ node, rest: node.position.clone(), scale: whole ? 0.001 : 1, motions: about.motions });
      if (whole) [root, info] = [node, about];
      else this.parts.push({ id: node.name, name: about.name, note: about.note ?? '', node });
    });
    if (!root || !info) throw new Error('not a machine that opens');
    const { steps, cables = [] } = info as RootInfo;
    this.steps = steps;
    this.wires = cables.map((cable) => new Cable(cable, root!, (id) => {
      const part = this.parts.find((one) => one.id === id);
      if (!part) throw new Error(`a cable ends in ${id}, which is not there`);
      return part.node;
    }));
  }

  /** The part a mesh belongs to: chips are parts of their own on the board they sit on. */
  partOf(mesh: Object3D): KitPart | null {
    for (let node: Object3D | null = mesh; node; node = node.parent) {
      const found = this.parts.find((part) => part.node === node);
      if (found) return found;
    }
    return null;
  }

  /** Puts every part where it is when `t` steps are done; fractions are on the way. */
  set(t: number) {
    const [turned, at, about, back] = [new Quaternion(), new Vector3(), new Vector3(), new Vector3()];
    for (const { node, rest, scale, motions } of this.moving) {
      node.quaternion.identity();
      node.position.copy(rest);
      // Turns about the same line add up, so a lid that swung open can swing back.
      const turns = new Map<string, { at: Three; axis: Three; deg: number }>();
      for (const motion of motions) {
        const done = share(motion, t);
        if (motion.move) node.position.addScaledVector(at.fromArray(motion.move), done * scale);
        else if (motion.at && motion.axis) {
          const line = JSON.stringify([motion.at, motion.axis]);
          const turn = turns.get(line) ?? { at: motion.at, axis: motion.axis, deg: 0 };
          turn.deg += (motion.deg ?? 0) * done;
          turns.set(line, turn);
        }
      }
      for (const turn of turns.values()) {
        if (Math.abs(turn.deg) < 1e-4) continue;
        turned.setFromAxisAngle(about.fromArray(turn.axis).normalize(), (turn.deg * Math.PI) / 180);
        node.quaternion.premultiply(turned);
        at.fromArray(turn.at).multiplyScalar(scale);
        node.position.add(at).sub(back.copy(at).applyQuaternion(turned));
      }
    }
    this.scene.updateMatrixWorld(true);
    for (const wire of this.wires) wire.update();
  }
}

const ALONG = 20;
const ROUND = 5;

/** Loose wires that hang between two parts and follow both. */
class Cable {
  private position: BufferAttribute;
  private normal: BufferAttribute;
  private from: Object3D;
  private to: Object3D;

  constructor(private info: CableInfo, private root: Object3D, find: (id: string) => Object3D) {
    this.from = find(info.a.node);
    this.to = find(info.b.node);
    const points = info.wires.length * (ALONG + 1) * ROUND;
    const colors = new Float32Array(points * 3);
    const index: number[] = [];
    info.wires.forEach((wire, i) => {
      const color = new Color(wire);
      for (let s = 0; s <= ALONG; s += 1) {
        for (let r = 0; r < ROUND; r += 1) {
          const ring = (i * (ALONG + 1) + s) * ROUND;
          const [here, next] = [ring + r, ring + ((r + 1) % ROUND)];
          color.toArray(colors, here * 3);
          if (s < ALONG) index.push(here, next + ROUND, next, here, here + ROUND, next + ROUND);
        }
      }
    });
    const geometry = new BufferGeometry();
    this.position = new BufferAttribute(new Float32Array(points * 3), 3);
    this.normal = new BufferAttribute(new Float32Array(points * 3), 3);
    geometry.setIndex(index);
    geometry.setAttribute('position', this.position);
    geometry.setAttribute('normal', this.normal);
    geometry.setAttribute('color', new BufferAttribute(colors, 3));
    const mesh = new Mesh(geometry, new MeshStandardMaterial({ vertexColors: true, roughness: 0.45, side: DoubleSide }));
    mesh.frustumCulled = false;
    root.add(mesh);
  }

  /** Where an end is now, which way it leaves and how the wires lie side by side. */
  private end(node: Object3D, { at, dir, spread }: CableEnd) {
    const frame = new Matrix4().copy(this.root.matrixWorld).invert().multiply(node.matrixWorld);
    return {
      at: new Vector3(...at).applyMatrix4(frame),
      dir: new Vector3(...dir).transformDirection(frame),
      spread: new Vector3(...spread).applyMatrix3(new Matrix3().setFromMatrix4(frame)),
    };
  }

  update() {
    const a = this.end(this.from, this.info.a);
    const b = this.end(this.to, this.info.b);
    const slack = Math.min(130, Math.max(18, a.at.distanceTo(b.at) * 0.55));
    const [point, along, side, up, out] = Array.from({ length: 5 }, () => new Vector3());
    const askew = new Vector3(0.3, 0.5, 0.81);
    const { r: thick, flat, reach = [slack, slack] } = this.info;
    const count = this.info.wires.length;
    for (let i = 0; i < count; i += 1) {
      const place = i - (count - 1) / 2;
      const own = flat ? 1 : 1 + 0.12 * Math.sin(i * 2.4); // no two loose wires hang alike
      const p0 = a.at.clone().addScaledVector(a.spread, place);
      const p3 = b.at.clone().addScaledVector(b.spread, place);
      const p1 = p0.clone().addScaledVector(a.dir, reach[0] * own);
      const p2 = p3.clone().addScaledVector(b.dir, reach[1] * own);
      const [d1, d2, d3] = [p1.clone().sub(p0), p2.clone().sub(p1), p3.clone().sub(p2)];
      for (let s = 0; s <= ALONG; s += 1) {
        const t = s / ALONG;
        const q = 1 - t;
        point.set(0, 0, 0).addScaledVector(p0, q * q * q).addScaledVector(p1, 3 * q * q * t)
          .addScaledVector(p2, 3 * q * t * t).addScaledVector(p3, t * t * t);
        along.set(0, 0, 0).addScaledVector(d1, q * q).addScaledVector(d2, 2 * q * t).addScaledVector(d3, t * t).normalize();
        let wide = thick;
        if (flat) {
          side.copy(a.spread).lerp(b.spread, t);
          wide = side.length() * 0.56; // a little over half the pitch: no gaps
          side.addScaledVector(along, -side.dot(along)).normalize();
        } else side.crossVectors(along, askew).normalize();
        up.crossVectors(side, along);
        for (let r = 0; r < ROUND; r += 1) {
          const angle = (2 * Math.PI * r) / ROUND;
          const k = (i * (ALONG + 1) + s) * ROUND + r;
          const [x, y] = [Math.cos(angle), Math.sin(angle)];
          out.set(0, 0, 0).addScaledVector(side, x * thick).addScaledVector(up, y * wide).normalize();
          this.normal.setXYZ(k, out.x, out.y, out.z);
          out.copy(point).addScaledVector(side, x * wide).addScaledVector(up, y * thick);
          this.position.setXYZ(k, out.x, out.y, out.z);
        }
      }
    }
    this.position.needsUpdate = true;
    this.normal.needsUpdate = true;
  }
}
