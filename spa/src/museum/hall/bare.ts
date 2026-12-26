// The light on a table was computed with its machine standing there. When the
// machine comes apart, the piece of the light picture under it is exchanged for
// one computed without the machine, and put back afterwards. For a machine that
// left the lineup since the light was computed it stays exchanged.
import { Texture, Vector2, type WebGLRenderer } from 'three';
import { fetchTexture } from './files';
import { resized } from './lean';
import type { HallMachine, Place } from './place';

const PLAIN = { srgb: false, repeat: false, mipmaps: false };

interface Patch { at: Vector2; bare: Texture; stood: Texture }

interface Piece { at: [number, number]; size: [number, number]; bare: Texture }

/** Where the pieces of two machines overlap, each still has the other's shade. */
async function lightest({ at: [x, y], size: [w, h] }: Omit<Piece, 'bare'>, first: ImageBitmap, others: Piece[]) {
  const canvas = new OffscreenCanvas(w, h);
  const draw = canvas.getContext('2d')!;
  draw.drawImage(first, 0, 0);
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

  static async load(renderer: WebGLRenderer, { spec, light, machines: all }: Place, machines: HallMachine[]) {
    const table = new BareTable(renderer, light);
    const gone = new Set(all.filter(({ absent }) => absent).map(({ key }) => key));
    const wanted = (spec.bare ?? []).filter((one) => gone.has(one.key) || machines.some(({ key }) => key === one.key));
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
      const bare = others.length ? await lightest(piece, piece.bare.image as ImageBitmap, others) : piece.bare;
      const baked = await createImageBitmap(light.image as ImageBitmap, x, y, w, h, {
        premultiplyAlpha: 'none', colorSpaceConversion: 'none',
      });
      const stood = await lightest(piece, baked, [piece, ...others].filter(({ key }) => gone.has(key)));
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

/** Machines that are not in the lineup do not stand in the room, nor does their shadow. */
export async function leaveOut(renderer: WebGLRenderer, place: Place, left: (machine: HallMachine) => boolean, closed: () => boolean) {
  for (const machine of place.machines) {
    machine.absent = left(machine);
    machine.holder.visible = !machine.absent;
  }
  const absent = place.machines.filter((machine) => machine.absent);
  if (!absent.length) return;
  const table = await BareTable.load(renderer, place, absent).catch(() => null);
  if (!closed()) table?.show(true);
}
