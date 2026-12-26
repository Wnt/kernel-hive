// How bright the baked light is where something lies on a table, for things that
// came after it was baked.
import { DataTexture, FloatType, Ray, Triangle, Vector2, Vector3, Vector4, type BufferAttribute, type Mesh, type Object3D } from 'three';
import { gainOf, type Place } from './place';

/** Metres under the thing within which the table has to be. */
const NEAR = 0.03;
const CONTRAST = 1.16; // as place.ts draws the table

type Colour = [number, number, number];

/** The baked light at a point of a face, 0 to 1 as its picture has it. */
function bakedAt(place: Place, { attributes: { light } }: Mesh['geometry'], corners: [number, number, number], share: Vector3): Colour {
  const put = <V extends Vector2 | Vector4>(sum: V, made: V) => {
    corners.forEach((corner, i) => sum.addScaledVector(made.fromBufferAttribute(light as BufferAttribute, corner) as never, share.getComponent(i)));
    return sum;
  };
  if (light.itemSize > 2) {
    const { x, y, z } = put(new Vector4(0, 0, 0, 0), new Vector4());
    return [x, y, z];
  }
  const at = put(new Vector2(), new Vector2());
  const picture = place.light.image as ImageBitmap;
  // One point is read, so the picture need not go to the graphics card and back.
  const pen = new OffscreenCanvas(1, 1).getContext('2d', { willReadFrequently: true })!;
  pen.drawImage(picture, Math.floor(at.x * picture.width), Math.floor(at.y * picture.height), 1, 1, 0, 0, 1, 1);
  const [r, g, b] = pen.getImageData(0, 0, 1, 1).data;
  return [r / 255, g / 255, b / 255];
}

interface Under { mesh: Mesh; corners: [number, number, number]; share: Vector3; far: number }

/** What is right under each of some points: the nearest face within `reach` metres. A room has some
 *  hundred thousand faces, so they are gone through once and most are left by their height alone. */
export function facesUnder(walls: Mesh[], points: Vector3[], reach: number): (Under | null)[] {
  const found: (Under | null)[] = points.map(() => null);
  const [a, b, c, hit] = [new Vector3(), new Vector3(), new Vector3(), new Vector3()];
  for (const mesh of walls) {
    const { geometry: { index, attributes: { position } }, matrixWorld } = mesh;
    const back = matrixWorld.clone().invert();
    const rays = points.map((point) => new Ray(point.clone(), new Vector3(0, -1, 0)).applyMatrix4(back));
    const ends = rays.flatMap(({ origin, direction }) => [origin.y, origin.y + direction.y * reach]);
    const [low, high] = [Math.min(...ends), Math.max(...ends)];
    const [at, corners] = [position.array, index?.array];
    const [left, right] = [Math.min(...rays.map(({ origin }) => origin.x)), Math.max(...rays.map(({ origin }) => origin.x))];
    const count = corners?.length ?? position.count;
    for (let t = 0; t < count; t += 3) {
      const i = corners ? corners[t] : t;
      const y0 = at[i * 3 + 1];
      const j = corners ? corners[t + 1] : t + 1;
      const y1 = at[j * 3 + 1];
      if (y0 > high ? y1 > high && at[(corners ? corners[t + 2] : t + 2) * 3 + 1] > high
        : y0 < low && y1 < low && at[(corners ? corners[t + 2] : t + 2) * 3 + 1] < low) continue;
      const k = corners ? corners[t + 2] : t + 2;
      const [x0, x1, x2] = [at[i * 3], at[j * 3], at[k * 3]];
      if ((x0 < left && x1 < left && x2 < left) || (x0 > right && x1 > right && x2 > right)) continue;
      a.fromBufferAttribute(position, i);
      b.fromBufferAttribute(position, j);
      c.fromBufferAttribute(position, k);
      rays.forEach((ray, n) => {
        if (!ray.intersectTriangle(a, b, c, false, hit)) return;
        const far = hit.distanceTo(ray.origin);
        const share = far <= Math.min(reach, found[n]?.far ?? reach) && Triangle.getBarycoord(hit, a, b, c, new Vector3());
        if (share) found[n] = { mesh, corners: [i, j, k], share, far };
      });
    }
  }
  return found;
}

/** The light on the table under a thing, as a picture of one point for a material's
 *  `lightMap`; null when something else than the hall's own furniture is under it. */
export function tableLight(place: Place, thing: Object3D): DataTexture | null {
  thing.updateWorldMatrix(true, false);
  const { range } = place.spec;
  const sum = new Vector3();
  const spots = [[0, 0], [-0.05, -0.08], [0.05, -0.08], [-0.05, 0.08], [0.05, 0.08]];
  for (const under of facesUnder(place.walls, spots.map(([x, z]) => thing.localToWorld(new Vector3(x, 0.02, z))), 0.02 + NEAR)) {
    if (!under) return null;
    sum.add(new Vector3(...bakedAt(place, under.mesh.geometry, under.corners, under.share).map((v) => v * v * range) as Colour));
  }
  const seen = sum.multiplyScalar(gainOf(place.spec) / spots.length).toArray().map((v) => 0.2 * (Math.max(v, 1e-5) / 0.2) ** CONTRAST);
  const made = new DataTexture(new Float32Array([...seen, 1]), 1, 1, undefined, FloatType);
  made.needsUpdate = true;
  return made;
}
