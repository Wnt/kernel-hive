// The way from the visitor's eyes to the bench goes round the machine, not through it, nor through a wall.
import { MathUtils, Vector3 } from 'three';

/** Air between the eye and the machine. */
const AIR = 0.4;
/** The same to a wall. */
const TIGHT = 0.15;
/** A turn from which on it is a way round. */
const AROUND = 0.6;
const LOOKS = 16;
const FULL = 2 * Math.PI;

/** How far one gets from the middle before a wall, looking that way on the floor plan (0 is +z). */
export type Room = (angle: number) => number;

/** Asks only once all round: looking for walls takes a while. */
export function roomRound(look: Room, looks = 24): Room {
  let far: number[] | null = null;
  return (angle) => {
    far ??= Array.from({ length: looks }, (_, i) => look((i / looks) * FULL));
    const at = (MathUtils.euclideanModulo(angle, FULL) / FULL) * looks;
    const [low, high] = [far[Math.floor(at) % looks], far[Math.ceil(at) % looks]];
    return MathUtils.lerp(low, high, at % 1);
  };
}

/** The shorter way round, unless a wall leaves no room for it and more for the other. */
function turnOf(start: number, end: number, reach: number, room: Room) {
  const short = MathUtils.euclideanModulo(end - start + Math.PI, FULL) - Math.PI;
  // Hardly a way round at all: nothing to look for.
  if (Math.abs(short) < AROUND) return short;
  const tightest = (turn: number) => Math.min(...Array.from({ length: LOOKS }, (_, i) => room(start + (turn * i) / (LOOKS - 1))));
  const long = short - Math.sign(short) * FULL;
  const least = tightest(short);
  return least < reach + 2 * TIGHT && tightest(long) > least + TIGHT ? long : short;
}

/** The point `k` of the way (0..1) from one point to another round `center`,
 *  past something that reaches `reach` from it on the floor plan. */
export function around(from: Vector3, to: Vector3, center: Vector3, reach: number, k: number, room: Room): Vector3 {
  const start = Math.atan2(from.x - center.x, from.z - center.z);
  const end = Math.atan2(to.x - center.x, to.z - center.z);
  const turn = turnOf(start, end, reach, room);
  const near = Math.hypot(from.x - center.x, from.z - center.z);
  const far = Math.hypot(to.x - center.x, to.z - center.z);
  const straight = MathUtils.lerp(near, far, k);
  // Only a way that turns has to swing out.
  const swing = Math.sin(Math.PI * k) * Math.min(1, Math.abs(turn));
  const angle = start + turn * k;
  let radius = straight + Math.max(0, reach + AIR - straight) * swing;
  if (Math.abs(turn) >= AROUND && k > 0 && k < 1) radius = Math.min(radius, Math.max(TIGHT, room(angle) - TIGHT));
  return new Vector3(
    center.x + Math.sin(angle) * radius,
    MathUtils.lerp(from.y, to.y, k),
    center.z + Math.cos(angle) * radius,
  );
}
