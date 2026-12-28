// The visitor's eyes: walks a path with the head turning ahead of the feet, or
// goes where the keys push. Angles in radians; yaw 0 looks towards -z.
import type { PerspectiveCamera } from 'three';
import type { Ground } from './ground';

type Point = [number, number];
export interface View { yaw: number; pitch: number; fov: number }
interface Trip {
  points: Point[];
  along: number[];
  length: number;
  time: number;
  duration: number;
  from: View;
  /** Without a yaw the visitor only walks there and looks where they like. */
  to: { yaw?: number; pitch: number; fov: number };
  ahead: number;
  /** To a spot on the floor that the visitor pointed at. */
  own: boolean;
  way?: number;
}

export const EYE = 1.6;
/** How far the eyes come down to what stands on a table, for one who bends over it so far. */
const DOWN = { by: 0.42, over: 0.2 };
const PACE = { walk: 2.8, run: 5.6 };
const WALKING_FOV = 68;
const smooth = (t: number) => { const k = Math.min(1, Math.max(0, t)); return k * k * (3 - 2 * k); };
const turn = (from: number, to: number) => Math.atan2(Math.sin(to - from), Math.cos(to - from));
const mix = (a: number, b: number, k: number) => a + turn(a, b) * k;

export const aim = ([x, z]: Point, [tx, ty, tz]: [number, number, number]) => ({
  yaw: Math.atan2(x - tx, z - tz),
  pitch: Math.atan2(ty - EYE, Math.hypot(tx - x, tz - z)),
});

/** Half the height of the picture a metre away. A tall narrow screen needs a taller view to
 *  keep the width, but not one so tall that it bends. */
export function tallnessOf(fov: number, aspect: number) {
  const half = Math.tan((fov * Math.PI) / 360);
  return Math.max(half, Math.min((half * 1.3) / aspect, 1.1));
}

export class Visitor {
  at: Point = [0, 0];
  yaw = 0;
  pitch = 0;
  fov = 60;
  trip: Trip | null = null;
  /** Where the visitor's own keys or thumb push: ahead and to the right, 1 at most. */
  push = { ahead: 0, right: 0, run: false };
  /** Metres walked where the visitor chose to step, not those of a ride to a machine or a room. */
  walked = 0;
  private pace: Point = [0, 0];
  private speed: View = { yaw: 0, pitch: 0, fov: 0 };
  private still = window.matchMedia('(prefers-reduced-motion: reduce)');

  constructor(private ground: Ground) {}

  stand(at: Point, view: View) {
    this.at = [...at];
    Object.assign(this, view);
    this.trip = null;
    this.speed = { yaw: 0, pitch: 0, fov: 0 };
    this.pace = [0, 0];
  }

  get moving() { return this.trip !== null || this.strolling; }

  private get pushed() { return this.push.ahead !== 0 || this.push.right !== 0; }

  private get strolling() { return this.pushed || Math.hypot(...this.pace) > 0.01; }

  /** Whether the way there is a jump: no walk leads there, or the visitor wants no motion. */
  jumps(to: Point) { return this.still.matches || !this.ground.path(this.at, to); }

