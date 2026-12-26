import { Mesh, MeshBasicMaterial, PlaneGeometry, RingGeometry, type Scene } from 'three';
import { placed, type Ground } from './ground';
import type { Place, TourPart } from './place';
import type { Visitor } from './visitor';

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

/** Metres from a door at which one waits for its room. */
const DOORSTEP = 4;

/** Whether a step to x, z comes too near a room that is still loading: from a few
 *  metres away the doorway is in the picture, closer only its bare glow. */
export function shut([x, z]: [number, number], { at: [fromX, fromZ], yaw, trip }: Visitor, ground: Ground, veils: (Veil | null)[], places: (Place | null)[]) {
  const heading = trip && ground.part(...trip.points[trip.points.length - 1]);
  return veils.some((veil, i) => {
    if (!veil || places[i]) return false;
    const [dx, dz] = [veil.position.x - x, veil.position.z - z];
    const far = Math.hypot(dx, dz);
    if (far > DOORSTEP || far >= Math.hypot(veil.position.x - fromX, veil.position.z - fromZ)) return false;
    // Others only pass by.
    return trip ? heading === i : -Math.sin(yaw) * dx - Math.cos(yaw) * dz > far / 2;
  });
}
