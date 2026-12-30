// Builds one part of the museum from what blender/halls/cook.py wrote. All light
// is in the files: every surface is colour x light, with nothing left to
// compute per frame.
import {
  Box3, BoxGeometry, BufferAttribute, BufferGeometry, Color, DataTexture, DoubleSide, Group, Mesh,
  MeshBasicMaterial, Plane, SRGBColorSpace, ShaderMaterial, Vector3,
  type IUniform, type Object3D, type Texture, type WebGLCubeRenderTarget,
} from 'three';
import { fetchFile, fetchPacked, type TextureShelf } from './files';
import { ATLAS_SIZE, BAKED_SIZE, LEAN, TIGHT } from './lean';
import { cardButtonShares } from './paper';
import type { Place as Placement, Walk } from './ground';
import {
  finishOf, finishUniforms, SHINE_FRAGMENT, SHINE_VERTEX, SHINE_VERTEX_MAIN, shineUniforms,
} from './shine';
import { smoothNormals } from './smooth';

interface Packed { offset: number; low: number[]; step: number[] }
interface PackedExhibit { offset: number; vertices: number; triangles: number; light: number }
export interface Lamp {
  at: [number, number, number];
  facing?: [number, number, number];
  size?: [number, number];
  radius?: number;
  watts: number;
  color: [number, number, number];
}
export interface Spec {
  range: number;
  scale: number;
  exposure: number;
  screens: number;
  sky: [number, number, number];
  /** The way it shines, and its colour; only the entrance hall has clear glass in its roof. */
  sun?: { way: [number, number, number]; color: [number, number, number] };
  place: Placement;
  lamps: Lamp[];
  materials: Record<string, { color: string; tex: string | null; emit: number; alpha?: number }>;
  meshes: {
    material: string;
    kind: 'big' | 'small';
    vertices: number;
    indices: number;
    position: Packed;
    uv: Packed;
    light: Packed | number;
    index: number;
  }[];
  /** floor: it stands on the floor, not on a table. */
  machines: { key: string; matrix: number[]; body?: PackedExhibit; card?: PackedExhibit; floor?: boolean }[];
  /** Pieces of the light picture without a machine, in its pixels from the top left. */
  bare?: { key: string; file: string; at: [number, number]; size: [number, number] }[];
}
/** A second model that belongs to a machine, in the machine's own coordinates. */
interface Joined { model: string; pos: [number, number, number]; rotY: number; screen?: boolean }
/** A part of the set that comes apart: hq/<unit>.open.glb, what to call it and
 *  the step after which one sees inside. */
export interface Unit {
  unit: string;
  name: string;
  open: number;
  /** The model it belongs to, when that only stands with the machine, and where. */
  joined?: string;
  pos?: [number, number, number];
  rotY?: number;
}
interface TourMachine {
  key: string;
  id: string;
  name: string;
  year: number;
  hq?: string;
  machine?: string;
  with?: Joined[];
  open?: Unit[];
  /** false: only to look at, no station runs on it (exhibits.ts). */
  station?: false;
}
export interface TourPart {
  file: string;
  label: string;
  color: string | null;
  place: Placement;
  walk: Walk;
  machines: TourMachine[];
  /** How wide its baked light is; there is a smaller picture of it for phones, phone/<name>, and so of the atlas. */
  lightWidth?: number;
}
export interface HallMachine extends TourMachine {
  floor: boolean;
  /** Its station has left the lineup since the hall was baked: it is not shown. */
  absent?: boolean;
  /** Metres it moves to its right and forward to come apart, as the table beside it is gone then and its
   *  parts need the middle of the hollow, and how far it turns: the side that opens comes to the visitor. */
  aside: Aside;
  holder: Group;
  target: Mesh;
  body: Mesh | null;
  /** The card beside it, with a face of its own to print on. */
  card: Card | null;
  /** The paper guide beside it (manuals.ts): what to aim at, its sheets to draw a line round, and
   *  whether it lies on the machine's `own` desk and not on the hall's table. */
  guide?: { root: Group; target: Mesh; shapes: () => Object3D[]; own: boolean };
  /** What its own printer printed (paperwork.ts): what to aim at, what to draw a line round, and whether it lies
   *  in `root` itself and wants the machine's light. */
  paper?: { root: Group; target: Mesh; shapes: () => Object3D[]; own: boolean };
  /** The sign that takes it away again, on a printer that came beside another machine. */
  sign?: Mesh;
}
/** A button on a card: what to aim at, and the button itself to draw a line round. */
interface CardButton { unit: Unit; target: Mesh; frame: Mesh }
export interface Card { mesh: Mesh; target: Mesh; face: ShaderMaterial; blank: Texture; buttons: CardButton[] }
export interface Place {
  group: Group;
  machines: HallMachine[];
  spec: Spec;
  walls: Mesh[];
  light: Texture;
  /** What its copper, tables and floor mirror (shine.ts), and how far its walls are from the middle. */
  shine: Record<string, IUniform>;
  reach: number;
  around: WebGLCubeRenderTarget | null;
}

