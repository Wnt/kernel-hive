// Which part of a picture fills a machine's glass. A cathode-ray tube spread any
// mode over all of itself, so most pictures do too. The desktops below were drawn
// for a screen of another shape than the one that stands in the hall: they keep
// their own proportions, between black bars.
import { ShaderChunk, type MeshStandardMaterial, type Texture } from 'three';
import { surfaceOf } from './surfaces';

/** Left, top, width and height, as shares of the picture; more than all of it leaves bars. */
export type Part = [number, number, number, number];

const WHOLE: Part = [0, 0, 1, 1];

const CUT: Record<string, Part> = {
  // Text or a menu to the very edge, on a tube whose picture runs on behind its bezel: all of it in sight.
  svi328cpm: [-0.032, -0.032, 1.064, 1.064], star: [-0.032, -0.032, 1.064, 1.064], amiga: [-0.012, -0.012, 1.024, 1.024],
  // GEOS stands inside a black border, higher above and below than at the sides. As with the height knob
  // of a real set, the same narrow rim is left all around.
  c64: [0.05, 0.095, 0.9, 0.8],
  // 512 by 342 dots, sent between black bars of 42 of 768 lines. The Macintosh's own black rim is on the model.
  macsys1: [0, 0.0547, 1, 0.8906],
};

/** How much wider than high the glass is. */
const GLASS: Record<string, number> = {
  macosx: 4 / 3, winxp: 4 / 3, aros: 4 / 3, reactos: 1.314,
  // HP's 19-inch monitor of 2008, 5:4.
  pcbsd: 1.2475, redstar2: 1.2475, redstar3: 1.2475, templeos: 1.2475, toaruos: 1.2475, alpine: 1.2475,
  qnx: 1.2475, // the same panel on SIMATIC's
  sculpt: 16 / 9, ninefront: 1.6, ultra45: 1.6, ultra40: 1.6,
};

/** Machines whose picture is two rasters side by side, each for a round tube of its own: how much
 *  of the glass one takes. The dd60A's manual (82100010, page 4-2) has the raster square with its
 *  corners just at the edge of the tube, so nothing drawn on it is cut off by the round glass. */
const PAIR: Record<string, number> = { cdc6600: 0.71 };

/** Machines that know only black and white, and draw lines one dot thin on white: with fewer dots on the
 *  glass than in the picture such a line is all but gone. This gives it its ink back; white stays white. */
const INK: Record<string, number> = { star: 2.5, symbolics: 2.5, daybreak: 2.5, perq: 2.5, medley: 2 };

/** The same on all other screens, whose greys and colours must stay as they are: only what is darker than a
 *  light grey close around it is darkened, as the letters of a menu are. */
const INK_ON_GREY = 3;
/** Greys made of black and white dots, which would come out as a pattern of their own. */
const DOTTED = new Set(['apple2', 'datarover', 'macsys1', 'vision']);

type Image = VideoFrame | HTMLImageElement | ImageBitmap | HTMLCanvasElement | HTMLVideoElement;

export function sizeOf(picture: Texture | null | undefined): [number, number] | null {
  const image = picture?.image as Image | null | undefined;
  if (!image) return null;
  if ('videoWidth' in image) return [image.videoWidth, image.videoHeight];
  return 'displayWidth' in image ? [image.displayWidth, image.displayHeight] : [image.width, image.height];
}

export function partOn(id: string, picture: Texture | null | undefined, name = 'screen'): Part {
  const own = surfaceOf(id, name, picture);
  if (own) return own.area;
  const [wide, high] = sizeOf(picture) ?? [0, 0];
  if (!(id in GLASS) || !wide || !high) return CUT[id] ?? WHOLE;
  const wider = wide / high / GLASS[id];
  // A few pixels are no reason for bars.
  if (Math.abs(wider - 1) < 0.02) return WHOLE;
  return wider > 1 ? [0, (1 - wider) / 2, 1, wider] : [(1 - 1 / wider) / 2, 0, 1 / wider, 1];
}

const fadedPast = (at: string, inside = 0) => `
#ifdef USE_EMISSIVEMAP
  // Fades over one pixel: a hard cut climbs a bright picture's side in steps. That pixel is the one past
  // the edge, or some way inside it where the picture goes on with another thing that would shine through.
  vec2 pastEdge = (abs(${at} - 0.5) - 0.5) / max(fwidth(${at}), vec2(1e-6));
  vec2 shown = clamp(${(1 - inside).toFixed(1)} - pastEdge, 0.0, 1.0);
  totalEmissiveRadiance *= shown.x * shown.y;
#endif`;

