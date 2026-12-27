// Which part of a picture fills a machine's glass. A cathode-ray tube spread any
// mode over all of itself, so most pictures do too. The desktops below were drawn
// for a screen of another shape than the one that stands in the hall: they keep
// their own proportions, between black bars.
import type { MeshStandardMaterial, Texture } from 'three';

/** Left, top, width and height, as shares of the picture; more than all of it leaves bars. */
export type Part = [number, number, number, number];

const WHOLE: Part = [0, 0, 1, 1];

const CUT: Record<string, Part> = {
  // Text or a menu to the very edge, on a tube whose picture runs on behind its bezel: all of it in sight.
  svi328cpm: [-0.032, -0.032, 1.064, 1.064], star: [-0.032, -0.032, 1.064, 1.064], amiga: [-0.012, -0.012, 1.024, 1.024],
  // GEOS stands inside a black border, whose outermost dots a real set hides behind the bezel.
  c64: [0.05, 0.05, 0.9, 0.9],
};

/** How much wider than high the glass is. */
const GLASS: Record<string, number> = {
  macosx: 4 / 3, winxp: 4 / 3, aros: 4 / 3, reactos: 1.314,
  // HP's 19-inch monitor of 2008, 5:4.
  pcbsd: 1.2475, redstar2: 1.2475, redstar3: 1.2475, templeos: 1.2475, toaruos: 1.2475, alpine: 1.2475,
  qnx: 1.2475, // the same panel on SIMATIC's
  sculpt: 16 / 9, ninefront: 1.6, ultra45: 1.6,
};

type Image = VideoFrame | HTMLImageElement | ImageBitmap | HTMLCanvasElement | HTMLVideoElement;

export function sizeOf(picture: Texture | null | undefined): [number, number] | null {
  const image = picture?.image as Image | null | undefined;
  if (!image) return null;
  if ('videoWidth' in image) return [image.videoWidth, image.videoHeight];
  return 'displayWidth' in image ? [image.displayWidth, image.displayHeight] : [image.width, image.height];
}

export function partOn(id: string, picture: Texture | null | undefined): Part {
  const [wide, high] = sizeOf(picture) ?? [0, 0];
  if (!(id in GLASS) || !wide || !high) return CUT[id] ?? WHOLE;
  const wider = wide / high / GLASS[id];
  // A few pixels are no reason for bars.
  if (Math.abs(wider - 1) < 0.02) return WHOLE;
  return wider > 1 ? [0, (1 - wider) / 2, 1, wider] : [(1 - 1 / wider) / 2, 0, 1 / wider, 1];
}

const INSIDE = `#include <emissivemap_fragment>
#ifdef USE_EMISSIVEMAP
  // Fades over the one pixel past the edge: a hard cut climbs a bright picture's side in steps.
  vec2 pastEdge = (abs(vEmissiveMapUv - 0.5) - 0.5) / max(fwidth(vEmissiveMapUv), vec2(1e-6));
  vec2 shown = clamp(1.0 - pastEdge, 0.0, 1.0);
  totalEmissiveRadiance *= shown.x * shown.y;
#endif`;

/** Leaves the glass dark where the picture ends, rather than drawing its edge out. */
export function darkOutside(material: MeshStandardMaterial) {
  material.onBeforeCompile = (shader) => {
    shader.fragmentShader = shader.fragmentShader.replace('#include <emissivemap_fragment>', INSIDE);
  };
  material.customProgramCacheKey = () => 'dark outside';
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
