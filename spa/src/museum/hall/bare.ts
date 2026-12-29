// The light on a table was computed with its machine standing there. When the
// machine comes apart, the piece of the light picture under it is exchanged for
// one computed without the machine, and put back afterwards. For a machine that
// left the lineup since the light was computed it stays exchanged.
import { Box2, FramebufferTexture, LinearFilter, Texture, Vector2, type WebGLRenderer } from 'three';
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
  both.generateMipmaps = false;
  both.minFilter = LinearFilter;
  both.needsUpdate = true; // or the card never gets it, and the copy of it comes to nothing
  return both;
}

/** Waits until the card has done what it was given: a copy asks it for its settings, and the page stops until it answers. */
async function atRest(renderer: WebGLRenderer) {
  const gl = renderer.getContext() as WebGL2RenderingContext;
  const mark = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0);
  if (!mark) return;
  gl.flush();
  while (!gl.isContextLost() && gl.getSyncParameter(mark, gl.SYNC_STATUS) !== gl.SIGNALED) {
    await new Promise((resolve) => { setTimeout(resolve, 8); });
  }
  gl.deleteSync(mark);
}

/** A piece of the light as it is now, copied on the graphics card: cut out of the whole
 *  picture on the page it takes a quarter of a second, in which nothing moves. */
function cut(renderer: WebGLRenderer, light: Texture, x: number, y: number, w: number, h: number) {
  const piece = new FramebufferTexture(w, h);
  renderer.initTexture(light);
  renderer.copyTextureToTexture(light, piece, new Box2(new Vector2(x, y), new Vector2(x + w, y + h)));
  return piece;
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
    await atRest(renderer);
    table.patches = await Promise.all(pieces.map(async (piece) => {
      const { at: [x, y], size: [w, h] } = piece;
      const others = pieces.filter((one) => one.key !== piece.key && one.at[0] < x + w && x < one.at[0] + one.size[0]
        && one.at[1] < y + h && y < one.at[1] + one.size[1]);
      const bare = others.length ? await lightest(piece, piece.bare.image as ImageBitmap, others) : piece.bare;
      const away = [piece, ...others].filter(({ key }) => gone.has(key));
      if (!away.length) return { at: new Vector2(x, y), bare, stood: cut(renderer, light, x, y, w, h) };
      const baked = await createImageBitmap(light.image as ImageBitmap, x, y, w, h, {
        premultiplyAlpha: 'none', colorSpaceConversion: 'none',
      });
      return { at: new Vector2(x, y), bare, stood: await lightest(piece, baked, away) };
    }));
    // To have them there before the copy too.
    for (const { bare } of table.patches) renderer.initTexture(bare);
    await atRest(renderer);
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