const VERTEX = `
  attribute vec4 albedo;
  #ifdef LIGHT_IN_VERTEX
    attribute vec4 light;
    varying vec3 vLight;
  #else
    attribute vec2 light;
    centroid varying vec2 vLight;
  #endif
  varying vec2 vUv;
  varying vec4 vAlbedo;
  #ifdef SHINE
    ${SHINE_VERTEX}
  #endif
  #include <clipping_planes_pars_vertex>
  void main() {
    #ifdef SHINE
      ${SHINE_VERTEX_MAIN}
    #endif
    vUv = uv;
    #ifdef LIGHT_IN_VERTEX
      vLight = light.rgb;
    #else
      vLight = light;
    #endif
    #ifdef EXHIBIT
      vAlbedo = vec4(pow(max(albedo.rgb, 1e-4), vec3(2.2)), albedo.a);
    #else
      vAlbedo = vec4(1.0, 1.0, 1.0, 0.0);
    #endif
    vec4 mvPosition = modelViewMatrix * vec4(position, 1.0);
    gl_Position = projectionMatrix * mvPosition;
    #include <clipping_planes_vertex>
  }`;
const FRAGMENT = `
  uniform sampler2D map;
  uniform sampler2D lightMap;
  uniform vec3 color;
  uniform float range;
  uniform float gain;
  uniform float emit;
  uniform float screens;
  uniform float opacity;
  uniform float contrast;
  uniform float richness;
  varying vec2 vUv;
  varying vec4 vAlbedo;
  #ifdef LIGHT_IN_VERTEX
    varying vec3 vLight;
  #else
    // At an edge the middle of a pixel lies beside the piece, where the picture holds the light of another.
    centroid varying vec2 vLight;
  #endif
  #ifdef SHINE
    ${SHINE_FRAGMENT}
  #endif
  #include <clipping_planes_pars_fragment>
  void main() {
    #include <clipping_planes_fragment>
    vec3 surface = color * vAlbedo.rgb;
    #ifdef HAS_MAP
      surface *= texture2D(map, vUv).rgb;
    #endif
    #ifdef LIGHT_IN_VERTEX
      vec3 light = vLight;
    #else
      vec3 light = texture2D(lightMap, vLight).rgb;
    #endif
    light *= light * range;
    if (emit > 0.0) light = vec3(emit);
    light = mix(light, vec3(screens), step(0.5, vAlbedo.a));
    vec3 seen = surface * light * gain;
    // A touch of contrast and colour, before the tone curve softens both.
    seen = 0.2 * pow(max(seen, 1e-5) / 0.2, vec3(contrast));
    seen = max(mix(vec3(dot(seen, vec3(0.2126, 0.7152, 0.0722))), seen, richness), 0.0);
    #ifdef SHINE
      seen = shine(seen, surface, light * gain);
    #endif
    // One bad pixel would blacken every machine lit by a picture of the hall.
    if (!(seen.r + seen.g + seen.b < 1e4)) seen = vec3(0.0);
    gl_FragColor = vec4(seen, opacity);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
  }`;

// Blender's pictures were judged with a stronger tone curve, which holds white back.
const HOLD = 0.8;
export const gainOf = (spec: Pick<Spec, 'exposure'>) => HOLD * 2 ** spec.exposure;

