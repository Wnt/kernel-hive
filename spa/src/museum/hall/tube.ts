// The face of a picture tube. The exact models have it in two pieces: the picture, with the size it
// was drawn with, and an unlit border that is lit by the hall like any other thing, so that a picture
// smaller than its glass looked like a card laid on it. Here both become one curved glass, and the
// picture is as large as one sees of it in the bezel.
import { BufferGeometry, Float32BufferAttribute, Matrix4, Mesh, Vector3, Vector4, type Object3D } from 'three';
import measured from '../tubes.json';

/** As blender/hq/geo.py leaves it on a model, in millimetres: the glass, the radius of its curve, where
 *  it was made, the picture, and how much of the curve it has from top to bottom. */
export type Tube = [wide: number, high: number, radius: number, apex: number, cz: number, across: number, down: number, vert: number, corner: number];

/** Left, top, right and bottom of a picture, in its glass's own millimetres from the middle. */
type Edges = [number, number, number, number];

const CELLS = 14;
/** Pieces of the border beside the picture: one straight piece sinks behind the model's own curved glass. */
const RIM = 4;
/** In front of the model's own glass, which stays there. */
const BEFORE = 0.3;
const BEFORE_FAR = 1;

const depth = (x: number, z: number, [, , radius, , , , , vert]: Tube) => -(x * x + vert * z * z) / 2 / radius;

/** From a tube's own millimetres (across, towards the viewer, down) to the space of its picture's
 *  mesh, found from where the picture's points are; null for a glass that has been given another shape. */
export function frameOf(mesh: Mesh, tube: Tube): Matrix4 | null {
  const { position, uv } = mesh.geometry.attributes;
  if (!uv) return null;
  const [, , , , , wide, high] = tube;
  const square = new Matrix4();
  square.elements.fill(0);
  const sums = [0, 1, 2].map(() => new Vector4(0, 0, 0, 0));
  const points: { by: Vector3; at: Vector3 }[] = [];
  for (let i = 0; i < position.count; i += 1) {
    const [x, z] = [(uv.getX(i) - 0.5) * wide, (uv.getY(i) - 0.5) * high];
    const [by, at] = [new Vector3(x, depth(x, z, tube), z), new Vector3().fromBufferAttribute(position, i)];
    points.push({ by, at });
    const row = [...by, 1];
    for (let k = 0; k < 16; k += 1) square.elements[k] += row[k % 4] * row[k >> 2];
    sums.forEach((sum, k) => sum.add(new Vector4(...by, 1).multiplyScalar(at.getComponent(k))));
  }
  if (!(Math.abs(square.determinant()) > 1e-6)) return null;
  square.invert();
  const [a, b, c] = sums.map((sum) => sum.applyMatrix4(square));
  const frame = new Matrix4().set(...a.toArray(), ...b.toArray(), ...c.toArray(), 0, 0, 0, 1);
  const size = new Vector3().setFromMatrixColumn(frame, 0).length();
  return points.every(({ by, at }) => by.applyMatrix4(frame).distanceTo(at) < 0.8 * size) ? frame : null;
}

/** From one edge of the glass to the other, with the edges of the picture among the steps. */
function steps(low: number, high: number, half: number, cells: number) {
  const inner = Array.from({ length: cells + 1 }, (_, i) => low + ((high - low) * i) / cells);
  const rim = (from: number, to: number) => Array.from({ length: RIM }, (_, i) => from + ((to - from) * i) / RIM);
  return [...(low > -half ? rim(-half, low) : []), ...inner, ...(high < half ? rim(half, high).reverse() : [])];
}

/** The whole glass as one surface; its uvs go on past 0 and 1 where the picture ends. */
function faceOf(tube: Tube, [left, top, right, bottom]: Edges, frame: Matrix4, before = BEFORE, cells = CELLS): BufferGeometry {
  const [wide, high, radius, , , , , vert] = tube;
  const [xs, zs] = [steps(left, right, wide / 2, cells), steps(top, bottom, high / 2, cells)];
  const [position, normal, uv, index]: number[][] = [[], [], [], []];
  const [at, way] = [new Vector3(), new Vector3()];
  zs.forEach((z, j) => xs.forEach((x, i) => {
    position.push(...at.set(x, depth(x, z, tube) + before, z).applyMatrix4(frame));
    normal.push(...way.set(x / radius, 1, (vert * z) / radius).transformDirection(frame));
    uv.push((x - left) / (right - left), (z - top) / (bottom - top));
    if (!i || !j) return;
    const here = j * xs.length + i;
    const above = here - xs.length;
    index.push(above - 1, here - 1, above, above, here - 1, here);
  }));
  const face = new BufferGeometry();
  face.setAttribute('position', new Float32BufferAttribute(position, 3));
  face.setAttribute('normal', new Float32BufferAttribute(normal, 3));
  face.setAttribute('uv', new Float32BufferAttribute(uv, 2));
  face.setIndex(index);
  return face;
}

/** Gives the tubes of a model just fetched their whole glass. `name` is the model's own. */
export function wholeGlass(model: Object3D, name: string, far: boolean) {
  model.traverse((part) => {
    if (part.name !== 'screen' || !(part instanceof Mesh)) return;
    const { crt } = part.userData as { crt?: Tube };
    const geometry = part.geometry as BufferGeometry;
    if (!crt || !geometry.attributes.uv) return;
    // One whose picture was cut to its bezel has no border, and its glass would come through.
    const { uv } = geometry.attributes;
    let most = 0;
    for (let i = 0; i < uv.count; i += 1) most = Math.max(most, uv.getX(i));
    if (most < 0.98) return;
    const frame = frameOf(part, crt);
    if (!frame) return;
    const [across, down] = [crt[5] / 2, crt[6] / 2];
    const edges = (measured as unknown as Record<string, Edges | undefined>)[name] ?? [-across, -down, across, down];
    geometry.dispose();
    part.geometry = faceOf(crt, edges, frame, far ? BEFORE_FAR : BEFORE);
    part.userData.tube = true;
  });
}
