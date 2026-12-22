// How a visitor moves in each hall. Every visit offers the same few calls:
//   stops   places in walking order: { kind: 'all' | 'era' | 'machine', ... }
//   go(i)   travel to a stop      drag(dx, dy)   wheel(dy)
//   update(dt, camera, aspect)    returns true while anything still moves
import { planMuseum } from './plan/plan.js';
import {
  aulaPose, pointAlong, roomPose, routeLength, smoothPath, stopPose, walkGraph, walkRoute, yawTowards,
} from './plan/walk.js';

const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const mix = (a, b, t) => a + (b - a) * t;
const smooth = (t) => t * t * (3 - 2 * t);
const ramp = (a, b, v) => smooth(clamp((v - a) / (b - a), 0, 1));
const turn = (from, to, t) => {
  const d = ((to - from + Math.PI) % (Math.PI * 2) + Math.PI * 2) % (Math.PI * 2) - Math.PI;
  return from + d * t;
};
const still = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

const NEAR = 0.06;
function apply(camera, { position, yaw, pitch, fov }) {
  camera.position.set(...position);
  camera.rotation.set(pitch, yaw, 0, 'YXZ');
  if (camera.fov !== fov || camera.near !== NEAR) {
    Object.assign(camera, { fov, near: NEAR });
    camera.updateProjectionMatrix();
  }
}

function stopList(layout, machines, all) {
  const stops = [{ kind: 'all', name: all }];
  let room = -1;
  machines.forEach((machine, order) => {
    if (machine.room !== null && machine.room !== room) {
      room = machine.room;
      stops.push({ kind: 'era', room, name: layout.museum.rooms[room].label });
    }
    stops.push({ kind: 'machine', order, room: machine.room, machine });
  });
  return stops;
}

/** A: walk through the building, down the aisles and through the doorways. */
export function museumVisit(layout) {
  const plan = planMuseum(layout.entries, layout.highlightIds);
  const graph = walkGraph(plan);
  const stops = stopList(layout, layout.museum.machines, 'Entrance hall');
  let at = 0;
  let aspect = 1.6;
  let pose = null;
  let walk = null;
  let look = { yaw: 0, pitch: 0 };
  const poseOf = (stop) => (stop.kind === 'all' ? aulaPose(plan, aspect)
    : stop.kind === 'era' ? roomPose(plan.rooms[stop.room], aspect)
      : stopPose(plan.stops[stop.order], aspect));
  return {
    stops,
    get at() { return at; },
    go(next) {
      at = next;
      const to = poseOf(stops[at]);
      if (!pose || still()) { pose = to; walk = null; look = { yaw: 0, pitch: 0 }; return; }
      const from = { ...pose, yaw: pose.yaw + look.yaw, pitch: pose.pitch + look.pitch };
      look = { yaw: 0, pitch: 0 };
      const path = smoothPath(walkRoute(plan, graph, from.position, to.position));
      const length = routeLength(path);
      walk = { from, to, path, length, time: 0, duration: clamp(0.8 + length * 0.16, 1, 5) };
    },
    drag(dx, dy) {
      if (walk) return;
      look.yaw = clamp(look.yaw + dx * 0.0032, -1.6, 1.6);
      look.pitch = clamp(look.pitch + dy * 0.0032, -0.5, 0.5);
    },
    update(dt, camera, ratio) {
      const resized = Math.abs(ratio - aspect) > 0.001;
      aspect = ratio;
      if (!pose || (resized && !walk)) pose = poseOf(stops[at]);
      if (walk) {
        walk.time += dt;
        const t = Math.min(1, walk.time / walk.duration);
        const eased = smooth(t);
        const gone = walk.length * eased;
        const floor = pointAlong(walk.path, gone);
        const ahead = pointAlong(walk.path, Math.min(walk.length, gone + 1.1));
        const heading = ramp(2.4, 5, walk.length) * ramp(0, 0.22, t) * (1 - ramp(0.62, 0.98, t));
        const facing = turn(walk.from.yaw, walk.to.yaw, eased);
        const moving = Math.hypot(ahead[0] - floor[0], ahead[2] - floor[2]) > 0.05;
        pose = {
          position: [floor[0], mix(walk.from.position[1], walk.to.position[1], eased), floor[2]],
          yaw: moving ? turn(facing, yawTowards(floor, ahead), heading) : facing,
          pitch: mix(walk.from.pitch, walk.to.pitch, eased) * (1 - heading * 0.7),
          fov: mix(walk.from.fov, walk.to.fov, eased),
        };
        if (t >= 1) { pose = walk.to; walk = null; }
      }
      apply(camera, { ...pose, yaw: pose.yaw + look.yaw, pitch: pose.pitch + look.pitch });
      return Boolean(walk);
    },
  };
}

