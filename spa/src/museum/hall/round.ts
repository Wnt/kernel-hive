// A picture of a place all round a point, one of its six sides at a time, so that
// taking it does not hold up a visitor who walks meanwhile.
import {
  CubeCamera, Group, HalfFloatType, LinearFilter, LinearMipmapLinearFilter, WebGLCubeRenderTarget,
  type Camera, type Object3D, type Scene, type Vector3, type WebGLRenderer,
} from 'three';

interface Sitting { at: Vector3; size: number; blurred?: boolean; lamps: Group; room: Object3D; hidden: () => Object3D[] }

export class RoundPicture {
  readonly target: WebGLCubeRenderTarget;
  private eye: CubeCamera;
  private side = 0;

  constructor(private renderer: WebGLRenderer, private scene: Scene, private what: Sitting) {
    const { size, blurred = false, at } = what;
    this.target = new WebGLCubeRenderTarget(size, {
      type: HalfFloatType, generateMipmaps: blurred, minFilter: blurred ? LinearMipmapLinearFilter : LinearFilter,
    });
    this.eye = new CubeCamera(0.05, 120, this.target);
    this.eye.position.copy(at);
    this.eye.coordinateSystem = renderer.coordinateSystem;
    this.eye.updateCoordinateSystem();
    this.eye.updateMatrixWorld();
  }

  get done() { return this.side === 6; }

  /** Takes the next side; true when it was the last. */
  next(): boolean {
    const { renderer, target, what: { lamps, room, hidden } } = this;
    const before = renderer.getRenderTarget();
    const { generateMipmaps } = target.texture;
    const { visible } = room;
    const away = hidden().filter((thing) => thing.visible);
    for (const thing of away) thing.visible = false;
    room.visible = true;
    room.add(lamps);
    // The smaller copies are made once all sides are there.
    target.texture.generateMipmaps = generateMipmaps && this.side === 5;
    renderer.setRenderTarget(target, this.side);
    renderer.render(this.scene, this.eye.children[this.side] as Camera);
    renderer.setRenderTarget(before);
    target.texture.generateMipmaps = generateMipmaps;
    room.remove(lamps);
    room.visible = visible;
    for (const thing of away) thing.visible = true;
    this.side += 1;
    return this.done;
  }

  dispose() { this.target.dispose(); }
}
