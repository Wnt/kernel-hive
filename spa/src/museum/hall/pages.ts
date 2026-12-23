// Pictures of printed pages, fetched when they are looked at. The ones looked
// at last are kept.
import type { Mesh, MeshBasicMaterial, MeshStandardMaterial, Texture } from 'three';
import { fetchTexture } from './files';

const KEPT = 12;
export type Paper = Mesh & { material: MeshBasicMaterial | MeshStandardMaterial };

export class Pages {
  private shelf = new Map<string, Promise<Texture | null>>();
  private wanted = new WeakMap<Paper, string | null>();

  constructor(private changed: () => void) {}

  private get(url: string) {
    const coming = this.shelf.get(url) ?? fetchTexture(url, { repeat: false }).catch((error: unknown) => {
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
  print(sheet: Paper, url: string | null) {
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