/** B: one path up the tower. Scrolling glides along it; far jumps cross the void. */
export function spiralVisit(layout) {
  const { machines, eras, rise, end } = layout.spiral;
  const stops = stopList(layout, machines, 'The whole tower');
  const PATH = 7.55;
  let aspect = 1.6;
  let at = 0;
  let angle = machines[0].angle; // where on the ramp
  let target = angle;
  let onRamp = 0; // 0 looking across the tower from high up, 1 on the ramp
  let settled = 1; // 1 facing a machine, 0 looking along the ramp
  let flight = null;
  let sway = { yaw: 0, pitch: 0 };
  let drive = 0;
  const angleOf = (stop) => (stop.kind === 'machine' ? machines[stop.order].angle : eras[stop.room].angle + 0.1);
  const overview = () => ({
    position: [0.7, 8.4, 6.1], yaw: 0.06, pitch: -0.2, fov: aspect >= 1 ? 72 : 90,
  });
  const onPath = (a, facing, level) => {
    const back = aspect >= 1 ? PATH : PATH - 0.35;
    const position = [Math.sin(a) * back, a / (Math.PI * 2) * rise + 1.42, -Math.cos(a) * back];
    const outward = -a; // straight at the wall
    return {
      position,
      yaw: outward - (1 - facing) * 0.95,
      pitch: mix(-0.06, level, facing),
      fov: aspect >= 1 ? mix(62, 44, facing) : mix(76, 58, facing),
    };
  };
  const between = (a, b, t, arc = 0) => {
    // Cross the void on a curve that bends in towards the middle of the tower.
    const p = a.position.map((v, i) => mix(v, b.position[i], t));
    const pull = 1 - arc * Math.sin(Math.PI * t);
    return { position: [p[0] * pull, p[1], p[2] * pull], yaw: turn(a.yaw, b.yaw, t), pitch: mix(a.pitch, b.pitch, t), fov: mix(a.fov, b.fov, t) };
  };
  let pose = null;
  return {
    stops,
    get at() { return at; },
    go(next) {
      const stop = stops[next];
      at = next;
      drive = 0;
      sway = { yaw: 0, pitch: 0 };
      const to = stop.kind === 'all' ? null : angleOf(stop);
      const near = onRamp === 1 && to !== null && Math.abs(to - angle) < 1.1 && !flight;
      if (near) { target = to; return; }
      if (to === null && onRamp === 0 && !flight) return;
      const start = pose ?? overview();
      if (to !== null) { angle = to; target = to; }
      settled = 1;
      onRamp = to === null ? 0 : 1;
      if (still()) { pose = null; flight = null; return; }
      flight = { from: start, time: 0, duration: 2.6, arc: start.position[1] > 2 && to !== null ? 0.75 : 0.25 };
    },
    drag(dx, dy) {
      if (onRamp && !flight) { target = clamp(target - dx * 0.0022, machines[0].angle, end - 0.1); drive = 0.35; }
      else { sway.yaw = clamp(sway.yaw + dx * 0.003, -2.6, 2.6); sway.pitch = clamp(sway.pitch + dy * 0.003, -0.6, 0.8); }
    },
    wheel(dy) {
      if (flight) return true;
      if (!onRamp) { if (dy > 0) this.go(1); return true; }
      if (dy < 0 && target <= machines[0].angle + 0.01) { this.go(0); return true; }
      target = clamp(target + dy * 0.00135, machines[0].angle, end - 0.1);
      drive = 0.35;
      return true;
    },
    update(dt, camera, ratio) {
      aspect = ratio;
      let moving = false;
      if (onRamp && !flight) {
        // Let go of the wheel and the nearest machine draws you in.
        if (drive > 0) {
          drive -= dt;
          if (drive <= 0) {
            const nearest = machines.reduce((best, m, i) =>
              (Math.abs(m.angle - target) < Math.abs(machines[best].angle - target) ? i : best), 0);
            target = machines[nearest].angle;
            at = stops.findIndex((s) => s.kind === 'machine' && s.order === nearest);
          }
        }
        const gap = target - angle;
        angle += gap * (1 - Math.exp(-dt * 4.2));
        const wanted = 1 - ramp(0.05, 0.5, Math.abs(gap) + (drive > 0 ? 0.12 : 0));
        settled += (wanted - settled) * (1 - Math.exp(-dt * 3.6));
        moving = Math.abs(gap) > 0.0004 || drive > 0 || Math.abs(wanted - settled) > 0.002;
      }
      const home = onRamp ? onPath(angle, settled, stops[at].kind === 'era' && drive <= 0 ? 0 : -0.24) : overview();
      if (flight) {
        flight.time += dt;
        const t = Math.min(1, flight.time / flight.duration);
        pose = between(flight.from, home, smooth(t), flight.arc);
        if (t >= 1) flight = null;
        moving = true;
      } else pose = home;
      apply(camera, { ...pose, yaw: pose.yaw + sway.yaw, pitch: pose.pitch + sway.pitch });
      return moving;
    },
  };
}

