// The parts of a model that turn or slide by themselves as its machine works, such as a reel of tape.
import { Quaternion, Vector3, type Object3D } from 'three';
import type { Panel } from './lightPanels';
import type { Runs } from './tapeRun';

type Three = [number, number, number];
/** About this axis, or this way. How far is said by the machine's panel (lightPanels.ts). */
export interface Turning { spins?: Three; slides?: Three; runs?: Runs }

/** Seconds and frames between two pictures of them: smooth to the eye, and a slow computer has every other frame to itself. */
const [EACH_S, EACH] = [0.03, 2];
export class Pace {
  private since = 0;
  private frames = 0;
  due(dt: number) {
    this.since += dt;
    this.frames += 1;
    if (this.frames < EACH || this.since < EACH_S) return false;
    [this.since, this.frames] = [0, 0];
    return true;
  }
}

export class Turner {
  private at: Vector3;
  private turned: Quaternion;
  private shown = 0;
  constructor(private node: Object3D, private about: Turning) { [this.at, this.turned] = [node.position.clone(), node.quaternion.clone()]; }

  show(panel: Panel): boolean {
    const by = panel.turnOf?.(this.node.name) ?? this.shown;
    if (Math.abs(by - this.shown) < 1e-4) return false;
    this.shown = by;
    const { node, about: { spins, slides } } = this;
    if (slides) node.position.copy(this.at).addScaledVector(new Vector3(...slides), by);
    if (spins) node.quaternion.setFromAxisAngle(new Vector3(...spins).normalize(), by % (2 * Math.PI)).multiply(this.turned);
    node.updateMatrixWorld(true);
    return true;
  }
}
