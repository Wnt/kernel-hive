import { Triangle, Vector3, type BufferAttribute, type Mesh } from 'three';

/** A point of a screen, in the mesh's own space, and the place in the picture it was asked for by. */
export interface Spot { mesh: Mesh; at: Vector3; u: number; v: number }

/**
 * Where on these screens the point (u, v) of their picture is, curved glass too. A
 * tube's rounded corners cut the picture's own off, so for a point that is on no
 * triangle this is the nearest one that is.
 */
export function spotOn(screens: Mesh[], u: number, v: number): Spot | null {
  const wanted = new Vector3(u, v, 0);
  const flat = new Triangle();
  const near = new Vector3();
  const share = new Vector3();
  let best = Infinity;
  let spot: Spot | null = null;
  for (const mesh of screens) {
    const { index, attributes: { position, uv } } = mesh.geometry;
    if (!uv) continue;
    const corner = (i: number) => (index ? index.getX(i) : i);
    const read = (into: Vector3, i: number) => into.set(uv.getX(i), uv.getY(i), 0);
    const count = index?.count ?? position.count;
    for (let i = 0; i < count && best > 0; i += 3) {
      const at = [corner(i), corner(i + 1), corner(i + 2)];
      read(flat.a, at[0]);
      read(flat.b, at[1]);
      read(flat.c, at[2]);
      flat.closestPointToPoint(wanted, near);
      const far = near.distanceToSquared(wanted);
      // A triangle without any area in the picture has no shares.
      if (!(far < best) || !flat.getBarycoord(near, share)) continue;
      best = far < 1e-12 ? 0 : far;
      const [a, b, c] = at.map((each) => new Vector3().fromBufferAttribute(position as BufferAttribute, each));
      spot = { mesh, u, v, at: a.multiplyScalar(share.x).addScaledVector(b, share.y).addScaledVector(c, share.z) };
    }
  }
  return spot;
}
