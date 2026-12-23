// What the baked light cannot hold, because it changes with the eye: the hall
// mirrored in copper, lacquer and polished stone, and the bloom of a carpet's pile
// seen from low down.
import { BufferAttribute, Matrix4, Vector2, Vector3, type BufferGeometry, type IUniform } from 'three';

/** rough: 0 a mirror, 1 plaster. head: how much is thrown back straight on, more
 *  the flatter one looks. metal: its own colour is in the mirror, not under it.
 *  floor: where it lies flat on the ground it mirrors the hall itself. */
interface Finish { rough: number; head: number; metal?: number; floor?: boolean; pile?: number }
const LETTERS: Finish = { rough: 0.3, head: 0.05 };
const PILE: Finish = { rough: 1, head: 0, pile: 0.5 };
const FINISH: Record<string, Finish> = {
  copper: { rough: 0.3, head: 0.92, metal: 0.8 },
  white: { rough: 0.16, head: 0.05 },
  mosaic: { rough: 0.24, head: 0.05, floor: true },
  carpet: PILE,
  ground: PILE,
  seat: { ...PILE, pile: 0.3 },
};
export const finishOf = (material: string): Finish | null => (/^sign\d/.test(material) ? LETTERS : FINISH[material] ?? null);

/** What the shine of one room is drawn from; its materials share it. */
export function shineUniforms(): Record<string, IUniform> {
  return {
    /** The room all round, from its middle, and how far its walls are from there. */
    around: { value: null }, middle: { value: new Vector3() }, reach: { value: 0 },
    ...MIRROR,
  };
}
/** The hall upside down, for the floors of all rooms (mirror.ts); 0 without it. */
export const MIRROR = {
  mirror: { value: null }, mirrored: { value: 0 }, screen: { value: new Vector2(1, 1) },
} as Record<'mirror' | 'mirrored' | 'screen', IUniform>;

export const finishUniforms = ({ rough, head, metal = 0, floor = false, pile = 0 }: Finish): Record<string, IUniform> => ({
  rough: { value: rough }, head: { value: head }, metal: { value: metal }, flatFloor: { value: floor ? 1 : 0 }, pile: { value: pile },
});

export const SHINE_VERTEX = `
  varying vec3 vNormalAt;
  varying vec3 vAt;`;
export const SHINE_VERTEX_MAIN = `
  vNormalAt = mat3(modelMatrix) * normal;
  vAt = (modelMatrix * vec4(position, 1.0)).xyz;`;

export const SHINE_FRAGMENT = `
  uniform samplerCube around;
  uniform vec3 middle;
  uniform float reach;
  uniform sampler2D mirror;
  uniform float mirrored;
  uniform vec2 screen;
  uniform float rough;
  uniform float head;
  uniform float metal;
  uniform float flatFloor;
  uniform float pile;
  varying vec3 vNormalAt;
  varying vec3 vAt;
  // Blurred by distance and roughness: four looks at a smaller copy hide its pixels.
  vec3 inFloor(vec2 at, float blur) {
    vec2 step = exp2(blur) * 0.6 / screen;
    return 0.25 * (textureLod(mirror, at + step * vec2(1.0, 0.4), blur).rgb + textureLod(mirror, at + step * vec2(-0.4, 1.0), blur).rgb
      + textureLod(mirror, at - step * vec2(1.0, 0.4), blur).rgb + textureLod(mirror, at - step * vec2(-0.4, 1.0), blur).rgb);
  }
  vec3 shine(vec3 seen, vec3 surface, vec3 light) {
    vec3 toEye = normalize(cameraPosition - vAt);
    vec3 up = normalize(vNormalAt);
    if (dot(up, toEye) < 0.0) up = -up;
    float facing = clamp(dot(up, toEye), 0.0, 1.0);
    float grazing = pow(1.0 - facing, 5.0);
    if (pile > 0.0) return seen * (1.0 + pile * pow(1.0 - facing, 3.0));
    if (reach <= 0.0) return seen;
    vec3 way = reflect(-toEye, up);
    // The picture was taken from the middle of the room, not from here.
    vec3 from = vAt - middle;
    float along = dot(from, way);
    float far = -along + sqrt(max(0.0, along * along - dot(from, from) + reach * reach));
    vec3 back = textureLod(around, from + way * far, rough * 7.0).rgb;
    float ground = flatFloor * step(0.95, up.y) * step(abs(vAt.y), 0.03) * mirrored;
    if (ground > 0.0) {
      vec2 at = gl_FragCoord.xy / screen;
      back = mix(back, inFloor(vec2(1.0 - at.x, at.y), 1.2 + rough * 6.0 * smoothstep(0.0, 0.5, facing)), ground);
    }
    // Where little light falls little is thrown back.
    float open = smoothstep(0.0, 0.3, dot(light, vec3(0.3333)));
    vec3 tint = mix(vec3(1.0), surface * 1.9, metal);
    vec3 share = (head + (1.0 - head) * grazing * (1.0 - rough) ) * tint;
    return seen * (1.0 - metal) * (1.0 - share * (1.0 - metal)) + back * share * open;
  }`;

