// The visitor's eyes: walks a path with the head turning ahead of the feet, or
// follows the keys. Angles in radians; yaw 0 looks towards -z.
const EYE = 1.6;
const smooth = (t) => { const k = Math.min(1, Math.max(0, t)); return k * k * (3 - 2 * k); };
const turn = (from, to) => Math.atan2(Math.sin(to - from), Math.cos(to - from));
const mix = (a, b, k) => a + turn(a, b) * k;

export const aim = ([x, z], [tx, ty, tz]) => ({
  yaw: Math.atan2(x - tx, z - tz),
  pitch: Math.atan2(ty - EYE, Math.hypot(tx - x, tz - z)),
});

export class Visitor {
  constructor(ground) {
    this.ground = ground;
    this.at = [0, 0];
    this.yaw = 0;
    this.pitch = 0;
    this.fov = 60;
    this.trip = null;
    this.speed = { yaw: 0, pitch: 0, fov: 0 };
    this.keys = new Set();
    this.still = matchMedia('(prefers-reduced-motion: reduce)');
  }

  stand(at, view) {
    this.at = [...at];
    Object.assign(this, view);
    this.trip = null;
    this.speed = { yaw: 0, pitch: 0, fov: 0 };
  }

  /** view: {yaw, pitch, fov} at the end; without it the visitor just walks there. */
  walk(to, view = {}) {
    if (this.still.matches && view.yaw !== undefined) { this.stand(to, view); return true; }
    const points = this.ground.path(this.at, to);
    if (!points) return false;
    const along = [0];
    for (let i = 1; i < points.length; i += 1) {
      along.push(along[i - 1] + Math.hypot(points[i][0] - points[i - 1][0], points[i][1] - points[i - 1][1]));
    }
    const length = along[along.length - 1];
    this.trip = {
      points, along, length, time: 0, duration: 0.9 + Math.sqrt(length) * 1.05,
      from: { yaw: this.yaw, pitch: this.pitch, fov: this.fov },
      to: { yaw: view.yaw, pitch: view.pitch ?? 0, fov: view.fov ?? 60 },
      // On a short step sideways the eyes stay on the machines.
      ahead: smooth((length - 2.5) / 4),
    };
    return true;
  }

  spot(distance) {
    const { points, along, length } = this.trip;
    const s = Math.min(length, Math.max(0, distance));
    let i = 1;
    while (i < along.length - 1 && along[i] < s) i += 1;
    const k = along[i] > along[i - 1] ? (s - along[i - 1]) / (along[i] - along[i - 1]) : 1;
    return [0, 1].map((n) => points[i - 1][n] + (points[i][n] - points[i - 1][n]) * k);
  }

  look(dx, dy) {
    if (this.trip) { this.trip.to = { yaw: undefined, pitch: 0, fov: 60 }; }
    this.yaw += dx;
    this.pitch = Math.min(1.2, Math.max(-1.1, this.pitch + dy));
  }

  /** Moves on by dt seconds. `ready` says whether a point's part has been loaded. */
  update(dt, ready) {
    if (this.keys.size) return this.steer(dt);
    const { trip } = this;
    if (!trip) return false;
    const share = smooth(Math.min(1, (trip.time + dt) / trip.duration));
    const done = share * trip.length;
    const next = this.spot(done);
    if (!ready(...next)) return false; // waits at the door
    trip.time += dt;
    this.at = next;
    // Where the head should point: the view left behind, then the way ahead, then
    // the view arrived at. A spring follows it, so no turn starts or stops at once.
    const { from, to, duration, time } = trip;
    const goal = { yaw: this.yaw, pitch: this.pitch, fov: this.fov };
    const [ax, az] = this.spot(done + 2);
    if (Math.hypot(ax - next[0], az - next[1]) > 0.4) trip.way = Math.atan2(next[0] - ax, next[1] - az);
    trip.way ??= this.yaw;
    if (to.yaw !== undefined) {
      const even = smooth(time / duration);
      const leave = smooth(time / Math.min(2.8, duration * 0.45));
      const settle = smooth(1 - (duration - time) / Math.min(3, duration * 0.5));
      const travel = mix(mix(from.yaw, trip.way, leave), to.yaw, settle);
      goal.yaw = mix(mix(from.yaw, to.yaw, even), travel, trip.ahead);
      const through = (a, b, c) => a + (b - a) * leave + (c - (a + (b - a) * leave)) * settle;
      for (const [key, middle] of [['pitch', 0], ['fov', 62]]) {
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
  follow(goal, dt) {
    const stiff = 6;
    const fade = Math.exp(-stiff * dt);
    for (const key of ['yaw', 'pitch', 'fov']) {
      const off = key === 'yaw' ? -turn(this.yaw, goal.yaw) : this[key] - goal[key];
      const pull = (this.speed[key] + stiff * off) * dt;
      this.speed[key] = (this.speed[key] - stiff * pull) * fade;
      this[key] += (off + pull) * fade - off;
    }
  }

  settled(to) {
    return Math.abs(turn(this.yaw, to.yaw)) + Math.abs(to.pitch - this.pitch) + Math.abs(to.fov - this.fov) / 60 < 0.003;
  }

  steer(dt) {
    this.trip = null;
    const { keys } = this;
    const go = (keys.has('w') ? 1 : 0) - (keys.has('s') ? 1 : 0);
    const side = (keys.has('d') ? 1 : 0) - (keys.has('a') ? 1 : 0);
    if (!go && !side) return false;
    const step = (keys.has('shift') ? 5 : 2.6) * dt / Math.hypot(go, side);
    const [s, c] = [Math.sin(this.yaw), Math.cos(this.yaw)];
    const [dx, dz] = [(-s * go + c * side) * step, (-c * go - s * side) * step];
    const [x, z] = this.at;
    // Along a wall one slides instead of stopping.
    for (const [nx, nz] of [[x + dx, z + dz], [x + dx, z], [x, z + dz]]) {
      if (this.ground.free(nx, nz)) { this.at = [nx, nz]; break; }
    }
    return true;
  }

  place(camera) {
    camera.position.set(this.at[0], EYE, this.at[1]);
    camera.rotation.set(this.pitch, this.yaw, 0, 'YXZ');
    // A tall narrow screen needs a taller view to keep the width,
    // but not one so tall that it bends.
    const half = Math.tan((this.fov * Math.PI) / 360);
    const taller = Math.max(half, Math.min((half * 1.3) / camera.aspect, 1.1));
    const fov = (2 * Math.atan(taller) * 180) / Math.PI;
    if (Math.abs(camera.fov - fov) > 1e-3) { camera.fov = fov; camera.updateProjectionMatrix(); }
  }
}
