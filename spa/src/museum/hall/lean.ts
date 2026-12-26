// What a phone keeps of the hall. Its graphics memory is the system's own, and
// Android stops programs when that runs out: first the screen recorder, then the
// page itself. So a phone gets smaller pictures and lets go of what is out of sight.
import { ImageBitmapLoader, Mesh, type CanvasTexture, type Material, type Object3D, type Texture, type WebGLRenderer } from 'three';
import type { Answer, Ask } from './shrink.worker';
import type { GLTFLoaderPlugin, GLTFParser } from 'three/addons/loaders/GLTFLoader.js';

export const LEAN = typeof window !== 'undefined' && window.matchMedia('(pointer: coarse)').matches;
/** Gigabytes, as far as the browser tells: Safari never does, others say no more than 8 or so. */
const memory = () => (navigator as { deviceMemory?: number }).deviceMemory ?? 0;
const wish = () => new URLSearchParams(window.location.search).get('picture');
/** Without floor mirror, beams and glow, for phones with little memory. A slow one leaves them
 *  out by itself (picture.ts); ?picture=full or plain chooses, to measure what they cost. */
export const PLAIN = LEAN && wish() !== 'full' && (wish() === 'plain' || memory() < 8);

/** iPhones and iPads: iOS ends a page at 1.5 GB, and before that, when memory runs short,
 *  the program that draws for it. They are known by not telling how much they have. */
export const TIGHT = LEAN && memory() === 0;

/** Longest sides in pixels: of the pictures one sees, and of those that only shape the shine. */
export interface Sizes { color: number; other: number }
export const NEAR_SIZES: Sizes = TIGHT ? { color: 1024, other: 512 } : { color: 2048, other: 1024 };
export const FAR_SIZES: Sizes = TIGHT ? { color: 512, other: 256 } : { color: 1024, other: 512 };
/** The baked light of a part, and the pictures all rooms share. */
export const BAKED_SIZE = 2048;
export const ATLAS_SIZE = TIGHT ? 2048 : 3072;