function shader(defines: Record<string, string>, uniforms: Record<string, IUniform>, opacity = 1) {
  return new ShaderMaterial({
    defines,
    vertexShader: VERTEX,
    fragmentShader: FRAGMENT,
    side: DoubleSide,
    transparent: opacity < 1,
    depthWrite: opacity === 1,
    uniforms: {
      map: { value: null }, lightMap: { value: null }, color: { value: new Color(1, 1, 1) },
      range: { value: 1 }, gain: { value: 1 }, emit: { value: 0 }, screens: { value: 1 },
      opacity: { value: opacity }, contrast: { value: 1.16 }, richness: { value: 1.14 }, ...uniforms,
    },
  });
}

/** The sky, the same behind the windows of the hall and on those of the rooms: through clear panes one would
 *  see the back of the hall from there. engine.ts gives it its colour. */
export const SKY = new MeshBasicMaterial({ side: DoubleSide });

/** What hangs over the tables or stands tall beside them. */
const OVERHEAD = /^(copper|shade|lamp|white)$/;
/** Of those, what lies behind both planes is left out: bench.ts looks past the lamps. */
export const PAST_LAMPS = { height: new Plane(new Vector3(0, -1, 0)), depth: new Plane(new Vector3(0, 0, -1)) };
export function seeLamps() {
  PAST_LAMPS.height.constant = 1e3;
  PAST_LAMPS.depth.constant = 1e3;
}
seeLamps();

/** Undo cook.py's 16-bit packing. flip: pictures have their first row at the top. */
function widen(raw: ArrayBuffer, { offset, low, step }: Packed, count: number, flip = false) {
  const width = low.length;
  const packed = new Uint16Array(raw, offset, count * width);
  const out = new Float32Array(packed.length);
  for (let i = 0; i < out.length; i += 1) out[i] = low[i % width] + packed[i] * step[i % width];
  if (flip) for (let i = 1; i < out.length; i += 2) out[i] = 1 - out[i];
  return new BufferAttribute(out, width);
}

function exhibitGeometry(raw: ArrayBuffer, { offset, vertices, triangles, light }: PackedExhibit, scale: number) {
  const geometry = new BufferGeometry();
  const packed = new Int16Array(raw, offset, vertices * 4);
  const positions = new Float32Array(vertices * 3);
  for (let i = 0; i < vertices; i += 1) {
    for (let k = 0; k < 3; k += 1) positions[i * 3 + k] = packed[i * 4 + k] / scale;
  }
  let at = offset + vertices * 8;
  geometry.setAttribute('position', new BufferAttribute(positions, 3));
  geometry.setAttribute('uv', new BufferAttribute(new Uint16Array(raw, at, vertices * 2), 2, true));
  at += vertices * 4;
  geometry.setAttribute('albedo', new BufferAttribute(new Uint8Array(raw, at, vertices * 4), 4, true));
  at += vertices * 4;
  geometry.setAttribute('light', new BufferAttribute(new Uint8Array(raw, light, vertices * 4), 4, true));
  geometry.setIndex(new BufferAttribute(new Uint16Array(raw, at, triangles * 3), 1));
  return geometry;
}

/** Metres from the middle of the entrance hall to its wall. */
const AULA_REACH = 20;
const TARGET_SIZE = new Vector3(1.1, 0.7, 0.8);
const TARGET = new BoxGeometry(...TARGET_SIZE.toArray());
const CARD_TARGET = new BoxGeometry(0.26, 0.32, 0.18);
const CARD_SCALE = 1.4;
/** An unprinted card. Each place has its own: one kept for good would keep hold of
 *  every graphics context that ever drew it, and of all the memory in it. */
function blankPaper() {
  const blank = new DataTexture(new Uint8Array([255, 253, 248, 255]), 1, 1);
  blank.colorSpace = SRGBColorSpace;
  blank.needsUpdate = true;
  return blank;
}

