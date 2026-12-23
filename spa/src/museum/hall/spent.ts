import type { Thing } from './tour';

/** The button that was pressed last. Coming back from what it did, one still looks at
 *  it: it is there to press again only once one has looked away from it. */
export class Spent {
  private last = '';
  private byEye = true;

  /** `pointer` is where a free mouse is; null looks with the middle of the picture. */
  press(thing: Thing, pointer: [number, number] | null) {
    this.last = JSON.stringify(thing);
    this.byEye = pointer === null;
  }

  /** What there is to press of what one looks at. */
  left(thing: Thing | null, pointer: [number, number] | null): Thing | null {
    if (JSON.stringify(thing) === this.last) return null;
    // Until it is captured again a mouse points anywhere, while the eye has not moved.
    if (!this.byEye || pointer === null) this.last = '';
    return thing;
  }
}