/** C: stay outside and lean in: the whole house, one room, one machine. */
export function houseVisit(layout) {
  const plan = layout.house;
  const { machines, rooms, w, h, slab } = plan;
  const stops = stopList(layout, machines, 'The whole house');
  const total = h * 3 + slab * 2;
  let aspect = 1.6;
  let at = 0;
  let view = null;
  let from = null;
  let time = 1;
  let shift = { x: 0, y: 0 };
  // A long lens keeps the house a model; a tall screen needs a wider one to stay near it.
  const lens = () => (aspect >= 1 ? 24 : 38);
  const fit = (width, height) => {
    const v = Math.tan(lens() * Math.PI / 360);
    return Math.max(height / 2 / v, width / 2 / (v * aspect));
  };
  /** A view is the point looked at, the distance to it, and the height above it. */
  const viewOf = (stop) => {
    if (stop.kind === 'all') return { x: 0, y: total / 2 - (aspect >= 1 ? 0.5 : 0), z: -1.5, away: fit(aspect >= 1 ? 25.8 : 23.4, 22.6), up: 0.05, side: 0.1 };
    if (stop.kind === 'era') {
      const room = rooms[stop.room];
      return { x: room.x, y: room.y + h / 2 + 0.05, z: -1.4, away: fit(w + 0.3, h + 0.9) + 0.6, up: 0.1, side: 0 };
    }
    const [x, y, z] = stop.machine.pos;
    return { x: x + 0.02, y: y + 0.97, z: z + 0.05, away: fit(1.35, 1.0) + 0.25, up: 0.24, side: 0.04 };
  };
  return {
    stops,
    get at() { return at; },
    go(next) {
      at = next;
      shift = { x: 0, y: 0 };
      from = view;
      time = still() || !from ? 1 : 0;
      view = view ?? viewOf(stops[at]);
    },
    drag(dx, dy) {
      const reach = stops[at].kind === 'all' ? 0.55 : 0.3;
      shift.x = clamp(shift.x + dx * 0.0022, -reach, reach);
      shift.y = clamp(shift.y + dy * 0.0018, -0.12, 0.3);
    },
    update(dt, camera, ratio) {
      aspect = ratio;
      const to = viewOf(stops[at]);
      if (time < 1) {
        const far = Math.hypot(to.x - from.x, to.y - from.y);
        time = Math.min(1, time + dt / clamp(1.0 + far * 0.07, 1.1, 2.1));
        const t = smooth(time);
        view = {};
        for (const k of ['x', 'y', 'z', 'up', 'side']) view[k] = mix(from[k], to[k], t);
        // Zoom evenly to the eye, and pull back a little on a sideways trip.
        const lift = Math.sin(Math.PI * time) * Math.min(6, far * 0.42);
        view.away = Math.exp(mix(Math.log(from.away), Math.log(to.away), t)) + lift;
      } else view = to;
      const up = view.up + shift.y;
      const side = view.side - shift.x;
      const flat = Math.cos(up) * view.away;
      camera.position.set(
        view.x + Math.sin(side) * flat, view.y + Math.sin(up) * view.away, view.z + Math.cos(side) * flat,
      );
      camera.lookAt(view.x, view.y, view.z);
      const near = view.away * 0.2; // far away, a fixed one would make surfaces flicker
      if (camera.fov !== lens() || camera.near !== near) {
        Object.assign(camera, { fov: lens(), near });
        camera.updateProjectionMatrix();
      }
      return time < 1;
    },
  };
}
