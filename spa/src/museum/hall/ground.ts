// Where a visitor can stand, and the way from one place to another. Each part of the
// museum has a floor, drawn round what stands there (floor.ts). A part without one has its
// baked plan: an outline, minus circles round what is in it. All of them keep the visitor's
// own width off walls and tables.
import { overAt, roomAt, type Floor } from './floor';

const CELL = 0.1;
const MARGIN = 0.6;
/** How much further a way seems by so little room: one goes near a wall only where there is no other way. */
const TIGHT: [room: number, cost: number][] = [[0.12, 5], [0.3, 3], [0.5, 1.8], [0.7, 1.2]];
/** A straight line cuts no corner closer than this cost. */
const ROOMY = 2;

type Point = [number, number];

export interface Place { pos: [number, number, number]; rotY: number }
export interface Walk {
  outline: Point[];
  /** x, z, radius */
  obstacles: [number, number, number][];
  stops: { key: string; stand: Point; look: [number, number, number] }[];
  door?: Point;
}
interface Area { outline: Point[]; obstacles: number[][]; box: number[]; floor: Floor | null; back: (at: Point) => Point }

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

/** The other way round. */
const unplaced = ({ pos, rotY }: Place) => {
  const [c, s] = [Math.cos(rotY), Math.sin(rotY)];
  return ([x, z]: Point): Point => [(x - pos[0]) * c - (z - pos[2]) * s, (x - pos[0]) * s + (z - pos[2]) * c];
};

const LEAST = (room: number, [x, z, r]: number[], at: Point) => Math.min(room, Math.hypot(at[0] - x, at[1] - z) - r);

const plannedIn = ({ outline, obstacles, box: [ax, bx, az, bz] }: Area, x: number, z: number) => {
  if (x < ax - MARGIN || x > bx + MARGIN || z < az - MARGIN || z > bz + MARGIN) return -MARGIN;
  const edge = toEdge(outline, x, z);
  return obstacles.reduce((room, round) => LEAST(room, round, [x, z]), inside(outline, x, z) ? edge : -edge);
};

const roomIn = (area: Area, x: number, z: number) => (area.floor ? roomAt(area.floor, area.back([x, z])) : plannedIn(area, x, z));

/** A spot counts as free this far beyond where one gets to, or the narrowest ways would fall between two spots. */
const SLACK = 0.03;
const costOf = (room: number) => (room < -SLACK ? 0 : Math.round(10 * (TIGHT.find(([within]) => room < within)?.[1] ?? 1)));

export class Ground {
  private areas: Area[];
  private x0: number;
  private z0: number;
  private w: number;
  private h: number;
  /** What each spot costs to walk over; 0 where nobody can. */
  private cost: Uint8Array;
  /** Round things that stand on the floor besides: x, z, radius. */
  private rounds: [number, number, number][];

  constructor(parts: { place: Place; walk: Walk }[], floors: (Floor | null)[] = [], rounds: [number, number, number][] = []) {
    this.rounds = [...rounds];
    this.areas = parts.map((part, index) => {
      const move = placed(part.place);
      const outline = part.walk.outline.map(move);
      const floor = floors[index] ?? null;
      const corners = floor ? [0, 1].flatMap((i) => [0, 1].map((j) => (
        move([floor.x0 + i * floor.w * floor.cell, floor.z0 + j * floor.h * floor.cell])))) : outline;
      return {
        outline,
        obstacles: part.walk.obstacles.map(([x, z, r]) => [...move([x, z]), r]),
        box: [0, 1].flatMap((k) => [Math.min(...corners.map((p) => p[k])), Math.max(...corners.map((p) => p[k]))]),
        floor,
        back: unplaced(part.place),
      };
    });
    this.x0 = Math.min(...this.areas.map((a) => a.box[0])) - MARGIN;
    this.z0 = Math.min(...this.areas.map((a) => a.box[2])) - MARGIN;
    this.w = Math.ceil((Math.max(...this.areas.map((a) => a.box[1])) + MARGIN - this.x0) / CELL) + 1;
    this.h = Math.ceil((Math.max(...this.areas.map((a) => a.box[3])) + MARGIN - this.z0) / CELL) + 1;
    this.cost = new Uint8Array(this.w * this.h);
    for (const area of this.areas) {
      const [ax, bx, az, bz] = area.box;
      this.cells(ax, bx, az, bz, (at, x, z) => {
        const cost = costOf(this.rounds.reduce((room, round) => LEAST(room, round, [x, z]), roomIn(area, x, z)));
        // Where two parts meet, the one with more room counts.
        if (cost && (!this.cost[at] || cost < this.cost[at])) this.cost[at] = cost;
      });
    }
  }

