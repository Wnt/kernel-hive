import type { Point3 } from '../scene/exhibitVariation';
import {
  aisleX,
  AULA_FRONT,
  roomAt,
  toLocal,
  toWorld,
  type Aisle,
  type Museum,
  type Room,
  type Stop,
} from './plan';

// ============================================================================
//  MUSEUM — where the visitor stands, and how they get there
//  ---------------------------------------------------------------------------
//  Pure geometry. A pose is an eye point plus a yaw/pitch; a route is the list
//  of floor points a person would walk, always down the aisles and through the
//  doorways, never through a desk.
// ============================================================================

export interface Pose {
  position: Point3;
  /** 0 looks down -z; positive turns left (three's convention). */
  yaw: number;
  pitch: number;
  fov: number;
}

const STAND_EYE = 1.4;
const STAND_LOOK = 0.93;
const STATION_FOV = 40;
const ROOM_EYE = 1.6;
const DOOR_INSET = 0.7;

export function yawTowards(from: Point3, to: Point3) {
  return Math.atan2(from[0] - to[0], from[2] - to[2]);
}

/** Standing in front of a machine. A narrow (phone) viewport steps back. */
export function stopPose(stop: Stop, aspect: number): Pose {
  const distance = Math.min(2.05, Math.max(1.42, 1.02 / Math.max(aspect, 0.4)));
  const position: Point3 = [
    stop.world[0] + Math.sin(stop.rotY) * distance,
    STAND_EYE,
    stop.world[2] + Math.cos(stop.rotY) * distance,
  ];
  return {
    position,
    yaw: yawTowards(position, stop.world),
    pitch: Math.atan2(STAND_LOOK - STAND_EYE, distance),
    fov: aspect >= 1 ? STATION_FOV : 48,
  };
}

/** In the doorway, taking in the whole room: pine on one side, island ahead. */
export function roomPose(room: Room, aspect: number): Pose {
  const position = toWorld(room, [aisleX('right') - 0.1, ROOM_EYE, -0.35]);
  const target = toWorld(room, [aspect >= 1 ? 0.75 : 1.5, 1.12, -room.depth]);
  return {
    position,
    yaw: yawTowards(position, target),
    pitch: -0.1,
    fov: aspect >= 1 ? 54 : 66,
  };
}

/** Just inside the front door, looking down the aula. */
export function aulaPose(museum: Museum, aspect: number): Pose {
  const position: Point3 = [1.5, ROOM_EYE, AULA_FRONT - 0.7];
  return {
    position,
    yaw: yawTowards(position, [-0.6, 0, -museum.length]),
    pitch: -0.05,
    fov: aspect >= 1 ? 54 : 66,
  };
}

interface Node {
  point: Point3;
  links: Map<number, number>;
}

function distance(a: Point3, b: Point3) {
  return Math.hypot(a[0] - b[0], a[2] - b[2]);
}

const SIDES: readonly Aisle[] = ['right', 'left'];
const AULA_LANE_X = 2.55;
const AULA_STAND = 1.42;

/** Doorways, aisle ends and aula lanes, linked the way the building is. */
export function walkGraph(museum: Museum) {
  const nodes: Node[] = [];
  const add = (point: Point3) => nodes.push({ point, links: new Map() }) - 1;
  const link = (a: number, b: number) => {
    const length = distance(nodes[a].point, nodes[b].point);
    nodes[a].links.set(b, length);
    nodes[b].links.set(a, length);
  };
  const lanes: Record<Aisle, number[]> = { right: [], left: [] };
  const rooms = museum.rooms.map((room) => {
    const at = (aisle: Aisle, z: number) => add(toWorld(room, [aisleX(aisle), 0, z]));
    const entry = { right: at('right', -DOOR_INSET), left: at('left', -DOOR_INSET) };
    const far = {
      right: at('right', DOOR_INSET - room.depth),
      left: at('left', DOOR_INSET - room.depth),
    };
    link(entry.right, entry.left);
    link(far.right, far.left);
    SIDES.forEach((aisle) => {
      link(entry[aisle], far[aisle]);
      const outside = toWorld(room, [aisleX(aisle), 0, 0]);
      const door = add([(room.side === 'left' ? -1 : 1) * AULA_LANE_X, 0, outside[2]]);
      link(entry[aisle], door);
      lanes[room.side].push(door);
    });
    return { entry, far };
  });
  // The lanes run either side of the plinths and meet in front of each one.
  const crossings = [
    AULA_FRONT - 1,
    ...museum.highlights.map((stop) => stop.world[2] + AULA_STAND),
    0.8 - museum.length,
  ];
  for (const z of crossings) {
    const [right, left] = [add([AULA_LANE_X, 0, z]), add([-AULA_LANE_X, 0, z])];
    link(right, left);
    lanes.right.push(right);
    lanes.left.push(left);
  }
  SIDES.forEach((side) => {
    lanes[side].sort((a, b) => nodes[b].point[2] - nodes[a].point[2]);
    lanes[side].slice(1).forEach((node, index) => link(lanes[side][index], node));
  });
  return { nodes, rooms, lanes };
}

