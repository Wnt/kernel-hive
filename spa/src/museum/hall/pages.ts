// Pictures of printed pages, fetched when they are looked at. The ones looked
// at last are kept.
import { CanvasTexture, SRGBColorSpace, type Mesh, type MeshBasicMaterial, type MeshStandardMaterial, type Texture } from 'three';
import { fetchTexture } from './files';
import { onceDrawn, TIGHT } from './lean';

const KEPT = TIGHT ? 8 : 12;
/** A page: a picture's own address, such as /posters/<station>/<page>.webp, or what draws it once
 *  somebody looks at it. The same page is always the same function. */
export type Page = string | Drawn;
/** `of`: the address of the picture that is drawn on, where there is one. */
export type Drawn = (() => HTMLCanvasElement | Promise<HTMLCanvasElement>) & { of?: string };
export type Paper = Mesh & { material: MeshBasicMaterial | MeshStandardMaterial };

const pictured = (page: Page) => (typeof page === 'string' ? page : page.of ?? page);

export class Pages {
  private shelf = new Map<Page, Promise<Texture | null>>();
  private wanted = new WeakMap<Paper, Page | null>();

  /** `once`: nothing is written on its pages later. */
  constructor(private changed: () => void, private once = false) {}

  private async make(page: Page): Promise<Texture> {
    if (typeof page === 'string') return fetchTexture(page, { repeat: false, most: TIGHT ? 1200 : 2048 });
    const drawn = new CanvasTexture(await page());
    drawn.colorSpace = SRGBColorSpace;
    drawn.flipY = false; // as all pictures here
    drawn.anisotropy = 8;
    return this.once ? onceDrawn(drawn) : drawn;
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
    const was = this.wanted.get(sheet);
    if (was === url) return;
    this.wanted.set(sheet, url);
    // The same page with something written on it, or without: the one that is there will do until then.
    if (!was || !url || pictured(was) !== pictured(url)) this.put(sheet, null);
    if (url) void this.get(url).then((picture) => { if (this.wanted.get(sheet) === url) this.put(sheet, picture); });
  }

  /** Draws on a page that is drawn here, once it is there. */
  write(page: Drawn, draw: (context: CanvasRenderingContext2D) => void) {
    void this.shelf.get(page)?.then((made) => {
      const context = made && (made.image as HTMLCanvasElement).getContext('2d');
      if (!context) return;
      draw(context);
      made.needsUpdate = true;
      this.changed();
    });
  }

  /** Draws a page anew, over what it looked like. */
  redo(page: Drawn) {
    void this.shelf.get(page)?.then(async (made) => {
      if (!made) return;
      made.image = await page();
      made.needsUpdate = true;
      this.changed();
    });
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
