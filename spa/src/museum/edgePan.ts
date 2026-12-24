import type { Hall } from './hall/engine';

type Point = [number, number];
type Span = [low: number, high: number];

/** How near the edge of the page a mouse moves an enlarged picture on, as a share of it, and at least so many pixels. */
const BAND = 0.1;
const LEAST = 28;
/** Pages a second, with the mouse at the very edge. */
const SPEED = 1.1;

/** How far the picture is to move along one way of the page, in pixels a second: towards the
 *  mouse's edge, until what lies past it is in sight with a little air round it. */
export function pushOf(at: number, [low, high]: Span, [from, to]: Span): number {
  const band = Math.max(LEAST, (high - low) * BAND);
  const speed = (deep: number) => Math.min(1, deep / band) * SPEED * (high - low);
  if (at < low + band && from < low + LEAST) return speed(low + band - at);
  if (at > high - band && to > high - LEAST) return -speed(at - high + band);
  return 0;
}

/**
 * Moves the enlarged picture of a machine with the mouse, as SeatCursor does with the pointer of a
 * finger. A mouse cannot be held inside the page, so near its edge it moves the picture on under it.
 */
export class EdgePan {
  private at: Point | null = null;
  private next = 0;
  private before = 0;

  /** `moved`: the picture is in another place under the mouse, which stays at this point of the page. */
  constructor(private hall: Hall, private canvas: HTMLCanvasElement, private moved: (at: Point) => void) {}

  /** The mouse moved here. */
  follow(at: Point) {
    this.at = at;
    if (this.next || !this.hall.enlarged) return;
    this.before = performance.now();
    this.next = requestAnimationFrame(this.step);
  }

  /** Not until the mouse moves again: it left the page, or its owner moves the picture by hand. */
  stop() {
    this.at = null;
    if (this.next) cancelAnimationFrame(this.next);
    this.next = 0;
  }

  private step = (now: number) => {
    this.next = 0;
    const { at, hall } = this;
    const shown = at && hall.enlarged && hall.seat.settled ? hall.screenBox() : null;
    if (!at || !shown) return;
    const dt = Math.min(0.05, Math.max(0, now - this.before) / 1000);
    this.before = now;
    const box = this.canvas.getBoundingClientRect();
    const [x, y] = [
      pushOf(at[0], [box.left, box.right], [shown.left, shown.right]),
      pushOf(at[1], [box.top, box.bottom - hall.seat.covered], [shown.top, shown.bottom]),
    ];
    if (!x && !y) return;
    // Where the last frame has brought the picture.
    this.moved(at);
    hall.zoom(1, at, [at[0] + x * dt, at[1] + y * dt]);
    this.next = requestAnimationFrame(this.step);
  };
}
