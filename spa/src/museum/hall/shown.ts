import type { Object3D } from 'three';

/** Whether a thing is drawn at all: neither it nor what it stands in, such as its room, is hidden. */
export function inSight(thing: Object3D): boolean {
  for (let one: Object3D | null = thing; one; one = one.parent) if (!one.visible) return false;
  return true;
}
