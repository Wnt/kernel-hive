// The picture enlarged by hand, as two fingers do: how much, and which point of it
// is in the middle, as shares of its width and height.
import type { PerspectiveCamera } from 'three';

const CLOSEST = 5;
const WHOLE = { zoom: 1, x: 0.5, y: 0.5 };
type Point = [number, number];

export class Loupe {
  zoom = 1;
  x = 0.5;
  y = 0.5;
  private goal = { ...WHOLE };

  /** `by` times closer: to the middle, or to what is between two fingers that
   *  moved from one point of the page to another. */
  enlarge(by: number, at: { box: Pick<DOMRect, 'left' | 'top' | 'width' | 'height'>; from: Point; to: Point } | null) {
    const { zoom } = this;
    const next = Math.min(CLOSEST, Math.max(1, zoom * by));
    const middle = (now: number, a: number, b: number) => {
      const there = now + (a - 0.5) / zoom - (b - 0.5) / next;
      return Math.min(1 - 0.5 / next, Math.max(0.5 / next, there));
    };
    this.goal = !at ? { ...WHOLE, zoom: next } : {
      zoom: next,
      x: middle(this.x, (at.from[0] - at.box.left) / at.box.width, (at.to[0] - at.box.left) / at.box.width),
      y: middle(this.y, (at.from[1] - at.box.top) / at.box.height, (at.to[1] - at.box.top) / at.box.height),
    };
    Object.assign(this, this.goal);
  }

  /** Shows that part of a camera's picture, moved by `shift` of its width and height. */
  frame(camera: PerspectiveCamera, w: number, h: number, [across, down]: number[]) {
    const { zoom, x, y } = this;
    camera.setViewOffset(w * zoom, h * zoom, w * (x * zoom - 0.5 + across), h * (y * zoom - 0.5 + down), w, h);
  }

  /** Back to the whole picture, or to the top of one so many times enlarged, smoothly. */
  away(zoom = 1) { this.goal = { zoom, x: 0.5, y: 0.5 / zoom }; }

  /** Moves on by dt seconds and says whether anything moved. */
  update(dt: number): boolean {
    const { goal } = this;
    const far = Math.max(Math.abs(this.zoom - goal.zoom), Math.abs(this.x - goal.x), Math.abs(this.y - goal.y));
    if (!far) return false;
    const share = far < 0.004 ? 1 : 1 - Math.exp(-9 * dt);
    for (const key of ['zoom', 'x', 'y'] as const) this[key] = share === 1 ? goal[key] : this[key] + (goal[key] - this[key]) * share;
    return true;
  }
}