/** The picture around a point is the same one, four times coarser. Where the glass has as many dots as the
 *  picture, nothing is lost of a letter, and nothing is darkened. */
const inkOnGrey = `
#ifdef USE_EMISSIVEMAP
  vec2 dots = fwidth(vEmissiveMapUv) * vec2(textureSize(emissiveMap, 0));
  vec4 around = texture2D(emissiveMap, vEmissiveMapUv, 2.0);
  #ifdef DECODE_VIDEO_TEXTURE_EMISSIVE
    around = sRGBTransferEOTF(around);
  #endif
  vec3 hues = max(abs(emissiveColor.rgb - emissiveColor.gbr), abs(around.rgb - around.gbr));
  float onGrey = smoothstep(0.2, 0.4, around.g) * (1.0 - smoothstep(0.05, 0.15, max(hues.r, max(hues.g, hues.b))));
  float ink = ${INK_ON_GREY.toFixed(1)} * onGrey * smoothstep(1.0, 2.0, max(dots.x, dots.y));
  totalEmissiveRadiance *= pow(min(1.0, (emissiveColor.g + 0.01) / (around.g + 0.01)), ink);
#endif`;

/** Each half of the picture on its own tube, around the tube's middle. */
const onPair = (share: number) => `
#ifdef USE_EMISSIVEMAP
  float tube = step(0.5, vEmissiveMapUv.x);
  vec2 onTube = (vec2(vEmissiveMapUv.x * 2.0 - tube, vEmissiveMapUv.y) - 0.5) / ${share.toFixed(4)} + 0.5;
  vec2 pairUv = vec2((onTube.x + tube) * 0.5, onTube.y);
#endif
${ShaderChunk.emissivemap_fragment.replace(/vEmissiveMapUv/g, 'pairUv')}${fadedPast('onTube')}`;

/** Where on its own part of a picture a point is, if that also shows other things (surfaces.ts). */
const within = ([left, top, width, height]: Part) => (
  `((vEmissiveMapUv - vec2(${left.toFixed(5)}, ${top.toFixed(5)})) / vec2(${width.toFixed(5)}, ${height.toFixed(5)}))`);

/** Leaves the glass dark where the picture ends, rather than drawing its edge out. */
export function darkOutside(material: MeshStandardMaterial, id = '', area?: Part) {
  const share = PAIR[id];
  const ink = INK[id];
  const onGrey = !ink && !DOTTED.has(id);
  const inked = ink ? `
#ifdef USE_EMISSIVEMAP
  totalEmissiveRadiance = emissive * pow(emissiveColor.rgb, vec3(${ink.toFixed(2)}));
#endif` : onGrey ? inkOnGrey : '';
  const lit = share ? onPair(share) : `#include <emissivemap_fragment>${inked}${area ? fadedPast(within(area), 3) : fadedPast('vEmissiveMapUv')}`;
  material.onBeforeCompile = (shader) => {
    shader.fragmentShader = shader.fragmentShader.replace('#include <emissivemap_fragment>', lit);
  };
  material.customProgramCacheKey = () => (share ? `dark outside, a pair of ${share}` : `dark${ink ? ` ink ${ink}` : ''}${onGrey ? ' ink on grey' : ''} outside${area ? ` ${area.join(' ')}` : ''}`);
}

/** As bright as a lamp may be in smooth glass. A flat panel that leans back mirrors the one above
 *  it from edge to edge, and with a lamp's own light nothing on the panel could be read. */
const CALM = `#include <lights_fragment_maps>
#if defined(USE_ENVMAP) && defined(RE_IndirectSpecular)
  radiance = min(radiance, vec3(2.5));
#endif`;
export function calmLamps(material: MeshStandardMaterial) {
  const { onBeforeCompile } = material;
  const key = material.customProgramCacheKey();
  if (key.startsWith('calm')) return;
  material.onBeforeCompile = (shader, renderer) => {
    onBeforeCompile.call(material, shader, renderer);
    shader.fragmentShader = shader.fragmentShader.replace('#include <lights_fragment_maps>', CALM);
  };
  material.customProgramCacheKey = () => `calm ${key}`;
}