  /** Which part a point is in, or -1. The first one wins where two overlap. */
  part(x: number, z: number) {
    const planned = this.areas.findIndex((area) => inside(area.outline, x, z));
    if (planned >= 0) return planned;
    // One can get closer to the walls than the baked plan goes.
    const rooms = this.areas.map((area) => (area.floor ? roomIn(area, x, z) : -MARGIN));
    const most = Math.max(...rooms);
    return most > -0.1 ? rooms.indexOf(most) : -1;
  }

  private cells(ax: number, bx: number, az: number, bz: number, visit: (at: number, x: number, z: number) => void) {
    const range = (low: number, high: number, count: number) =>
      [Math.max(0, Math.floor(low / CELL)), Math.min(count - 1, Math.ceil(high / CELL))];
    const [i0, i1] = range(ax - this.x0, bx - this.x0, this.w);
    const [j0, j1] = range(az - this.z0, bz - this.z0, this.h);
    for (let j = j0; j <= j1; j += 1) {
      for (let i = i0; i <= i1; i += 1) visit(j * this.w + i, this.x0 + i * CELL, this.z0 + j * CELL);
    }
  }

  /** Metres to where one can get no further, below zero beyond it. */
  clearance(x: number, z: number) {
    const room = Math.max(-MARGIN, ...this.areas.map((area) => roomIn(area, x, z)));
    return this.rounds.reduce((least, round) => LEAST(least, round, [x, z]), room);
  }

  /** Metres that one bends over a table or a desk there. */
  over(x: number, z: number) {
    return Math.max(0, ...this.areas.map(({ floor, back }) => (floor ? overAt(floor, back([x, z])) : 0)));
  }

  /** The same as clearance on the baked plan, which keeps more off everything: room for a table to stand. */
  planned(x: number, z: number) {
    const room = Math.max(-MARGIN, ...this.areas.map((area) => plannedIn(area, x, z)));
    return this.rounds.reduce((least, round) => LEAST(least, round, [x, z]), room);
  }

  /** Something round comes to stand on the floor; the answer takes it away again. */
  block(ox: number, oz: number, r: number): () => void {
    const round: [number, number, number] = [ox, oz, r];
    const reach = r + 1;
    const again = () => this.cells(ox - reach, ox + reach, oz - reach, oz + reach, (at, x, z) => {
      this.cost[at] = costOf(this.clearance(x, z));
    });
    this.rounds.push(round);
    again();
    return () => {
      this.rounds = this.rounds.filter((one) => one !== round);
      again();
    };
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
      if (this.clearance(...next) < -SLACK && this.clearance(...next) <= this.clearance(...at)) return at;
      at = next;
    }
    return at;
  }

  private cell(x: number, z: number) { return Math.round((z - this.z0) / CELL) * this.w + Math.round((x - this.x0) / CELL); }

  private point(at: number): Point { return [this.x0 + (at % this.w) * CELL, this.z0 + Math.floor(at / this.w) * CELL]; }

  free(x: number, z: number) {
    const [i, j] = [Math.round((x - this.x0) / CELL), Math.round((z - this.z0) / CELL)];
    return i >= 0 && j >= 0 && i < this.w && j < this.h && this.cost[j * this.w + i] > 0;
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
      if (!this.free(x, z) || this.cost[this.cell(x, z)] > ROOMY * 10) return false;
    }
    return true;
  }

  /** A smooth line of points from one place to another, or null if there is no way. */
  path(from: Point, to: Point): Point[] | null {
    const [start, goal] = [this.near(...from), this.near(...to)];
    if (start < 0 || goal < 0) return null;
    const { w } = this;
    const far = new Float32Array(this.cost.length).fill(Infinity);
    const back = new Int32Array(this.cost.length).fill(-1);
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
    const done = new Uint8Array(this.cost.length);
    far[start] = 0;
    push(ahead(start), start);
    while (heap.length) {
      const at = pop();
      if (at === goal) break;
      if (done[at]) continue;
      done[at] = 1;
      for (const [step, length] of steps) {
        const next = at + step;
        if (!this.cost[next]) continue;
        const d = far[at] + (length * this.cost[next]) / 10;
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
      for (let n = cells.length - 1; n > next; n -= Math.max(1, Math.floor((n - k) / 48))) {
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
