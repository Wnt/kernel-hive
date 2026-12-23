// One part of a model that moves by itself, such as a door, a drawer or a button:
// a named node, and where it goes from the place the model has it in.
import { Quaternion, Vector3, type Object3D } from 'three';

type Three = [number, number, number];
/** A way to slide, or a line to turn about, in the units of the node's parent. */
export type Travel = { move: Three } | { at: Three; axis: Three; deg: number };

export class Joint {
  /** 0 at rest, 1 all the way. */
  now = 0;
  goal = 0;
  private position: Vector3;
  private quaternion: Quaternion;
  private springs = false;

  /** `speed`: how soon it is there, 1/s. */
  constructor(readonly node: Object3D, private travel: Travel, private speed = 7) {
    this.position = node.position.clone();
    this.quaternion = node.quaternion.clone();
  }

  /** Down and up again by itself, as a button goes. */
  press() {
    this.goal = 1;
    this.springs = true;
  }

  /** Moves on by dt seconds and says whether anything moved. */
  update(dt: number): boolean {
    if (this.now === this.goal) return false;
    this.now += (this.goal - this.now) * (1 - Math.exp(-this.speed * dt));
    if (Math.abs(this.now - this.goal) < 2e-3) this.now = this.goal;
    if (this.springs && this.now > 0.9) [this.goal, this.springs] = [0, false];
    this.put();
    return true;
  }

  private put() {
    const { node, travel } = this;
    node.position.copy(this.position);
    node.quaternion.copy(this.quaternion);
    if ('move' in travel) {
      node.position.addScaledVector(new Vector3(...travel.move), this.now);
      return;
    }
    const turn = new Quaternion().setFromAxisAngle(new Vector3(...travel.axis).normalize(), (travel.deg * this.now * Math.PI) / 180);
    const at = new Vector3(...travel.at);
    node.position.sub(at).applyQuaternion(turn).add(at);
    node.quaternion.premultiply(turn);
  }
}