/** The last two triangles of a baked card are its printed face, corners in reading order. */
function buildCard(geometry: BufferGeometry, paper: ShaderMaterial, face: ShaderMaterial, units: Unit[]): Card {
  const { count } = geometry.index!;
  geometry.addGroup(0, count - 6, 0);
  geometry.addGroup(count - 6, 6, 1);
  const { uv, position } = geometry.attributes;
  [[0, 0], [1, 0], [0, 1], [1, 1]].forEach(([u, v], i) => uv.setXY(uv.count - 4 + i, u, v));
  // Half as big again as it was baked, so that its title is read from the table's edge.
  const foot = [0, 1, 2].map((k) => {
    const all = Array.from({ length: position.count }, (_, i) => position.getComponent(i, k));
    return k === 1 ? Math.min(...all) : (Math.min(...all) + Math.max(...all)) / 2;
  });
  for (let i = 0; i < position.count; i += 1) {
    for (const k of [0, 1, 2]) position.setComponent(i, k, foot[k] + (position.getComponent(i, k) - foot[k]) * CARD_SCALE);
  }
  const mesh = new Mesh(geometry, [paper, face]);
  const target = new Mesh(CARD_TARGET);
  target.visible = false;
  const middle = (k: number) => (position.getComponent(position.count - 4, k) + position.getComponent(position.count - 1, k)) / 2;
  target.position.set(middle(0), middle(1), middle(2));
  const corners = [4, 3, 2].map((back) => new Vector3().fromBufferAttribute(position, position.count - back));
  return { mesh, target, face, blank: face.uniforms.map.value as Texture, buttons: buildButtons(units, corners) };
}

/** How far beside a button one may aim, in metres. */
const BUTTON_ROOM = 0.045;

/** The buttons where paper.ts draws them; `corner` gives the card's top left, top right and bottom left. */
function buildButtons(units: Unit[], [origin, right, down]: Vector3[]): CardButton[] {
  const across = right.clone().sub(origin);
  const along = down.clone().sub(origin);
  const [marginX, marginY] = [BUTTON_ROOM / across.length(), BUTTON_ROOM / along.length()];
  const sheet = (left: number, top: number, end: number, bottom: number) => {
    const at = [[left, top], [end, top], [left, bottom], [end, bottom]].flatMap(([u, v]) => (
      origin.clone().addScaledVector(across, u).addScaledVector(along, v).toArray()));
    const geometry = new BufferGeometry();
    geometry.setAttribute('position', new BufferAttribute(new Float32Array(at), 3));
    geometry.setIndex([0, 2, 1, 1, 2, 3]);
    return new Mesh(geometry, new MeshBasicMaterial({ side: DoubleSide }));
  };
  const shares = cardButtonShares(units.length);
  return units.map((unit, i) => {
    const { left, right: end, top, bottom } = shares[i];
    const last = i === units.length - 1;
    // Between two buttons there is no gap to miss both by.
    const target = sheet(left - marginX, top, end + marginX, last ? bottom + marginY : shares[i + 1].top);
    target.visible = false;
    const frame = sheet(left, top, end, bottom);
    frame.layers.disableAll(); // only the outline draws it
    return { unit, target, frame };
  });
}

/** Makes what one aims at as large as the model: a cabinet on the floor can be metres wide. */
export function cover({ holder, target }: Pick<HallMachine, 'holder' | 'target'>, model: Object3D) {
  holder.updateMatrixWorld(true);
  const back = holder.matrixWorld.clone().invert();
  const all = new Box3().setFromCenterAndSize(target.position, target.scale.clone().multiply(TARGET_SIZE));
  model.traverse((part) => {
    if (!(part instanceof Mesh)) return;
    const { geometry } = part as Mesh;
    geometry.computeBoundingBox();
    all.union(geometry.boundingBox!.clone().applyMatrix4(back.clone().multiply(part.matrixWorld)));
  });
  all.getCenter(target.position);
  all.getSize(target.scale).divide(TARGET_SIZE);
}

/** Prints a picture on a card, or leaves it blank. */
export function printCard({ face, blank }: Pick<Card, 'face' | 'blank'>, picture: Texture | null) {
  face.uniforms.map.value = picture ?? blank;
}

/** The picture of a part's baked light. */
const forPhone = (part: Pick<TourPart, 'lightWidth'>, name: string) => (LEAN && part.lightWidth ? `phone/${name}` : name);
export const lightOf = (part: Pick<TourPart, 'file' | 'lightWidth'>) => forPhone(part, `${part.file}-light.webp`);
/** The pictures all rooms share. */
export const atlasOf = (part: Pick<TourPart, 'lightWidth'>) => forPhone(part, 'atlas.webp');

/** Metres to the right and forward, a turn, and metres down. */
export type Aside = [right: number, forward: number, turn: number, down?: number];

/** How far to the right and forward those come that lay their parts out wider or
 *  deeper than their hollow is at the back: to where the walls open. */
