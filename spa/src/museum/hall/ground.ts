// Where a visitor can stand, and the way from one place to another. All parts of
// the museum share one floor plan: every part's outline, minus its obstacles.
// Both already keep the width of a body off walls and pedestals.
const CELL = 0.2;

type Point = [number, number];

export interface Place { pos: [number, number, number]; rotY: number }
export interface Walk {
  outline: Point[];
  /** x, z, radius */
  obstacles: [number, number, number][];
  stops: { key: string; stand: Point; look: [number, number, number] }[];
  door?: Point;
}
interface Area { outline: Point[]; obstacles: number[][]; box: number[] }

const inside = (outline: Point[], x: number, z: number) => {
  let odd = false;
  for (let i = 0, j = outline.length - 1; i < outline.length; j = i, i += 1) {
    const [ax, az] = outline[i];
    const [bx, bz] = outline[j];
    if ((az > z) !== (bz > z) && x < ((bx - ax) * (z - az)) / (bz - az) + ax) odd = !odd;
  }
  return odd;
};

/** Turns a part's own x, z into the museum's. */
export const placed = ({ pos, rotY }: Place) => {
  const [c, s] = [Math.cos(rotY), Math.sin(rotY)];
  return ([x, z]: Point): Point => [pos[0] + x * c + z * s, pos[2] - x * s + z * c];
};

export class Ground {
  private areas: Area[];
  private x0: number;
  private z0: number;
  private w: number;
  private h: number;
  private open: Uint8Array;
  private cost: Float32Array;

  constructor(parts: { place: Place; walk: Walk }[]) {
    this.areas = parts.map((part) => {
      const move = placed(part.place);
      const outline = part.walk.outline.map(move);
      return {
        outline,
        obstacles: part.walk.obstacles.map(([x, z, r]) => [...move([x, z]), r]),
        box: [0, 1].flatMap((k) => [Math.min(...outline.map((p) => p[k])), Math.max(...outline.map((p) => p[k]))]),
      };
    });
    this.x0 = Math.min(...this.areas.map((a) => a.box[0]));
    this.z0 = Math.min(...this.areas.map((a) => a.box[2]));
    this.w = Math.ceil((Math.max(...this.areas.map((a) => a.box[1])) - this.x0) / CELL) + 1;
    this.h = Math.ceil((Math.max(...this.areas.map((a) => a.box[3])) - this.z0) / CELL) + 1;
    this.open = new Uint8Array(this.w * this.h);
    for (const area of this.areas) {
      const [ax, bx, az, bz] = area.box;
      for (let j = Math.floor((az - this.z0) / CELL); j <= (bz - this.z0) / CELL; j += 1) {
        for (let i = Math.floor((ax - this.x0) / CELL); i <= (bx - this.x0) / CELL; i += 1) {
          if (inside(area.outline, this.x0 + i * CELL, this.z0 + j * CELL)) this.open[j * this.w + i] = 1;
        }
      }
    }
    for (const area of this.areas) {
      for (const [x, z, r] of area.obstacles) {
        for (let j = Math.ceil((z - r - this.z0) / CELL); j <= (z + r - this.z0) / CELL; j += 1) {
          for (let i = Math.ceil((x - r - this.x0) / CELL); i <= (x + r - this.x0) / CELL; i += 1) {
            if (Math.hypot(this.x0 + i * CELL - x, this.z0 + j * CELL - z) < r) this.open[j * this.w + i] = 0;
          }
        }
      }
    }
    // Paths keep off the walls where there is room: cells next to one cost more.
    this.cost = new Float32Array(this.open.length).fill(1);
    for (let j = 2; j < this.h - 2; j += 1) {
      for (let i = 2; i < this.w - 2; i += 1) {
        const at = j * this.w + i;
        for (const [d, extra] of [[1, 2], [2, 0.8]]) {
          if (![at - d, at + d, at - d * this.w, at + d * this.w].every((n) => this.open[n])) {
            this.cost[at] += extra;
            break;
          }
        }
      }
    }
  }

  /** Which part a point is in, or -1. The first one wins where two overlap. */
  part(x: number, z: number) { return this.areas.findIndex((area) => inside(area.outline, x, z)); }

  private cell(x: number, z: number) { return Math.round((z - this.z0) / CELL) * this.w + Math.round((x - this.x0) / CELL); }

  private point(at: number): Point { return [this.x0 + (at % this.w) * CELL, this.z0 + Math.floor(at / this.w) * CELL]; }

  free(x: number, z: number) {
    const [i, j] = [Math.round((x - this.x0) / CELL), Math.round((z - this.z0) / CELL)];
    return i >= 0 && j >= 0 && i < this.w && j < this.h && this.open[j * this.w + i] === 1;
  }

