// The way from the visitor's eyes to the bench goes round the machine, not through it.
import { MathUtils, Vector3 } from 'three';

/** Air between the eye and the machine. */
const AIR = 0.4;

/** The point `k` of the way (0..1) from one point to another round `center`,
 *  past something that reaches `reach` from it on the floor plan. */
export function around(from: Vector3, to: Vector3, center: Vector3, reach: number, k: number): Vector3 {
  const start = Math.atan2(from.x - center.x, from.z - center.z);
  const end = Math.atan2(to.x - center.x, to.z - center.z);
  const turn = MathUtils.euclideanModulo(end - start + Math.PI, 2 * Math.PI) - Math.PI;
  const near = Math.hypot(from.x - center.x, from.z - center.z);
  const far = Math.hypot(to.x - center.x, to.z - center.z);
  const straight = MathUtils.lerp(near, far, k);
  // Only a way that turns has to swing out.
  const swing = Math.sin(Math.PI * k) * Math.min(1, Math.abs(turn));
  const radius = straight + Math.max(0, reach + AIR - straight) * swing;
  const angle = start + turn * k;
  return new Vector3(
    center.x + Math.sin(angle) * radius,
    MathUtils.lerp(from.y, to.y, k),
    center.z + Math.cos(angle) * radius,
  );
}