const ROOM_APART: Record<string, [number, number]> = {
  alto: [0, 0.75], multics: [-0.45, 0.45], hp370: [-0.3, 0], drsnx: [0.6, 0.15], xserve: [0.15, 0],
  acpu128: [0.15, 0], gt40: [0.15, 0], vax43bsd: [0, 0.3], p5550q: [0.55, 0.45], g5: [-0.2, 0.35], ps2m80: [0.31, 0.45], fuel: [0.45, 0], macsys1: [0.15, 0.15],
  tape_ibm3420: [0, 1.7], pcdu_ibm3037: [0, 2], ctl_ibm3830: [0, 1.0], dasd_ibm3350: [0, 1.0],
  onyx2: [1.2, 1.25], symbolics: [0.61, 0], msxturbor: [0.15, 0], symbolics3600: [0.8, 0.15], cm2: [0.15, 0], crayt3e: [0, 2.2], ibmz14: [0, 1.3], beos: [0.15, 0], proliant380: [-0.15, 0], blade1000: [0.15, 0.9], tru64: [0.31, 0.9], copland: [0, 0.15], ultra45: [0.15, 0.9], ultra40: [0.15, 0.9], win2008: [0, -0.22], deepblue: [0.45, 0.75], ultra80: [0.15, 0.9], w2kalpha: [0.32, 0.6], g3aio: [0, 0.15],
  domainos: [-0.76, 0.45], rhapsody: [-0.37, 0.15], nextstep: [-0.12, 0], perq: [0.3, 0], daybreak: [0, 0.15], medley: [0, 0.15],
};

/** The same for a tower beside a white table of the entrance hall. Its carpet has no room for all of the
 *  parts, so it goes over the rim, to the floor before it. */
const CARPET = 0.107; // metres above the floor
const OFF_CARPET: [number, number] = [-0.62, 1.95];

/** How far to the right and forward a machine moves to come apart, and turns. One that has a table
 *  beside it goes before its visitor, who stands before the middle of the hollow. One seen from its
 *  back turns round where it stands: behind it there may be no room to look from. The last number, if
 *  there, is how far down it goes at the end. */
export function asideOf({ key, with: joined = [] }: Pick<TourMachine, 'key' | 'with'>, matrix: number[], stops: Walk['stops']): Aside {
  const stop = stops.find((one) => one.key === key);
  const own = ([x, z]: number[]) => [
    (x - matrix[12]) * matrix[0] + (z - matrix[14]) * matrix[2], (x - matrix[12]) * matrix[8] + (z - matrix[14]) * matrix[10],
  ];
  if (joined.some(({ model }) => model.endsWith('_foot'))) return [...OFF_CARPET, 0, CARPET];
  if (ROOM_APART[key]) return [...ROOM_APART[key], 0];
  if (joined.some(({ model }) => model.startsWith('table_'))) {
    return [stop ? own(stop.stand)[0] : 0, 0, 0];
  }
  if (!stop) return [0, 0, 0];
  const [[x, z], [cx, cz]] = [own(stop.stand), own([stop.look[0], stop.look[2]])];
  const turn = Math.atan2(x - cx, z - cz);
  if (Math.abs(turn) < Math.PI / 2) return [0, 0, 0];
  const [c, s] = [Math.cos(turn), Math.sin(turn)];
  return [cx - (cx * c + cz * s), cz - (cz * c - cx * s), turn];
}

