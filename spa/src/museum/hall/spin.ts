// Seeing a machine in its parts from all sides. One that stands before a wall cannot be walked round, so
// from some angle on the machine turns instead, and the eye comes back before it. Angles are radians.
import { MathUtils } from 'three';
import type { Room } from './around';

/** How far to the side the eye goes round one that stands before a wall. */
const EYE = 1.15;
/** Metres of free floor round a machine that can be walked round. */
const FLOOR = 1.2;
const LOOKS = 24;

/** Whether the eye can go all the way round something that reaches `reach` from its middle. */
export const hasRoom = (room: Room, reach: number) => (
  Array.from({ length: LOOKS }, (_, i) => room((i / LOOKS) * 2 * Math.PI)).every((far) => far > reach + FLOOR));

/** How far the eye and the machine turn, for it to be seen from `yaw` to the right of its front. */
export function turnBoth(yaw: number, free: boolean) {
  if (free) return { eye: yaw, machine: 0 };
  const to = MathUtils.euclideanModulo(yaw + Math.PI, 2 * Math.PI) - Math.PI;
  const far = Math.abs(to);
  const eye = far <= EYE ? to : (Math.sign(to) * EYE * (Math.PI - far)) / (Math.PI - EYE);
  return { eye, machine: eye - to };
}

/** How far forward a thing of that half width and depth must come to turn so far with `back` metres behind its middle. */
export function wayOut(turn: number, wide: number, deep: number, back: number) {
  const behind = Math.abs(Math.sin(turn)) * wide + Math.abs(Math.cos(turn)) * deep;
  return Math.max(0, behind - Math.max(deep, back));
}
