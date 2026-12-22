import { ImageBitmapLoader, LinearFilter, RepeatWrapping, SRGBColorSpace, Texture } from 'three';
import { version } from './release.json';

// The hall's models and baked light are too big for git. They are published to
// the server under /hall/<version>/ (scripts/dev/publish-hall.py), and
// release.json names the version this build was made for.
export class HallMissing extends Error {}

const url = (name: string) => `/hall/${version}/${name}`;

export async function fetchFile(name: string): Promise<Response> {
  if (!version) throw new HallMissing('no hall release');
  const response = await fetch(url(name));
  // The dev server answers an unknown path with the app's own page.
  if (response.status === 404 || response.headers.get('content-type')?.startsWith('text/html')) {
    throw new HallMissing(name);
  }
  if (!response.ok) throw new Error(`${name}: ${response.status}`);
  return response;
}

/** Models and geometry are published gzipped, which halves them. */
export async function fetchPacked(name: string): Promise<ArrayBuffer> {
  const { body } = await fetchFile(`${name}.gz`);
  return new Response(body!.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}

const bitmaps = new ImageBitmapLoader()
  .setOptions({ imageOrientation: 'none', premultiplyAlpha: 'none', colorSpaceConversion: 'none' });

export async function fetchTexture(
  name: string,
  { srgb = true, repeat = true, mipmaps = true } = {},
): Promise<Texture> {
  const made = new Texture(await bitmaps.loadAsync(name.startsWith('/') ? name : url(name)));
  made.flipY = false; // ImageBitmaps ignore it; uvs are turned instead
  if (srgb) made.colorSpace = SRGBColorSpace;
  if (repeat) made.wrapS = made.wrapT = RepeatWrapping;
  made.generateMipmaps = mipmaps;
  if (!mipmaps) made.minFilter = LinearFilter;
  made.anisotropy = 8;
  made.needsUpdate = true;
  return made;
}

/** Pictures shared by several rooms, fetched once for as long as one hall lives. */
export class TextureShelf {
  private shelf = new Map<string, Promise<Texture>>();

  get(name: string, options?: Parameters<typeof fetchTexture>[1]) {
    let coming = this.shelf.get(name);
    if (!coming) {
      coming = fetchTexture(name, options);
      this.shelf.set(name, coming);
      coming.catch(() => this.shelf.delete(name)); // so that it can be tried again
    }
    return coming;
  }

  dispose() {
    for (const coming of this.shelf.values()) coming.then((texture) => texture.dispose(), () => {});
    this.shelf.clear();
  }
}
