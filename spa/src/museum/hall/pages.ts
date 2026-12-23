// Pictures of printed pages, fetched when they are looked at. The ones looked
// at last are kept.
import { CanvasTexture, SRGBColorSpace, type Mesh, type MeshBasicMaterial, type MeshStandardMaterial, type Texture } from 'three';
import { fetchTexture } from './files';
import { TIGHT } from './lean';

const KEPT = TIGHT ? 8 : 12;
/** A page: a picture's own address, such as /posters/<station>/<page>.webp, or what draws it once
 *  somebody looks at it. The same page is always the same function. */
export type Page = string | (() => HTMLCanvasElement | Promise<HTMLCanvasElement>);
export type Paper = Mesh & { material: MeshBasicMaterial | MeshStandardMaterial };

export class Pages {
  private shelf = new Map<Page, Promise<Texture | null>>();
  private wanted = new WeakMap<Paper, Page | null>();

  constructor(private changed: () => void) {}

  private async make(page: Page): Promise<Texture> {
    if (typeof page === 'string') return fetchTexture(page, { repeat: false, most: TIGHT ? 1200 : 2048 });
    const drawn = new CanvasTexture(await page());
    drawn.colorSpace = SRGBColorSpace;
    drawn.flipY = false; // as all pictures here
    drawn.anisotropy = 8;
    return drawn;
  }

  private get(url: Page) {
    const coming = this.shelf.get(url) ?? this.make(url).catch((error: unknown) => {
      this.shelf.delete(url);
      console.warn('[museum]', error);
      return null;
    });
    // The one asked for last is the last to go.
    this.shelf.delete(url);
    this.shelf.set(url, coming);
    for (const [old, picture] of this.shelf) {
      if (this.shelf.size <= KEPT) break;
      this.shelf.delete(old);
      void picture.then((made) => made?.dispose());
    }
    return coming;
  }

  /** Prints a page on a sheet; null leaves the sheet white. */
  print(sheet: Paper, url: Page | null) {
    if (this.wanted.get(sheet) === url) return;
    this.wanted.set(sheet, url);
    this.put(sheet, null);
    if (url) void this.get(url).then((picture) => { if (this.wanted.get(sheet) === url) this.put(sheet, picture); });
  }

  private put({ material }: Paper, picture: Texture | null) {
    if (material.map === picture) return;
    material.map = picture;
    material.needsUpdate = true;
    this.changed();
  }

  dispose() {
    for (const picture of this.shelf.values()) void picture.then((made) => made?.dispose());
    this.shelf.clear();
  }
}
