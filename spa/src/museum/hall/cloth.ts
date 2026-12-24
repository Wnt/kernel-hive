// How a sheet of paper moves: a grid of points that keep their distances, hardly
// bend, fall slowly and are pulled at by a hand. It knows nothing of what it looks
// like (sheet.ts) or where it lies. All in millimetres and seconds; the sheet's
// own plane is x to its right and y to its top, seen from its printed side.
import type { Matrix4, Vector3 } from 'three';

const ACROSS = 8;
const DOWN = 10;
const STEP = 1 / 300;
/** After a pause the paper goes on from where it was, not in one leap. */
const LONGEST = 1 / 30;
/** Millimetres a second at which a hand moves the paper at most. */
const HAND = 6000;
/** Farther apart than this, or this far beside it, a point is not over another sheet; and how far it is lifted at a time. */
const [NEAR, BESIDE, MOST_UP] = [140, 40, 60];
/** One that slides off another has left it so far beside it: half the way between two of its points, and a little. */
const OFF = 24;

/** What acts on a sheet. */
export interface Forces {
  /** Where it belongs: from its own plane to the space it moves in. */
  home: Matrix4;
  /** How eagerly the point x, y goes there, per second; 0 leaves it alone. */
  pull: (x: number, y: number) => number;
  /** The same up and down, as a share: paper that falls is only steered. */
  lift?: number;
  gravity: number;
  /** How much the air holds the broad side of it, per second. */
  air: number;
  /** Puts the point that starts at `i` out of what is solid. */
  solid?: (at: Float32Array, i: number) => void;
}

export class Cloth {
  static readonly across = ACROSS;
  static readonly down = DOWN;
  /** x, y and z of each point, row by row from the top left. */
  readonly at: Float32Array;
  readonly normals: Float32Array;
  /** Each point's own place on the sheet. */
  readonly own: Float32Array;
  private was: Float32Array;
  private speed: Float32Array;
  /** Where each point belongs, and how eagerly it goes there. */
  private goals: Float32Array;
  private eager: Float32Array;
  /** Two points and how far apart they stay. */
  private links: [number, number, number][] = [];
  /** Three points in a row, which paper keeps in line. */
  private bends: [number, number, number][] = [];
  private grip: { i: number; off: [number, number, number]; to: [number, number, number] } | null = null;
  /** The part of a step that the last picture left over. */
  private over = 0;

  /** `stiff`: the share of a bend that one step takes out of it. */
  constructor(readonly wide: number, readonly high: number, private stiff = 0.5) {
    const points = (ACROSS + 1) * (DOWN + 1);
    [this.at, this.normals, this.own, this.was, this.speed, this.goals] = Array.from({ length: 6 }, () => new Float32Array(points * 3));
    this.eager = new Float32Array(points);
    const id = (x: number, y: number) => y * (ACROSS + 1) + x;
    for (let y = 0; y <= DOWN; y += 1) {
      for (let x = 0; x <= ACROSS; x += 1) {
        this.own.set([(x / ACROSS - 0.5) * wide, (0.5 - y / DOWN) * high, 0], id(x, y) * 3);
        const link = (dx: number, dy: number) => {
          if (x + dx < 0 || x + dx > ACROSS || y + dy > DOWN) return;
          this.links.push([id(x, y) * 3, id(x + dx, y + dy) * 3, Math.hypot((dx * wide) / ACROSS, (dy * high) / DOWN)]);
        };
        link(1, 0); link(0, 1); link(1, 1); link(-1, 1);
      }
    }
    const bend = (a: number, b: number, c: number) => { this.bends.push([a * 3, b * 3, c * 3]); };
    for (let y = 0; y <= DOWN; y += 1) for (let x = 1; x < ACROSS; x += 1) bend(id(x - 1, y), id(x, y), id(x + 1, y));
    for (let y = 1; y < DOWN; y += 1) for (let x = 0; x <= ACROSS; x += 1) bend(id(x, y - 1), id(x, y), id(x, y + 1));
  }

  get held() { return this.grip !== null; }

  /** Lays it still and flat. */
  lay(home: Matrix4) {
    this.aim(home);
    this.at.set(this.goals);
    this.speed.fill(0);
    this.over = 0;
    this.face();
  }

  private aim({ elements: m }: Matrix4) {
    const { own, goals } = this;
    for (let i = 0; i < own.length; i += 3) {
      for (let k = 0; k < 3; k += 1) goals[i + k] = m[k] * own[i] + m[4 + k] * own[i + 1] + m[12 + k];
    }
  }

  /** Takes hold of it at a point near it. */
  grab({ x, y, z }: Vector3) {
    const { at } = this;
    let [i, least] = [0, Infinity];
    for (let j = 0; j < at.length; j += 3) {
      const far = Math.hypot(at[j] - x, at[j + 1] - y, at[j + 2] - z);
      if (far < least) [i, least] = [j, far];
    }
    this.grip = { i, off: [at[i] - x, at[i + 1] - y, at[i + 2] - z], to: [at[i], at[i + 1], at[i + 2]] };
  }

  /** The hand goes there with it. */
  drag({ x, y, z }: Vector3) {
    if (!this.grip) return;
    const { off } = this.grip;
    this.grip.to = [x + off[0], y + off[1], z + off[2]];
  }

  letGo() { this.grip = null; }

