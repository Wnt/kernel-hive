// A machine's sign stands beside it, and on a phone held upright it can be past the
// right edge of the picture. There the visitor stops looking a little to the right
// of the machine, so that both are in it.
import { Box3, Euler, Vector3 } from 'three';
import type { Place } from './place';
import type { Stop } from './tour';
import { EYE, tallnessOf, type View } from './visitor';

/** The most to turn for it: the machine has to stay in the picture too. */
const MOST = (16 * Math.PI) / 180;
/** How far out in the picture the sign's edge may be. */
const EDGE = 0.96;

/** Where a point is across the picture, 1 at its right edge, for a visitor who has turned right by `turn`. */
function across(way: Vector3, { yaw, pitch, fov }: View, turn: number, aspect: number): number {
  const seen = way.clone().applyEuler(new Euler(0, turn - yaw, 0)).applyEuler(new Euler(-pitch, 0, 0));
  return seen.z < 0 ? seen.x / -seen.z / (tallnessOf(fov, aspect) * aspect) : Infinity;
}

/** The view at a stop, turned for the sign when the room and with it the sign are there. No more than
 *  it needs: what lies to the left of the machine, its paper guide, stays in the picture too. */
export function viewWithSign({ station, part, at, view }: Stop, places: (Place | null | undefined)[], aspect: number): View {
  const sign = aspect < 1 && station ? places[part]?.machines.find(({ id }) => id === station)?.card?.mesh : null;
  if (!sign) return view;
  sign.geometry.computeBoundingBox();
  const { min, max } = sign.geometry.boundingBox ?? new Box3();
  const eye = new Vector3(at[0], EYE, at[1]);
  const corners = [min.x, max.x].flatMap((x) => [min.y, max.y].flatMap((y) => [min.z, max.z].map((z) => (
    sign.localToWorld(new Vector3(x, y, z)).sub(eye)))));
  const steps = 64;
  for (let i = 0; i < steps; i += 1) {
    const turn = (MOST * i) / steps;
    if (corners.every((corner) => across(corner, view, turn, aspect) <= EDGE)) return { ...view, yaw: view.yaw - turn };
  }
  return { ...view, yaw: view.yaw - MOST };
}
