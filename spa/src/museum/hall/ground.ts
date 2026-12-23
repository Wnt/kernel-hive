// Where a visitor can stand, and the way from one place to another. All parts of
// the museum share one floor plan: every part's outline, minus its obstacles.
// Both already keep the width of a body off walls and pedestals.
const CELL = 0.2;
const MARGIN = 0.6;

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

const toEdge = (outline: Point[], x: number, z: number) => {
  let least = Infinity;
  for (let i = 0, j = outline.length - 1; i < outline.length; j = i, i += 1) {
    const [ax, az] = outline[i];
    const [ex, ez] = [outline[j][0] - ax, outline[j][1] - az];
    const k = Math.min(1, Math.max(0, ((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1)));
    const [dx, dz] = [ax + ex * k - x, az + ez * k - z];
    least = Math.min(least, dx * dx + dz * dz);
  }
  return Math.sqrt(least);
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
  private room: Float32Array;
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
    this.x0 = Math.min(...this.areas.map((a) => a.box[0])) - MARGIN;
    this.z0 = Math.min(...this.areas.map((a) => a.box[2])) - MARGIN;
    this.w = Math.ceil((Math.max(...this.areas.map((a) => a.box[1])) + MARGIN - this.x0) / CELL) + 1;
    this.h = Math.ceil((Math.max(...this.areas.map((a) => a.box[3])) + MARGIN - this.z0) / CELL) + 1;
    // How far each spot is from the nearest wall, below zero outside.
    this.room = new Float32Array(this.w * this.h).fill(-MARGIN);
    for (const { outline, box: [ax, bx, az, bz] } of this.areas) {
      this.cells(ax - MARGIN, bx + MARGIN, az - MARGIN, bz + MARGIN, (at, x, z) => {
        const edge = toEdge(outline, x, z);
        this.room[at] = Math.max(this.room[at], inside(outline, x, z) ? edge : -edge);
      });
    }
    for (const [ox, oz, r] of this.areas.flatMap(({ obstacles }) => obstacles)) {
      const reach = r + 3;
      this.cells(ox - reach, ox + reach, oz - reach, oz + reach, (at, x, z) => {
        this.room[at] = Math.min(this.room[at], Math.hypot(x - ox, z - oz) - r);
      });
    }
    this.open = Uint8Array.from(this.room, (room) => Number(room >= 0));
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

  private cells(ax: number, bx: number, az: number, bz: number, visit: (at: number, x: number, z: number) => void) {
    const range = (low: number, high: number, count: number) =>
      [Math.max(0, Math.floor(low / CELL)), Math.min(count - 1, Math.ceil(high / CELL))];
    const [i0, i1] = range(ax - this.x0, bx - this.x0, this.w);
    const [j0, j1] = range(az - this.z0, bz - this.z0, this.h);
    for (let j = j0; j <= j1; j += 1) {
      for (let i = i0; i <= i1; i += 1) visit(j * this.w + i, this.x0 + i * CELL, this.z0 + j * CELL);
    }
  }

  /** Metres to the nearest wall or table, below zero beyond it. */
  clearance(x: number, z: number) {
    const [u, v] = [(x - this.x0) / CELL, (z - this.z0) / CELL];
    const [i, j] = [Math.floor(u), Math.floor(v)];
    if (i < 0 || j < 0 || i >= this.w - 1 || j >= this.h - 1) return -MARGIN;
    const [s, t] = [u - i, v - j];
    const at = j * this.w + i;
    const { room, w } = this;
    return (room[at] * (1 - s) + room[at + 1] * s) * (1 - t) + (room[at + w] * (1 - s) + room[at + w + 1] * s) * t;
  }

  /** Something round comes to stand on the floor; the answer takes it away again. */
  block(ox: number, oz: number, r: number): () => void {
    const before: [at: number, room: number, open: number][] = [];
    const reach = r + 1;
    this.cells(ox - reach, ox + reach, oz - reach, oz + reach, (at, x, z) => {
      const room = Math.min(this.room[at], Math.hypot(x - ox, z - oz) - r);
      if (room === this.room[at]) return;
      before.push([at, this.room[at], this.open[at]]);
      this.room[at] = room;
      this.open[at] = Number(room >= 0);
    });
    return () => { for (const [at, room, open] of before) [this.room[at], this.open[at]] = [room, open]; };
  }

  /** Where a step of dx, dz ends: along a wall it slides instead of stopping. */
  slide([x, z]: Point, dx: number, dz: number): Point {
    const steps = Math.max(1, Math.ceil(Math.hypot(dx, dz) / (CELL / 2)));
    let at: Point = [x, z];
    for (let k = 0; k < steps; k += 1) {
      const next: Point = [at[0] + dx / steps, at[1] + dz / steps];
      for (let push = 0; push < 4; push += 1) {
        const short = -this.clearance(...next);
        if (short <= 0) break;
        const [px, pz] = [
          this.clearance(next[0] + CELL / 2, next[1]) - this.clearance(next[0] - CELL / 2, next[1]),
          this.clearance(next[0], next[1] + CELL / 2) - this.clearance(next[0], next[1] - CELL / 2),
        ];
        const slope = Math.hypot(px, pz) || 1;
        next[0] += (px / slope) * short * 1.02;
        next[1] += (pz / slope) * short * 1.02;
      }
      if (this.clearance(...next) < -0.03 && this.clearance(...next) <= this.clearance(...at)) return at;
      at = next;
    }
    return at;
  }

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