export async function buildPlace(part: TourPart, shelf: TextureShelf): Promise<Place> {
  const name = part.file;
  const [spec, raw, lightMap, atlas] = await Promise.all([
    fetchFile(`${name}.json`).then((response) => response.json() as Promise<Spec>),
    fetchPacked(`${name}.bin`),
    shelf.get(lightOf(part), {
      srgb: false, repeat: false, mipmaps: false, most: LEAN ? BAKED_SIZE : Infinity, whole: part.lightWidth,
    }),
    shelf.get(atlasOf(part), { repeat: false, most: LEAN ? ATLAS_SIZE : Infinity, shut: TIGHT }),
  ]);
  const group = new Group();
  group.position.set(...spec.place.pos);
  group.rotation.y = spec.place.rotY;
  const shared = { range: { value: spec.range }, gain: { value: gainOf(spec) } };
  const shining = shineUniforms();
  // The way in is part of a room's outline, so only its sides and its back tell how large it is.
  const { outline } = part.walk;
  const reach = part.walk.door
    ? (Math.max(...outline.map(([x]) => x)) - Math.min(...outline.map(([, z]) => z))) / 2 + 0.7 : AULA_REACH;
  (shining.middle.value as Vector3).set(0, part.walk.door ? 1.8 : 3, 0).applyEuler(group.rotation).add(group.position);

  const walls: Mesh[] = [];
  // One shape at a time with a pause between them, so that a visitor already walking about is not held up.
  let smoothing: Promise<unknown> = Promise.resolve();
  await Promise.all(spec.meshes.map(async (mesh) => {
    const material = spec.materials[mesh.material];
    const geometry = new BufferGeometry();
    geometry.setAttribute('position', widen(raw, mesh.position, mesh.vertices));
    geometry.setAttribute('uv', widen(raw, mesh.uv, mesh.vertices, true));
    const inVertices = typeof mesh.light === 'number';
    geometry.setAttribute('light', typeof mesh.light === 'number'
      ? new BufferAttribute(new Uint8Array(raw, mesh.light, mesh.vertices * 4), 4, true)
      : widen(raw, mesh.light, mesh.vertices, true));
    const Index = mesh.vertices < 65536 ? Uint16Array : Uint32Array;
    geometry.setIndex(new BufferAttribute(new Index(raw, mesh.index, mesh.indices), 1));
    const map: Texture | null = material.tex ? await shelf.get(`tex/${material.tex}`) : null;
    const defines: Record<string, string> = {};
    if (inVertices) defines.LIGHT_IN_VERTEX = '';
    if (map) defines.HAS_MAP = '';
    const alpha = material.alpha ?? 1;
    const finish = finishOf(mesh.material);
    if (finish) {
      defines.SHINE = '';
      smoothing = smoothing.then(() => new Promise((resolve) => { setTimeout(resolve); })).then(() => smoothNormals(geometry));
      await smoothing;
    }
    const pane = mesh.material === 'sky';
    const built = new Mesh(geometry, pane ? SKY : shader(defines, {
      ...shared, map: { value: map }, lightMap: { value: lightMap },
      color: { value: new Color(material.color) }, emit: { value: material.emit },
      ...(finish && { ...shining, ...finishUniforms(finish) }),
    }, alpha));
    if (OVERHEAD.test(mesh.material) && (mesh.kind === 'small' || mesh.material === 'copper')) {
      Object.assign(built.material, { clipping: true, clipIntersection: true, clippingPlanes: Object.values(PAST_LAMPS) });
    }
    if (pane || alpha === 1) walls.push(built);
    group.add(built);
  }));

  const blank = blankPaper();
  const exhibitMaterial = shader({ LIGHT_IN_VERTEX: '', HAS_MAP: '', EXHIBIT: '' }, {
    ...shared, map: { value: atlas }, screens: { value: spec.screens },
  });
  const machines = spec.machines.map((baked, order): HallMachine => {
    const holder = new Group();
    holder.matrixAutoUpdate = false;
    holder.matrix.fromArray(baked.matrix);
    const about = part.machines[order];
    let body: Mesh | null = null;
    if (baked.body && !about.hq) {
      body = new Mesh(exhibitGeometry(raw, baked.body, spec.scale), exhibitMaterial);
      holder.add(body);
    }
    let card: Card | null = null;
    if (baked.card) {
      card = buildCard(exhibitGeometry(raw, baked.card, spec.scale), exhibitMaterial, shader(
        { LIGHT_IN_VERTEX: '', HAS_MAP: '', EXHIBIT: '' }, { ...shared, map: { value: blank } },
      ), about.open ?? []);
      holder.add(card.mesh, card.target, ...card.buttons.flatMap(({ target, frame }) => [target, frame]));
    }
    const target = new Mesh(TARGET);
    target.visible = false;
    target.position.y = 1.02;
    if (baked.floor) {
      target.scale.set(1.3, 2.6, 1.3);
      target.position.y = 1.64; // the frame of one on the floor is a table's height below it
    }
    holder.add(target);
    group.add(holder);
    return { ...about, floor: baked.floor ?? false, aside: asideOf(about, baked.matrix, part.walk.stops), holder, target, body, card };
  });
  group.updateMatrixWorld(true);
  return { group, machines, spec, walls, light: lightMap, shine: shining, reach, around: null };
}