const AS_IS = { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' } as const;

/** What a picture of w x h becomes when neither side may be longer than `most`. */
export function fitted(w: number, h: number, most: number): [number, number] {
  const share = Math.min(1, most / Math.max(w, h));
  return [Math.max(1, Math.round(w * share)), Math.max(1, Math.round(h * share))];
}

export async function shrink(bitmap: ImageBitmap, most: number): Promise<ImageBitmap> {
  const [w, h] = fitted(bitmap.width, bitmap.height, most);
  return w === bitmap.width && h === bitmap.height ? bitmap : resized(bitmap, w, h);
}

type Helper = (bitmap: ImageBitmap, w: number, h: number) => Promise<Answer>;

/** The worker, once it has said that it runs; null where it does not. */
let helper: Promise<Helper | null> | null = null;

const callHelper = () => new Promise<Helper | null>((resolve) => {
  if (typeof Worker === 'undefined') { resolve(null); return; }
  const worker = new Worker(new URL('./shrink.worker.ts', import.meta.url), { type: 'module' });
  const waiting = new Map<number, (answer: Answer) => void>();
  let asked = 0;
  worker.onerror = () => resolve(null);
  worker.onmessage = ({ data }: MessageEvent<Answer | 'ready'>) => {
    if (data === 'ready') {
      resolve((bitmap, w, h) => new Promise((answer) => {
        asked += 1;
        waiting.set(asked, answer);
        worker.postMessage({ id: asked, bitmap, w, h } satisfies Ask, [bitmap]);
      }));
      return;
    }
    waiting.get(data.id)?.(data);
    waiting.delete(data.id);
  };
});

/** The picture in another size, in place of the one given. */
export async function resized(bitmap: ImageBitmap, w: number, h: number): Promise<ImageBitmap> {
  helper ??= callHelper().catch(() => null);
  const help = await helper;
  const { bitmap: given, made } = help ? await help(bitmap, w, h) : { bitmap, made: false };
  if (made) return given;
  const small = await createImageBitmap(given, { ...AS_IS, resizeWidth: w, resizeHeight: h, resizeQuality: 'high' });
  given.close();
  return small;
}

// Whole pictures are large, so no more than one is open at a time.
let opening: Promise<unknown> = Promise.resolve();
export function inTurn<T>(open: () => Promise<T>): Promise<T> {
  const made = opening.then(open);
  opening = made.catch(() => {});
  return made;
}

/** Loads a model's pictures no larger than `most`. */
class SmallLoader extends ImageBitmapLoader {
  constructor(private most: number) { super(); }

  override load(url: string, onLoad?: (data: ImageBitmap) => void, _?: unknown, onError?: (error: unknown) => void) {
    const blob = fetch(url).then((response) => response.blob());
    inTurn(async () => shrink(await createImageBitmap(await blob, AS_IS), this.most)).then(onLoad, onError);
  }
}

interface TextureDef { source?: number; extensions?: { EXT_texture_webp?: { source: number } } }
interface MaterialDef { pbrMetallicRoughness?: { baseColorTexture?: { index: number } }; emissiveTexture?: { index: number } }

/** Which textures of a file one sees as pictures. */
export function pictured(materials: MaterialDef[]): Set<number> {
  return new Set(materials
    .flatMap(({ pbrMetallicRoughness: surface, emissiveTexture }) => [surface?.baseColorTexture?.index, emissiveTexture?.index])
    .filter((index) => index !== undefined));
}

/** Takes the place of the loader's own way to a texture. */
export const smallTextures = ({ color, other }: Sizes) => (parser: GLTFParser): GLTFLoaderPlugin => {
  const { textures = [], materials = [] } = parser.json as { textures?: TextureDef[]; materials?: MaterialDef[] };
  const seen = pictured(materials);
  const loaders = { color: new SmallLoader(color), other: new SmallLoader(other) };
  return {
    name: 'EXT_texture_webp',
    loadTexture(index) {
      const { source, extensions } = textures[index];
      const image = extensions?.EXT_texture_webp?.source ?? source;
      if (image === undefined) return null;
      return parser.loadTextureImage(index, image, seen.has(index) ? loaders.color : loaders.other)
        .then((texture: Texture | null) => {
          if (texture) texture.userData.single = true;
          return texture!;
        });
    },
  };
};

/** Once a model's pictures are on the graphics card the page needs no copy of its own. */
export function keepOnCard(root: Object3D, renderer: WebGLRenderer) {
  const pictures = new Set<Texture>();
  root.traverse((part) => {
    if (!(part instanceof Mesh)) return;
    for (const material of [part.material as Material | Material[]].flat()) {
      for (const value of Object.values(material)) {
        const texture = value as Texture | null;
        if (texture?.isTexture && texture.userData.single) pictures.add(texture);
      }
    }
  });
  // Several textures can share one image, so none is closed before all are there.
  for (const texture of pictures) renderer.initTexture(texture);
  for (const texture of pictures) (texture.image as ImageBitmap).close();
}

/** For a picture that is drawn once and never again: when it is on the graphics card, the canvas
 *  gives its memory back. Safari holds a canvas for the page and for the card's program both. */
export function onceDrawn<T extends CanvasTexture>(texture: T, tight = TIGHT): T {
  if (tight) texture.onUpdate = () => Object.assign(texture.image as HTMLCanvasElement, { width: 0, height: 0 });
  return texture;
}

/** The rooms to let go of: all but the one the visitor is in or on the way to, and the
 *  nearest others, `kept` in all. The entrance hall stays. */
export function roomsToLeave(rooms: { part: number; far: number; needed: boolean }[], kept: number): number[] {
  return rooms.filter(({ part }) => part > 0)
    .sort((a, b) => Number(b.needed) - Number(a.needed) || a.far - b.far)
    .slice(kept).filter(({ needed }) => !needed).map(({ part }) => part);
}