  /** view: {yaw, pitch, fov} at the end; without it the visitor just walks there. */
  walk(to: Point, view: Partial<View> = {}) {
    if (this.still.matches && view.yaw !== undefined) { this.stand(to, view as View); return true; }
    const points = this.ground.path(this.at, to);
    if (!points) return false;
    const along = [0];
    for (let i = 1; i < points.length; i += 1) {
      along.push(along[i - 1] + Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]));
    }
    const length = along[along.length - 1];
    this.pace = [0, 0];
    this.trip = {
      points, along, length, time: 0, duration: 0.9 + Math.sqrt(length) * 1.05,
      from: { yaw: this.yaw, pitch: this.pitch, fov: this.fov },
      to: { yaw: view.yaw, pitch: view.pitch ?? 0, fov: view.fov ?? 60 },
      // On a short step sideways the eyes stay on the machines.
      ahead: smooth((length - 2.5) / 4),
      own: view.yaw === undefined,
    };
    return true;
  }

  private spot({ points, along, length }: Trip, distance: number): Point {
    const s = Math.min(length, Math.max(0, distance));
    let i = 1;
    while (i < along.length - 1 && along[i] < s) i += 1;
    const k = along[i] > along[i - 1] ? (s - along[i - 1]) / (along[i] - along[i - 1]) : 1;
    const [a, b] = [points[i - 1], points[i]];
    return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k];
  }

  look(dx: number, dy: number) {
    if (this.trip) { this.trip.to = { yaw: undefined, pitch: 0, fov: 60 }; }
    this.yaw += dx;
    this.pitch = Math.min(1.35, Math.max(-1.35, this.pitch + dy));
  }

  /** Moves on by dt seconds. `ready` says whether a point's part has been loaded. */
  update(dt: number, ready: (x: number, z: number) => boolean) {
    if (this.pushed || (!this.trip && this.strolling)) return this.stroll(dt, ready);
    const { trip } = this;
    if (!trip) return false;
    const share = smooth(Math.min(1, (trip.time + dt) / trip.duration));
    const done = share * trip.length;
    const next = this.spot(trip, done);
    if (!ready(...next)) return false; // waits at the door
    trip.time += dt;
    if (trip.own) this.walked += Math.hypot(next[0] - this.at[0], next[1] - this.at[1]);
    this.at = next;
    // Where the head should point: the view left behind, then the way ahead, then
    // the view arrived at. A spring follows it, so no turn starts or stops at once.
    const { from, to, duration, time } = trip;
    const goal = { yaw: this.yaw, pitch: this.pitch, fov: this.fov };
    const [ax, az] = this.spot(trip, done + 2);
    if (Math.hypot(ax - next[0], az - next[1]) > 0.4) trip.way = Math.atan2(next[0] - ax, next[1] - az);
    trip.way ??= this.yaw;
    if (to.yaw !== undefined) {
      const even = smooth(time / duration);
      const leave = smooth(time / Math.min(2.8, duration * 0.45));
      const settle = smooth(1 - (duration - time) / Math.min(3, duration * 0.5));
      const travel = mix(mix(from.yaw, trip.way, leave), to.yaw, settle);
      goal.yaw = mix(mix(from.yaw, to.yaw, even), travel, trip.ahead);
      const through = (a: number, b: number, c: number) => a + (b - a) * leave + (c - (a + (b - a) * leave)) * settle;
      for (const [key, middle] of [['pitch', 0], ['fov', 62]] as const) {
        const direct = from[key] + (to[key] - from[key]) * even;
        goal[key] = direct + (through(from[key], middle, to[key]) - direct) * trip.ahead;
      }
    }
    this.follow(goal, dt);
    if (time >= duration && (to.yaw === undefined || this.settled(to))) {
      this.trip = null;
      this.speed = { yaw: 0, pitch: 0, fov: 0 };
    }
    return true;
  }

  /** A critically damped spring, stable at any frame time. */
  private follow(goal: View, dt: number) {
    const stiff = 6;
    const fade = Math.exp(-stiff * dt);
    for (const key of ['yaw', 'pitch', 'fov'] as const) {
      const off = key === 'yaw' ? -turn(this.yaw, goal.yaw) : this[key] - goal[key];
      const pull = (this.speed[key] + stiff * off) * dt;
      this.speed[key] = (this.speed[key] - stiff * pull) * fade;
      this[key] += (off + pull) * fade - off;
    }
  }

  private settled(to: Trip['to']) {
    return Math.abs(turn(this.yaw, to.yaw ?? this.yaw)) + Math.abs(to.pitch - this.pitch) + Math.abs(to.fov - this.fov) / 60 < 0.003;
  }

  private stroll(dt: number, ready: (x: number, z: number) => boolean) {
    this.trip = null;
    const { ahead, right, run } = this.push;
    const hard = Math.min(1, Math.hypot(ahead, right));
    const speed = (hard * (run ? PACE.run : PACE.walk)) / (Math.hypot(ahead, right) || 1);
    const [s, c] = [Math.sin(this.yaw), Math.cos(this.yaw)];
    const goal: Point = [(-s * ahead + c * right) * speed, (-c * ahead - s * right) * speed];
    // Up to speed in a couple of tenths, and to a stand a little sooner.
    const share = 1 - Math.exp(-(hard ? 9 : 13) * dt);
    const pace = this.pace.map((v, k) => v + (goal[k] - v) * share);
    if (!hard && Math.hypot(...pace) < 0.05) { this.pace = [0, 0]; return true; }
    const next = this.ground.slide(this.at, pace[0] * dt, pace[1] * dt);
    if (!ready(...next)) { this.pace = [0, 0]; return false; }
    // What a wall took away is gone from the pace too.
    this.walked += Math.hypot(next[0] - this.at[0], next[1] - this.at[1]);
    this.pace = [(next[0] - this.at[0]) / dt, (next[1] - this.at[1]) / dt];
    this.at = next;
    if (this.fov !== WALKING_FOV) {
      this.fov += (WALKING_FOV - this.fov) * share;
      if (Math.abs(this.fov - WALKING_FOV) < 0.05) this.fov = WALKING_FOV;
    }
    return true;
  }

  place(camera: PerspectiveCamera) {
    camera.position.set(this.at[0], EYE - DOWN.by * smooth(this.ground.over(...this.at) / DOWN.over), this.at[1]);
    camera.rotation.set(this.pitch, this.yaw, 0, 'YXZ');
    const fov = (2 * Math.atan(tallnessOf(this.fov, camera.aspect)) * 180) / Math.PI;
    if (Math.abs(camera.fov - fov) > 1e-3) { camera.fov = fov; camera.updateProjectionMatrix(); }
  }
}