  /** Moves on by dt seconds; says how fast its fastest point is and how far the farthest is from home. */
  update(dt: number, forces: Forces): { speed: number; off: number } {
    const { at, speed, own, goals, eager } = this;
    this.aim(forces.home);
    for (let i = 0; i < eager.length; i += 1) eager[i] = forces.pull(own[i * 3], own[i * 3 + 1]);
    this.over += Math.min(LONGEST, dt);
    for (; this.over >= STEP; this.over -= STEP) this.step(forces);
    this.face();
    let [fast, off] = [0, 0];
    for (let i = 0; i < at.length; i += 3) {
      let [far, quick] = [0, 0];
      for (let k = i; k < i + 3; k += 1) {
        far += (goals[k] - at[k]) ** 2;
        quick += speed[k] ** 2;
      }
      off = Math.max(off, far);
      fast = Math.max(fast, quick);
    }
    return { speed: Math.sqrt(fast), off: Math.sqrt(off) };
  }

  private step({ lift = 1, gravity, air, solid }: Forces) {
    const { at, goals, was, speed, normals, grip, links, bends, stiff } = this;
    const held = grip?.i ?? -1;
    was.set(at);
    for (let i = 0; i < at.length; i += 3) {
      if (i === held) continue;
      const eager = this.eager[i / 3];
      speed[i + 1] -= gravity * STEP;
      const broad = (speed[i] * normals[i] + speed[i + 1] * normals[i + 1] + speed[i + 2] * normals[i + 2]) * Math.min(1, air * STEP);
      for (let k = 0; k < 3; k += 1) {
        speed[i + k] -= broad * normals[i + k];
        const by = k === 1 ? eager * lift : eager;
        if (by) {
          // As a spring that does not swing past its goal.
          speed[i + k] += (by * by * (goals[i + k] - at[i + k]) - 2 * by * speed[i + k]) * STEP;
        }
        at[i + k] += speed[i + k] * STEP;
      }
    }
    if (grip) {
      const way = grip.to.map((to, k) => to - at[held + k]);
      const share = Math.min(1, (HAND * STEP) / (Math.hypot(...way) || 1));
      way.forEach((by, k) => { at[held + k] += by * share; });
    }
    for (const [a, b, long] of links) {
      const [x, y, z] = [at[b] - at[a], at[b + 1] - at[a + 1], at[b + 2] - at[a + 2]];
      const now = Math.sqrt(x * x + y * y + z * z) || 1;
      const by = (now - long) / now;
      const [toA, toB] = a === held ? [0, 1] : b === held ? [1, 0] : [0.5, 0.5];
      at[a] += x * by * toA; at[a + 1] += y * by * toA; at[a + 2] += z * by * toA;
      at[b] -= x * by * toB; at[b + 1] -= y * by * toB; at[b + 2] -= z * by * toB;
    }
    for (const [a, b, c] of bends) {
      for (let k = 0; k < 3; k += 1) {
        const by = ((at[a + k] + at[c + k]) / 2 - at[b + k]) * stiff;
        if (a !== held) at[a + k] -= by / 2;
        if (b !== held) at[b + k] += by;
        if (c !== held) at[c + k] -= by / 2;
      }
    }
    for (let i = 0; i < at.length; i += 3) {
      if (i !== held) solid?.(at, i);
      for (let k = 0; k < 3; k += 1) speed[i + k] = (at[i + k] - was[i + k]) / STEP;
    }
  }

  /** Keeps it `gap` over another sheet, wherever over it each of its points is; `turned`: this one
   *  or the other lies on its printed side. `off`: which of its points have come off the other
   *  over its edge; they are left alone from then on. */
  stayOver(under: Cloth, gap: number, turned: { under: boolean }, off?: Uint8Array) {
    const { at } = this;
    const { at: low, normals } = under;
    const up = turned.under ? -1 : 1;
    const beside = off ? OFF : BESIDE;
    for (let i = 0; i < at.length; i += 3) {
      if (off?.[i / 3]) continue;
      // The point of the other that this one is over, and how high.
      let [least, high, j] = [beside * beside, 0, -1];
      for (let k = 0; k < low.length; k += 3) {
        const [x, y, z] = [at[i] - low[k], at[i + 1] - low[k + 1], at[i + 2] - low[k + 2]];
        const over = x * normals[k] + y * normals[k + 1] + z * normals[k + 2];
        const aside = x * x + y * y + z * z - over * over;
        if (aside < least && Math.abs(over) < NEAR) [least, high, j] = [aside, over * up, k];
      }
      if (off && j < 0) off[i / 3] = 1;
      if (j < 0 || high >= gap) continue;
      const by = Math.min(MOST_UP, gap - high) * up;
      for (let k = 0; k < 3; k += 1) at[i + k] += normals[j + k] * by;
    }
    this.face();
  }

  /** Works out which way each point of the printed side looks. */
  private face() {
    const { at, normals } = this;
    const row = (ACROSS + 1) * 3;
    for (let y = 0, i = 0; y <= DOWN; y += 1) {
      for (let x = 0; x <= ACROSS; x += 1, i += 3) {
        const [left, right] = [x ? i - 3 : i, x < ACROSS ? i + 3 : i];
        const [up, down] = [y ? i - row : i, y < DOWN ? i + row : i];
        const [ax, ay, az] = [at[right] - at[left], at[right + 1] - at[left + 1], at[right + 2] - at[left + 2]];
        const [bx, by, bz] = [at[up] - at[down], at[up + 1] - at[down + 1], at[up + 2] - at[down + 2]];
        const [nx, ny, nz] = [ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx];
        const long = Math.sqrt(nx * nx + ny * ny + nz * nz) || 1;
        normals[i] = nx / long; normals[i + 1] = ny / long; normals[i + 2] = nz / long;
      }
    }
  }
}
