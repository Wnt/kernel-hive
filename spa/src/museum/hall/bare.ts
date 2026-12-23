// The light on a table was computed with its machine standing there. When the
// machine comes apart, the piece of the light picture under it is exchanged for
// one computed without the machine, and put back afterwards.
import { Texture, Vector2, type WebGLRenderer } from 'three';
import { fetchTexture } from './files';
import { resized } from './lean';
import type { HallMachine, Place } from './place';

const PLAIN = { srgb: false, repeat: false, mipmaps: false };

interface Patch { at: Vector2; bare: Texture; stood: Texture }

interface Piece { at: [number, number]; size: [number, number]; bare: Texture }

/** Where the pieces of two machines overlap, each still has the other's shade. */
async function lightest({ at: [x, y], size: [w, h], bare }: Piece, others: Piece[]) {
  const canvas = new OffscreenCanvas(w, h);
  const draw = canvas.getContext('2d')!;
  draw.drawImage(bare.image as ImageBitmap, 0, 0);
  draw.globalCompositeOperation = 'lighten';
  for (const other of others) draw.drawImage(other.bare.image as ImageBitmap, other.at[0] - x, other.at[1] - y);
  const both = new Texture(await createImageBitmap(canvas, { premultiplyAlpha: 'none', colorSpaceConversion: 'none' }));
  both.flipY = false;
  return both;
}

export class BareTable {
  private patches: Patch[] = [];
  private on = false;

  constructor(private renderer: WebGLRenderer, private light: Texture) {}

  static async load(renderer: WebGLRenderer, { spec, light }: Place, machines: HallMachine[]) {
    const table = new BareTable(renderer, light);
    const wanted = (spec.bare ?? []).filter((one) => machines.some(({ key }) => key === one.key));
    const { share } = light.userData as { share: number };
    const own = ([a, b]: [number, number]): [number, number] => [Math.round(a * share), Math.round(b * share)];
    const pieces = await Promise.all(wanted.map(async ({ key, file, at, size }) => {
      const bare = await fetchTexture(file, PLAIN);
      if (share !== 1) bare.image = await resized(bare.image as ImageBitmap, ...own(size));
      return { key, at: own(at), size: own(size), bare };
    }));
    table.patches = await Promise.all(pieces.map(async (piece) => {
      const { at: [x, y], size: [w, h] } = piece;
      const others = pieces.filter((one) => one.key !== piece.key && one.at[0] < x + w && x < one.at[0] + one.size[0]
        && one.at[1] < y + h && y < one.at[1] + one.size[1]);
      const bare = others.length ? await lightest(piece, others) : piece.bare;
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
