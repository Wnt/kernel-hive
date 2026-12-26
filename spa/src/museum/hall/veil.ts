import { Mesh, MeshBasicMaterial, PlaneGeometry, RingGeometry, type Scene } from 'three';
import { placed } from './ground';
import type { TourPart } from './place';

const STEPS = 72;

export class Veil extends Mesh<PlaneGeometry, MeshBasicMaterial> {
  private ring: Mesh<RingGeometry, MeshBasicMaterial>[];

  constructor(color: string) {
    super(new PlaneGeometry(3.4, 3.4), new MeshBasicMaterial({ color: '#efe6d6', side: 2 }));
    this.ring = [{ color: '#b3a48c' }, { color }].map((look, i) => {
      // Clockwise from the top, as seen from the hall.
      const ring = new Mesh(new RingGeometry(0.34, 0.42, STEPS, 1, Math.PI / 2, -Math.PI * 2), new MeshBasicMaterial({ ...look, side: 2 }));
      ring.position.z = 0.02 * (i + 1);
      ring.visible = false;
      this.add(ring);
      return ring;
    });
  }

  /** How much of the room has come, 0 to 1, as a ring that fills; null for no ring. */
  show(share: number | null) {
    for (const ring of this.ring) ring.visible = share !== null;
    this.ring[1].geometry.setDrawRange(0, Math.round((share ?? 0) * STEPS) * 6);
  }
}

/** A soft glow closes a tunnel until its room has arrived. */
export function veilOf(part: TourPart, scene: Scene) {
  if (!part.walk.door) return null;
  const veil = new Veil(part.color ?? '#94131a');
  const [x, z] = placed(part.place)(part.walk.door);
  veil.position.set(x, 1.6, z);
  veil.rotation.y = part.place.rotY;
  scene.add(veil);
  return veil;
}
