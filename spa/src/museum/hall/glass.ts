// The running picture on a machine's own glass: which machine has one, what it
// shows, and where on it a point of the page is.
import {
  CanvasTexture, LinearMipmapLinearFilter, SRGBColorSpace,
  type Mesh, type MeshBasicMaterial, type PerspectiveCamera, type Raycaster, type Texture,
} from 'three';
import { PICTURE, type ExactModels } from './exact';
import { hasScreen, liveQuad } from './liveQuad';
import type { HallMachine } from './place';
import { screensOf, type Seat } from './seat';
import { spotOn, type Spot } from './spot';

type Point = [number, number];

export class Glass {
  private live: { machine: HallMachine; picture: Texture; quad: Mesh | null } | null = null;
  /** The picture of the machine last used stays on its glass; it is the hall's own. */
  private desktop: CanvasTexture | null = null;
  /** The point of the glass asked for last. */
  private spot: Spot | null = null;

  constructor(
    private exact: ExactModels,
    private seat: Seat,
    private camera: PerspectiveCamera,
    private canvas: HTMLCanvasElement,
    /** The ray through a point of the page. */
    private cast: (at: Point) => Raycaster,
    private redraw: () => void,
  ) {}

  /** The screen made for an old model while its picture runs. */
  quadOf(machine: HallMachine) { return this.live?.machine === machine ? this.live.quad : null; }

  show(machine: HallMachine | null, picture: Texture | null) {
    if (this.live) {
      this.exact.show(this.live.machine, null);
      if (this.live.quad) {
        this.live.quad.removeFromParent();
        this.live.quad.geometry.dispose();
        (this.live.quad.material as MeshBasicMaterial).dispose();
      }
      this.live = null;
    }
    if (this.desktop && this.desktop !== picture) {
      this.desktop.dispose();
      this.desktop = null;
    }
    if (machine && picture) {
      const quad = machine.body ? liveQuad(machine.body, picture) : null;
      if (quad) machine.holder.add(quad);
      this.live = { machine, picture, quad };
      this.exact.show(machine, picture);
    }
    this.redraw();
  }

  /** Takes the picture away from the machines of a room that is left. */
  forget(machines: HallMachine[]) {
    if (this.live && machines.includes(this.live.machine)) this.show(null, null);
  }

  usable(machine: HallMachine) {
    if (machine.body) return hasScreen(machine.body);
    const model = this.exact.model(machine);
    return model !== null && screensOf(model).length > 0;
  }

  still(machine: HallMachine | null): HTMLCanvasElement {
    const canvas = document.createElement('canvas');
    [canvas.width, canvas.height] = [640, 480];
    const picture = machine && (this.live?.machine === machine ? this.live.picture : this.exact.poster(machine));
    const image = picture?.image as VideoFrame | HTMLImageElement | ImageBitmap | HTMLCanvasElement | null | undefined;
    if (image) {
      [canvas.width, canvas.height] = 'displayWidth' in image
        ? [image.displayWidth, image.displayHeight] : [image.width, image.height];
    }
    // The stream's session asks for the same context again and gets this one.
    const context = canvas.getContext('2d', { alpha: false })!;
    try {
      if (image) context.drawImage(image, 0, 0);
    } catch {
      // A frame that closed meanwhile: the glass is dark until the stream begins.
    }
    return canvas;
  }

  /** Lays a canvas on a machine's glass, for as long as it is used and after. */
  lay(machine: HallMachine, canvas: HTMLCanvasElement) {
    const texture = new CanvasTexture(canvas);
    texture.colorSpace = SRGBColorSpace;
    texture.flipY = false; // the models' uvs start at the top left
    texture.minFilter = LinearMipmapLinearFilter;
    texture.anisotropy = 8;
    this.show(machine, texture);
    this.desktop = texture;
  }

  repaint() {
    const { desktop } = this;
    if (!desktop) return;
    const { width, height } = desktop.image as HTMLCanvasElement;
    const { userData } = desktop as { userData: { size?: string } };
    // A texture keeps the size it was first sent with.
    if (userData.size !== `${width}x${height}`) desktop.dispose();
    userData.size = `${width}x${height}`;
    desktop.needsUpdate = true;
    this.redraw();
  }

  at(at: Point, nearest: boolean): Point | null {
    const { screens, middle } = this.seat;
    const uvAt = (spot: Point) => this.cast(spot).intersectObjects(screens, false)[0]?.uv ?? null;
    let uv = uvAt(at);
    if (!uv && nearest && middle) {
      const box = this.canvas.getBoundingClientRect();
      const { x, y } = middle.project(this.camera);
      let inside: Point = [box.left + ((x + 1) / 2) * box.width, box.top + ((1 - y) / 2) * box.height];
      let outside = at;
      uv = uvAt(inside);
      for (let i = 0; i < 12; i += 1) {
        const half: Point = [(inside[0] + outside[0]) / 2, (inside[1] + outside[1]) / 2];
        const found = uvAt(half);
        if (found) [uv, inside] = [found, half];
        else outside = half;
      }
    }
    if (!uv) return null;
    const [left, top, width, height] = this.shown;
    return [left + uv.x * width, top + uv.y * height];
  }

  /** The part of the picture that fills the glass. */
  private get shown() { return PICTURE[this.live?.machine.id ?? ''] ?? [0, 0, 1, 1]; }

  /** Where on the page a point of the picture is; for one that is not on the glass, the nearest that is. */
  pageOf([across, down]: Point): Point | null {
    const [left, top, width, height] = this.shown;
    const [u, v] = [(across - left) / width, (down - top) / height];
    const { screens } = this.seat;
    if (this.spot?.u !== u || this.spot.v !== v || !screens.includes(this.spot.mesh)) this.spot = spotOn(screens, u, v);
    if (!this.spot) return null;
    const { x, y } = this.spot.at.clone().applyMatrix4(this.spot.mesh.matrixWorld).project(this.camera);
    const box = this.canvas.getBoundingClientRect();
    return [box.left + ((x + 1) / 2) * box.width, box.top + ((1 - y) / 2) * box.height];
  }
}