/** How far apart two faces may lean and still be one round surface, as a cosine. */
const ROUND = 0.6;

/** Gives a shape normals. The baker cuts surfaces apart for its picture of the light;
 *  here points at the same place are one again where the surface is round. */
export function smoothNormals(geometry: BufferGeometry) {
  geometry.computeVertexNormals();
  const { position, normal } = geometry.attributes;
  const places = new Map<number, number[]>();
  const key = (i: number) => (Math.round((position.getX(i) + 64) * 2000) * 2 ** 18
    + Math.round((position.getY(i) + 64) * 2000)) * 2 ** 17 + (Math.round((position.getZ(i) + 64) * 2000) % 2 ** 17);
  for (let i = 0; i < position.count; i += 1) {
    const at = key(i);
    const others = places.get(at);
    if (others) others.push(i);
    else places.set(at, [i]);
  }
  const smooth = new Float32Array(position.count * 3);
  const [own, other, sum] = [new Vector3(), new Vector3(), new Vector3()];
  for (const together of places.values()) {
    for (const i of together) {
      own.fromBufferAttribute(normal, i);
      sum.set(0, 0, 0);
      for (const j of together) {
        const lean = other.fromBufferAttribute(normal, j).dot(own);
        // Two sheets back to back, wound the other way round, are one surface too.
        if (Math.abs(lean) > ROUND) sum.addScaledVector(other, Math.sign(lean));
      }
      sum.normalize().toArray(smooth, i * 3);
    }
  }
  geometry.setAttribute('normal', new BufferAttribute(smooth, 3));
}

/** The camera under the floor that sees what the floor at height `y` mirrors: the eye's
 *  own picture, left and right exchanged. `view` and `lens` are the eye's matrices. */
export function underFloor(view: Matrix4, lens: Matrix4, y: number) {
  const turned = new Matrix4().makeScale(-1, 1, 1).multiply(view)
    .multiply(new Matrix4().set(1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1));
  const cut = lens.clone();
  const e = cut.elements;
  e[8] *= -1;
  // Nothing below the floor may stand in the way: the near plane is laid on it (Lengyel).
  const back = turned.clone().invert().elements;
  // The floor's plane in the camera's frame: its rows of the inverse, transposed.
  const plane = [back[1], back[5], back[9], back[13] - y];
  const corner = [(Math.sign(plane[0]) + e[8]) / e[0], (Math.sign(plane[1]) + e[9]) / e[5], -1, (1 + e[10]) / e[14]];
  const share = 2 / plane.reduce((sum, value, i) => sum + value * corner[i], 0);
  [e[2], e[6], e[10], e[14]] = [plane[0] * share, plane[1] * share, plane[2] * share + 1, plane[3] * share];
  return { view: turned, lens: cut };
}
