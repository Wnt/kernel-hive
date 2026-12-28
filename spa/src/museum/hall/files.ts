import { LinearFilter, RepeatWrapping, SRGBColorSpace, Texture } from 'three';
import { publicAssetUrl } from '../../data/publicAssetUrl';
import { take } from './ahead';
import { inTurn, LEAN, shrink, TIGHT } from './lean';
import { version } from './release.json';

// The hall's models and baked light are too big for git. They are published to
// the server under /hall/<version>/ (scripts/dev/publish-hall.py), and
// release.json names the version this build was made for.
export class HallMissing extends Error {}

const base: string = import.meta.env.VITE_HALL_BASE ?? '/hall/';
// Some hosts know no .gz; hall-preview.sh names the packed files otherwise.
const packed: string = import.meta.env.VITE_HALL_PACKED ?? '.gz';
export const addressOf = (name: string) => `${base}${version}/${name}`;
export const addressOfPacked = (name: string) => addressOf(`${name}${packed}`);
/** Some pictures are the hall's own, others are the museum's. */
export const addressOfPicture = (name: string) => (/^(\/|blob:)|\/(posters|mfp)\//.test(name) ? name : addressOf(name));
/** Stations whose first poster shows the machine itself, not what is on its screen. */
const SCREENS: Record<string, string> = { hpm477: 'panel', blade1000: 'screen', ultra80: 'screen', ultra45: 'screen' };
const posterOf = (station: string) => publicAssetUrl(`/posters/${station}/${SCREENS[station] ?? 'desktop'}.webp`);

/** What stands on the glass of machines without a station: a station's picture
 *  that fits, or one drawn for the machine. The others are switched off. */
const LIT: Record<string, string> = {
  voyager: 'voyager/screen',
  indigo2: 'irix/desktop',
  desk_ibm3036: 'desk_ibm3036/screen',
};
export const pictureOf = ({ id, station }: { id: string; station?: boolean }) => {
  if (station !== false) return posterOf(id);
  return id in LIT ? publicAssetUrl(`/posters/${LIT[id]}.webp`) : null;
};

/** What stands on the other screen of a machine that has two. Its far model has it painted on. */
const SECOND: Record<string, string> = { desk_ibm3036: 'desk_ibm3036/second' };
export const secondOf = ({ id }: { id: string }) => (id in SECOND ? publicAssetUrl(`/posters/${SECOND[id]}.webp`) : null);

/** One line that drops among some hundred files is no reason to close the museum. */
export async function patiently<T>(fetchIt: () => Promise<T>, waits = [400, 1500, 4000]): Promise<T> {
  try {
    return await fetchIt();
  } catch (error) {
    const [wait, ...rest] = waits;
    if (wait === undefined || error instanceof HallMissing || (error as Error).name === 'AbortError') throw error;
    await new Promise((resolve) => { setTimeout(resolve, wait); });
    return patiently(fetchIt, rest);
  }
}

export const fetchFile = (name: string, signal?: AbortSignal) => patiently(() => fetchOnce(name, signal));

async function fetchOnce(name: string, signal?: AbortSignal): Promise<Response> {
  if (!version) throw new HallMissing('no hall release');
  const ahead = await take(addressOf(name))?.catch(() => null);
  if (ahead) return new Response(ahead);
  const response = await fetch(addressOf(name), { signal });
  // The dev server answers an unknown path with the app's own page.
  if (response.status === 404 || response.headers.get('content-type')?.startsWith('text/html')) {
    throw new HallMissing(name);
  }
  if (!response.ok) throw new Error(`${name}: ${response.status}`);
  // All of it, as the line may also drop on the way.
  return new Response(await response.blob());
}

/** Models that have a file for phones too, phone/<name>, with smaller pictures (blender/halls/phone_model.py). */
const smaller = new Set<string>();
/** `names`: as the tour lists them, which knows what its release has. */
export function haveSmaller(names: string[] = [], lean = LEAN) {
  smaller.clear();
  if (lean) for (const name of names) smaller.add(name);
}
export const modelFile = (name: string) => (smaller.has(name) ? `phone/${name}` : name);

const unpacked = new Map<string, Promise<ArrayBuffer>>();

/** Models and geometry are published gzipped, which halves them. Several machines can have the same
 *  model: whoever asks while it is on its way gets the same one. With a `signal` it is one's own. */
export function fetchPacked(name: string, signal?: AbortSignal): Promise<ArrayBuffer> {
  if (signal) return unpack(name, signal);
  let bytes = unpacked.get(name);
  if (!bytes) {
    bytes = unpack(name).finally(() => unpacked.delete(name));
    unpacked.set(name, bytes);
  }
  return bytes;
}

async function unpack(name: string, signal?: AbortSignal): Promise<ArrayBuffer> {
  const { body } = await fetchFile(`${name}${packed}`, signal);
  return new Response(body!.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

const AS_IS = { imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' } as const;
const REDUCED = { ...AS_IS, resizeWidth: TIGHT ? 256 : 480, resizeQuality: 'high' } as const;

async function fetchPicture(address: string): Promise<Blob> {
  const ahead = await take(address)?.catch(() => null);
  if (ahead) return ahead;
  const response = await fetch(address);
  if (!response.ok) throw new Error(`${address}: ${response.status}`);
  return response.blob();
}

/** `whole`: the width of the picture this one was made smaller from, if it was. */
export async function fetchTexture(
  name: string,
  { srgb = true, repeat = true, mipmaps = true, small = false, most = Infinity, shut = false, whole = 0 } = {},
): Promise<Texture> {
  let width = whole;
  const image = await patiently(async () => {
    const bytes = await fetchPicture(addressOfPicture(name));
    const open = async () => {
      const opened = await createImageBitmap(bytes, small ? REDUCED : AS_IS);
      width ||= opened.width;
      return shrink(opened, most);
    };
    return TIGHT ? inTurn(open) : open();
  });
  const made = new Texture(image);
  // Places in the picture are given in the pixels it was made with.
  made.userData.share = image.width / width;
  // The page needs no copy of its own once the picture is on the graphics card.
  if (shut) made.onUpdate = () => image.close();
  made.flipY = false; // ImageBitmaps ignore it; uvs are turned instead
  if (srgb) made.colorSpace = SRGBColorSpace;
  if (repeat) made.wrapS = made.wrapT = RepeatWrapping;
  made.generateMipmaps = mipmaps;
  if (!mipmaps) made.minFilter = LinearFilter;
  made.anisotropy = 8;
  made.needsUpdate = true;
  return made;
}

/** A station's picture small enough that a hall full of them fits a phone. */
export const SMALL = { repeat: false, small: true };

/** Pictures shared by several rooms, fetched once for as long as one hall lives. */
export class TextureShelf {
  private shelf = new Map<string, Promise<Texture>>();
  /** How many have borrowed a picture and not given it back. */
  private lent = new Map<string, number>();

  /** Like `get`, for one that gives it back: whoever is the last to do so lets go of it. */
  lend(name: string, options?: Parameters<typeof fetchTexture>[1]) {
    this.lent.set(name, (this.lent.get(name) ?? 0) + 1);
    return this.get(name, options);
  }

  giveBack(name: string) {
    const left = (this.lent.get(name) ?? 0) - 1;
    if (left > 0) { this.lent.set(name, left); return; }
    this.lent.delete(name);
    this.drop(name);
  }

  get(name: string, options?: Parameters<typeof fetchTexture>[1]) {
    let coming = this.shelf.get(name);
    if (!coming) {
      coming = fetchTexture(name, options);
      this.shelf.set(name, coming);
      coming.catch(() => this.shelf.delete(name)); // so that it can be tried again
    }
    return coming;
  }

  /** Lets go of a picture that only one room used. */
  drop(name: string) {
    this.shelf.get(name)?.then((texture) => {
      texture.dispose();
      (texture.image as ImageBitmap).close();
    }, () => {});
    this.shelf.delete(name);
  }

  dispose() {
    for (const name of [...this.shelf.keys()]) this.drop(name);
  }
}
