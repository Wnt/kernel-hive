// A machine's sign stands beside it, and on a phone held upright it can be past the
// right edge of the picture. There the visitor stops looking a little to the right
// of the machine, so that both are in it.
import { Box3, Vector3 } from 'three';
import type { Place } from './place';
import type { Stop } from './tour';
import { tallnessOf, type View } from './visitor';

/** The most to turn for it: the machine has to stay in the picture too. */
const MOST = (16 * Math.PI) / 180;
/** How far out in the picture the sign's edge may be. */
const EDGE = 0.96;

/** How far to turn right, in radians, for a point at `angle` to the right to be in the picture. */
export function turnFor(angle: number, fov: number, aspect: number): number {
  if (aspect >= 1 || angle > Math.PI / 2) return 0;
  return Math.min(MOST, Math.max(0, angle - Math.atan(tallnessOf(fov, aspect) * aspect * EDGE)));
}

/** The view at a stop, turned for the sign when the room and with it the sign are there. */
export function viewWithSign({ station, part, at, view }: Stop, places: (Place | null | undefined)[], aspect: number): View {
  const sign = aspect < 1 && station ? places[part]?.machines.find(({ id }) => id === station)?.card?.mesh : null;
  if (!sign) return view;
  sign.geometry.computeBoundingBox();
  const { min, max } = sign.geometry.boundingBox ?? new Box3();
  const angles = [min.x, max.x].flatMap((x) => [min.z, max.z].map((z) => {
    const corner = sign.localToWorld(new Vector3(x, min.y, z));
    const way = Math.atan2(at[0] - corner.x, at[1] - corner.z);
    return Math.atan2(Math.sin(view.yaw - way), Math.cos(view.yaw - way));
  }));
  return { ...view, yaw: view.yaw - turnFor(Math.max(...angles), view.fov, aspect) };
}
