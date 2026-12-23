// The light on a table was computed with its machine standing there. When the
// machine comes apart, the piece of the light picture under it is exchanged for
// one computed without the machine, and put back afterwards.
import { Texture, Vector2, type WebGLRenderer } from 'three';
import { fetchTexture } from './files';
import type { HallMachine, Place } from './place';

const PLAIN = { srgb: false, repeat: false, mipmaps: false };

interface Patch { at: Vector2; bare: Texture; stood: Texture }

export class BareTable {
  private patches: Patch[] = [];
  private on = false;

  constructor(private renderer: WebGLRenderer, private light: Texture) {}

  static async load(renderer: WebGLRenderer, { spec, light }: Place, { key }: HallMachine) {
    const table = new BareTable(renderer, light);
    const wanted = (spec.bare ?? []).filter((one) => one.key === key);
    table.patches = await Promise.all(wanted.map(async ({ file, at: [x, y], size: [w, h] }) => {
      const bare = await fetchTexture(file, PLAIN);
      const stood = new Texture(await createImageBitmap(light.image as ImageBitmap, x, y, w, h, {
        premultiplyAlpha: 'none', colorSpaceConversion: 'none',
      }));
      stood.flipY = false;
      return { at: new Vector2(x, y), bare, stood };
    }));
    return table;
  }

  show(on: boolean) {
    if (on === this.on) return;
    this.on = on;
    for (const { at, bare, stood } of this.patches) this.renderer.copyTextureToTexture(on ? bare : stood, this.light, null, at);
  }

  dispose() {
    this.show(false);
    for (const { bare, stood } of this.patches) { bare.dispose(); stood.dispose(); }
  }
}