  /** The nearest free cell within `reach`, or -1. */
  near(x: number, z: number, reach = 2) {
    if (this.free(x, z)) return this.cell(x, z);
    let best = -1;
    let least = reach;
    for (let dz = -reach; dz <= reach; dz += CELL) {
      for (let dx = -reach; dx <= reach; dx += CELL) {
        const d = Math.hypot(dx, dz);
        if (d < least && this.free(x + dx, z + dz)) { least = d; best = this.cell(x + dx, z + dz); }
      }
    }
    return best;
  }

  private sees([ax, az]: Point, [bx, bz]: Point) {
    const steps = Math.ceil(Math.hypot(bx - ax, bz - az) / (CELL / 2));
    for (let k = 1; k < steps; k += 1) {
      const t = k / steps;
      const [x, z] = [ax + (bx - ax) * t, az + (bz - az) * t];
      if (!this.free(x, z) || this.cost[this.cell(x, z)] > 2.5) return false;
    }
    return true;
  }

  /** A smooth line of points from one place to another, or null if there is no way. */
  path(from: Point, to: Point): Point[] | null {
    const [start, goal] = [this.near(...from), this.near(...to)];
    if (start < 0 || goal < 0) return null;
    const { w } = this;
    const far = new Float32Array(this.open.length).fill(Infinity);
    const back = new Int32Array(this.open.length).fill(-1);
    const ahead = (at: number) => Math.hypot((at % w) - (goal % w), Math.floor(at / w) - Math.floor(goal / w));
    const heap: Point[] = [];
    const push = (score: number, at: number) => {
      let i = heap.push([score, at]) - 1;
      for (let up = (i - 1) >> 1; i > 0 && heap[up][0] > score; i = up, up = (i - 1) >> 1) {
        [heap[i], heap[up]] = [heap[up], heap[i]];
      }
    };
    const pop = () => {
      const top = heap[0];
      const last = heap.pop()!;
      if (heap.length) {
        heap[0] = last;
        for (let i = 0; ;) {
          let least = i;
          for (const child of [2 * i + 1, 2 * i + 2]) if (heap[child]?.[0] < heap[least][0]) least = child;
          if (least === i) break;
          [heap[i], heap[least]] = [heap[least], heap[i]];
          i = least;
        }
      }
      return top[1];
    };
    const steps: Point[] = [[1, 1], [-1, 1], [w, 1], [-w, 1], [w + 1, 1.4142], [w - 1, 1.4142], [1 - w, 1.4142], [-w - 1, 1.4142]];
    const done = new Uint8Array(this.open.length);
    far[start] = 0;
    push(ahead(start), start);
    while (heap.length) {
      const at = pop();
      if (at === goal) break;
      if (done[at]) continue;
      done[at] = 1;
      for (const [step, length] of steps) {
        const next = at + step;
        if (!this.open[next]) continue;
        const d = far[at] + length * this.cost[next];
        if (d < far[next]) { far[next] = d; back[next] = at; push(d + ahead(next), next); }
      }
    }
    if (far[goal] === Infinity) return null;
    const cells: Point[] = [];
    for (let at = goal; at >= 0; at = back[at]) cells.unshift(this.point(at));
    // Pull the line straight wherever one can see ahead, then round its corners.
    let line: Point[] = [from];
    let k = 0;
    while (k < cells.length - 1) {
      let next = Math.min(cells.length - 1, k + 1);
      for (let n = cells.length - 1; n > next; n -= Math.max(1, Math.floor((n - k) / 24))) {
        if (this.sees(line[line.length - 1], cells[n])) { next = n; break; }
      }
      line.push(cells[next]);
      k = next;
    }
    if (this.free(...to)) line[line.length - 1] = to;
    // A corner is rounded over a metre at most, or the line would cut across what it goes round.
    line = line.flatMap((b, i) => {
      if (!i) return [b];
      const a = line[i - 1];
      const length = Math.hypot(b[0] - a[0], b[1] - a[1]);
      const share = (k: number): Point => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
      return length > 2 ? [share(1 / length), share(1 - 1 / length), b] : [b];
    });
    for (let round = 0; round < 3; round += 1) {
      const cut: Point[] = [line[0]];
      for (let i = 0; i < line.length - 1; i += 1) {
        const [a, b] = [line[i], line[i + 1]];
        cut.push([a[0] * 0.75 + b[0] * 0.25, a[1] * 0.75 + b[1] * 0.25], [a[0] * 0.25 + b[0] * 0.75, a[1] * 0.25 + b[1] * 0.75]);
      }
      cut.push(line[line.length - 1]);
      line = cut;
    }
    return line;
  }
}
