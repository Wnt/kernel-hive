import { Mesh, MeshBasicMaterial, PlaneGeometry, type Scene } from 'three';
import { placed } from './ground';
import type { TourPart } from './place';

/** A soft glow closes a tunnel until its room has arrived. */
export function veilOf(part: TourPart, scene: Scene) {
  if (!part.walk.door) return null;
  const veil = new Mesh(new PlaneGeometry(3.4, 3.4), new MeshBasicMaterial({ color: '#efe6d6', side: 2 }));
  const [x, z] = placed(part.place)(part.walk.door);
  veil.position.set(x, 1.6, z);
  veil.rotation.y = part.place.rotY;
  scene.add(veil);
  return veil;
}
