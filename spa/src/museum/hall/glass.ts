// The running picture on a machine's own glass: which machine has one, what it
// shows, and where on it a point of the page is.
import {
  CanvasTexture, LinearMipmapLinearFilter, SRGBColorSpace, VideoTexture,
  type Mesh, type MeshBasicMaterial, type PerspectiveCamera, type Raycaster, type Texture,
} from 'three';
import type { ExactModels } from './exact';
import { partOn, sizeOf } from './fit';
import { hasScreen, liveQuad } from './liveQuad';
import type { HallMachine } from './place';
import { screensOf, type Seat } from './seat';
import { spotOn, type Spot } from './spot';

type Point = [number, number];

export class Glass {
  private live: { machine: HallMachine; picture: Texture; quad: Mesh | null } | null = null;
  /** The picture of the machine last used stays on its glass; it is the hall's own. */
  private desktop: CanvasTexture | VideoTexture | null = null;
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
    const poster = machine && this.exact.poster(machine);
    const live = machine && this.live?.machine === machine ? this.live.picture : null;
    [canvas.width, canvas.height] = sizeOf(live ?? poster) ?? [640, 480];
    // The stream's session asks for the same context again and gets this one.
    const context = canvas.getContext('2d', { alpha: false })!;
    // The poster stays where the running picture cannot be drawn: a frame may have
    // closed meanwhile, and Firefox on Android draws nothing of a video (see play).
    for (const picture of [poster, live]) {
      try {
        if (picture?.image) context.drawImage(picture.image as CanvasImageSource, 0, 0, canvas.width, canvas.height);
      } catch {
        // Without either the glass is dark until the stream begins.
      }
    }
    return canvas;
  }

  /** Lays a canvas or a video on a machine's glass, for as long as it is used and after. */
  lay(machine: HallMachine, picture: HTMLCanvasElement | HTMLVideoElement) {
    const video = picture instanceof HTMLVideoElement;
    const texture = video ? new VideoTexture(picture) : new CanvasTexture(picture);
    texture.generateMipmaps = true; // a video's texture has none by itself
    texture.colorSpace = SRGBColorSpace;
    texture.flipY = false; // the models' uvs start at the top left
    texture.minFilter = LinearMipmapLinearFilter;
    texture.anisotropy = 8;
    this.show(machine, texture);
    this.desktop = texture;
  }

  /** Puts a video in the place of the canvas on the glass. It goes to the graphics
   *  card as it is: Firefox on Android draws nothing of a video on a canvas
   *  (https://bugzilla.mozilla.org/show_bug.cgi?id=1526207). */
  play(video: HTMLVideoElement) {
    if (this.live && this.desktop) this.lay(this.live.machine, video);
  }

  repaint() {
    const { desktop } = this;
    if (!desktop) return;
    const [width, height] = sizeOf(desktop) ?? [0, 0];
    const { userData } = desktop as { userData: { size?: string } };
    // A texture keeps the size it was first sent with.
    if (userData.size !== `${width}x${height}`) {
      desktop.dispose();
      if (this.live) this.exact.show(this.live.machine, desktop); // it may fill another part of the glass
    }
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
    // The bars beside a picture belong to its edge.
    const within = (share: number) => Math.min(Math.max(share, 0), 1);
    return [within(left + uv.x * width), within(top + uv.y * height)];
  }

  /** The part of the picture that fills the glass. */
  private get shown() { return partOn(this.live?.machine.id ?? '', this.live?.picture, this.live ? this.exact.seatedAt(this.live.machine) : undefined); }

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