type Graph = ReturnType<typeof walkGraph>;

/** The graph nodes a visitor standing at `point` can walk straight to. */
function reachable(museum: Museum, graph: Graph, point: Point3): number[] {
  const room = roomAt(museum, point);
  if (room) {
    const aisle = toLocal(room, point)[0] >= 0 ? 'right' : 'left';
    return [graph.rooms[room.index].entry[aisle], graph.rooms[room.index].far[aisle]];
  }
  const near = (side: Aisle) => [...graph.lanes[side]].sort((a, b) =>
    Math.abs(graph.nodes[a].point[2] - point[2]) - Math.abs(graph.nodes[b].point[2] - point[2]))[0];
  return [near('right'), near('left')];
}

/** Floor points from one standing place to another, both included. */
export function walkRoute(museum: Museum, graph: Graph, from: Point3, to: Point3): Point3[] {
  const { nodes } = graph;
  const starts = reachable(museum, graph, from);
  const goals = reachable(museum, graph, to);
  const room = roomAt(museum, from);
  if (room && room === roomAt(museum, to) && starts[0] === goals[0]) return [from, to];

  const cost = nodes.map(() => Infinity);
  const previous = nodes.map(() => -1);
  const open = new Set(nodes.keys());
  for (const start of starts) cost[start] = distance(from, nodes[start].point);
  while (open.size) {
    const current = [...open].reduce((best, node) => (cost[node] < cost[best] ? node : best));
    open.delete(current);
    if (cost[current] === Infinity) break;
    for (const [next, length] of nodes[current].links) {
      if (cost[current] + length < cost[next]) {
        cost[next] = cost[current] + length;
        previous[next] = current;
      }
    }
  }
  const total = (node: number) => cost[node] + distance(nodes[node].point, to);
  let node = total(goals[0]) <= total(goals[1]) ? goals[0] : goals[1];
  const points: Point3[] = [to];
  while (node !== -1) {
    points.unshift(nodes[node].point);
    node = previous[node];
  }
  points.unshift(from);
  return points;
}

export function routeLength(points: readonly Point3[]) {
  return points.slice(1).reduce((sum, point, index) => sum + distance(points[index], point), 0);
}

const CORNER = 0.75;

/** The route with its corners rounded off, as closely spaced floor points. */
export function smoothPath(points: readonly Point3[]): Point3[] {
  const path: Point3[] = [points[0]];
  const mix = (a: Point3, b: Point3, t: number): Point3 => [
    a[0] + (b[0] - a[0]) * t, 0, a[2] + (b[2] - a[2]) * t,
  ];
  for (let index = 1; index < points.length - 1; index += 1) {
    const [before, corner, after] = [points[index - 1], points[index], points[index + 1]];
    const [inLength, outLength] = [distance(before, corner), distance(corner, after)];
    if (inLength < 0.01 || outLength < 0.01) continue;
    const cut = Math.min(CORNER, inLength / 2, outLength / 2);
    const enter = mix(corner, before, cut / inLength);
    const leave = mix(corner, after, cut / outLength);
    for (let step = 0; step <= 8; step += 1) {
      const t = step / 8;
      path.push(mix(mix(enter, corner, t), mix(corner, leave, t), t));
    }
  }
  path.push(points[points.length - 1]);
  return path;
}

export function pointAlong(path: readonly Point3[], travelled: number): Point3 {
  let left = Math.max(0, travelled);
  for (let index = 1; index < path.length; index += 1) {
    const [a, b] = [path[index - 1], path[index]];
    const length = distance(a, b);
    if (left <= length && length > 0) {
      const t = left / length;
      return [a[0] + (b[0] - a[0]) * t, 0, a[2] + (b[2] - a[2]) * t];
    }
    left -= length;
  }
  return path[path.length - 1];
}
