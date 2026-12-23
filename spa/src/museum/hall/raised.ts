// The key under a finger, shown large above it: a finger hides what it presses.
import { MeshBasicMaterial, Mesh, Vector3, type BufferGeometry, type Material, type Object3D } from 'three';

/** How much larger it is, and how far from its place: up in the picture and towards the eye, in millimetres. */
const LARGER = 2;
const AWAY = new Vector3(0, 12, -17);
const RISE_S = 0.05;
const FALL_S = 0.14;
/** A dark rim sets it apart from the keys below, which look the same. */
const RIM = new MeshBasicMaterial({ color: '#1f1b18' });
const RIM_MM = 0.7;

export interface RaisedKey {
  id: string;
  /** Any mesh of the key's shape, where it is at rest. */
  shape: { geometry: BufferGeometry; parent: Object3D | null };
  material: Material;
  at: Vector3;
  size: Vector3;
}
interface Shown { key: RaisedKey; face: Mesh; rim: Mesh; share: number; seen: boolean }

export class RaisedKeys {
  private shown = new Map<string, Shown>();

  /** `from` and `to` are the ends of the keyboard, which a key at its end must not leave. */
  constructor(private from: number, private to: number) {}

  private show(key: RaisedKey) {
    const [face, rim] = [new Mesh(key.shape.geometry, key.material), new Mesh(key.shape.geometry, RIM)];
    key.shape.parent?.add(face, rim);
    const one = { key, face, rim, share: 0, seen: false };
    this.shown.set(key.id, one);
    return one;
  }

  /** Moves on by dt seconds and says whether anything moved. */
  update(dt: number, wanted: RaisedKey[]): boolean {
    let moved = false;
    for (const key of wanted) if (!this.shown.has(key.id)) this.show(key);
    for (const [id, one] of this.shown) {
      const up = wanted.some((key) => key.id === id) || !one.seen;
      const share = up ? Math.min(1, one.share + dt / RISE_S) : Math.max(0, one.share - dt / FALL_S);
      if (share === one.share) continue;
      moved = true;
      one.share = share;
      // Even a quick tap brings it all the way up.
      if (share === 1) one.seen = true;
      if (share) this.pose(one);
      else this.drop(one);
    }
    return moved;
  }

  private pose({ key: { at, size }, face, rim, share }: Shown) {
    const scale = 1 + (LARGER - 1) * share;
    const half = (size.x * scale) / 2;
    face.position.copy(at).addScaledVector(AWAY, share);
    face.position.x = Math.max(this.from + half, Math.min(this.to - half, face.position.x));
    face.scale.setScalar(scale);
    rim.position.copy(face.position);
    rim.position.y -= 1;
    rim.scale.set(scale + (2 * RIM_MM) / size.x, 1, scale + (2 * RIM_MM) / size.z);
  }

  private drop({ key, face, rim }: Shown) {
    face.removeFromParent();
    rim.removeFromParent();
    this.shown.delete(key.id);
  }

  clear() { for (const one of this.shown.values()) this.drop(one); }
}
