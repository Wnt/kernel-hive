// How bright the baked light is where something lies on a table, for things that
// came after it was baked.
import { DataTexture, FloatType, Raycaster, Vector2, Vector3, Vector4, type BufferAttribute, type Mesh, type Object3D } from 'three';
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
  const pen = new OffscreenCanvas(1, 1).getContext('2d')!;
  pen.drawImage(picture, -Math.floor(at.x * picture.width), -Math.floor(at.y * picture.height));
  const [r, g, b] = pen.getImageData(0, 0, 1, 1).data;
  return [r / 255, g / 255, b / 255];
}

/** The light on the table under a thing, as a picture of one point for a material's
 *  `lightMap`; null when something else than the hall's own furniture is under it. */
export function tableLight(place: Place, thing: Object3D): DataTexture | null {
  thing.updateWorldMatrix(true, false);
  const { range } = place.spec;
  const sum = new Vector3();
  const spots = [[0, 0], [-0.05, -0.08], [0.05, -0.08], [-0.05, 0.08], [0.05, 0.08]];
  for (const [x, z] of spots) {
    const ray = new Raycaster(thing.localToWorld(new Vector3(x, 0.02, z)), new Vector3(0, -1, 0), 0, 0.02 + NEAR);
    const [hit] = ray.intersectObjects<Mesh>(place.walls, false);
    if (!hit?.face || !hit.barycoord) return null;
    const { a, b, c } = hit.face;
    sum.add(new Vector3(...bakedAt(place, hit.object.geometry, [a, b, c], hit.barycoord).map((v) => v * v * range) as Colour));
  }
  const seen = sum.multiplyScalar(gainOf(place.spec) / spots.length).toArray().map((v) => 0.2 * (Math.max(v, 1e-5) / 0.2) ** CONTRAST);
  const made = new DataTexture(new Float32Array([...seen, 1]), 1, 1, undefined, FloatType);
  made.needsUpdate = true;
  return made;
}
