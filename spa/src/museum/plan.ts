import { exhibitVariation, type ExhibitVariation, type Point3 } from '../scene/exhibitVariation';

// ============================================================================
//  MUSEUM — the building plan
//  ---------------------------------------------------------------------------
//  A long entrance hall ("aula") with one room per era on either side of it.
//  Every room opens straight onto the aula, so any era is one doorway away; the
//  years run up the left side and come back down the right. A few highlights
//  stand on plinths down the middle of the aula.
//
//  Inside a room every desk fronts onto an aisle. There are four lines of desks
//  (pine wall, the two sides of a centre island, plaster wall) and two aisles
//  between them, so no exhibit is ever behind another one. That is the property
//  the previous hall lacked, and plan.test.ts holds this one to it.
//
//  World frame: the aula runs from its front door at +z towards -z.
//  Room-local frame: z runs from the doorway wall (0) to the far wall (-depth),
//  and +x, on the right as you walk in, is the pine wall.
// ============================================================================

export const ROOM_WIDTH = 8.6;
export const ROOM_HEIGHT = 2.8;
export const DESK = { width: 1.4, depth: 0.78, height: 0.72, top: 0.035 } as const;
export const WALL_THICKNESS = 0.12;
export const AULA_WIDTH = 7.4;
/** Aula floor in front of the first pair of rooms. */
export const AULA_FRONT = 4.2;
export const ROOM_PITCH = ROOM_WIDTH + WALL_THICKNESS;
export const PLINTH = { width: 1.5, depth: 0.9, height: 0.72 } as const;
/** Half-width of the solid middle part of a room's doorway wall. */
export const PARTITION_CORE = 1.42;
/** Where the doorways on either side of it end. */
export const DOORWAY_OUTER = 3.3;
export const DOORWAY_HEIGHT = 2.25;

const DESK_PITCH = 1.5;
const END_CLEARANCE = 1.5;
const WALL_LINE_X = ROOM_WIDTH / 2 - DESK.depth / 2 - 0.05;
const ISLAND_LINE_X = DESK.depth / 2 + 0.02;
const AISLE_X = 2.12;
const PLINTH_OFFSET_X = 0.95;
const MAX_ISLAND_LENGTH = 5;
const MAX_PER_ROOM = roomCapacity(MAX_ISLAND_LENGTH);

type Line = 'pine' | 'islandRight' | 'islandLeft' | 'plaster';
export type Aisle = 'right' | 'left';

export interface MuseumEntry {
  id: string;
  displayName: string;
  era_year: number;
  order: number;
  bootVideo?: { mp4: string };
}

/** Anywhere a machine stands and a visitor can stop in front of it. */
export interface Stop {
  /** `<station>` at its desk, `aula:<station>` for the highlight on a plinth. */
  key: string;
  entry: MuseumEntry;
  /** null in the aula. */
  roomIndex: number | null;
  world: Point3;
  rotY: number;
  variation: ExhibitVariation;
}

export interface Station extends Stop {
  roomIndex: number;
  line: Line;
  aisle: Aisle;
  /** Desk centre on the floor, room-local and world. */
  local: Point3;
  localRotY: number;
}

/** A desk position the room has but the collection does not fill. */
export interface FreeSlot {
  local: Point3;
  localRotY: number;
  line: Line;
}

export interface Room {
  index: number;
  key: string;
  label: string;
  side: 'left' | 'right';
  depth: number;
  islandLength: number;
  origin: Point3;
  rotY: number;
  stations: Station[];
  free: FreeSlot[];
}

export interface Museum {
  rooms: Room[];
  /** Highlights in the aula, front to back. */
  highlights: Stop[];
  stations: Station[];
  /** The whole visit in walking order: the highlights, then room by room. */
  stops: Stop[];
  /** The aula runs from z = AULA_FRONT to z = -length. */
  length: number;
}

interface RoomDraft {
  key: string;
  label: string;
  entries: MuseumEntry[];
  islandLength: number;
  depth: number;
}

function roomCapacity(islandLength: number) {
  return islandLength * 2 + (islandLength + 1) * 2;
}

function islandLengthFor(count: number) {
  let length = 2;
  while (roomCapacity(length) < count && length < MAX_ISLAND_LENGTH) length += 1;
  return length;
}

/** Where to cut a crowded decade: even parts, moved to the nearest New Year so
 *  two rooms never claim the same year, unless that would overfill a room. */
function splitByYear(group: readonly MuseumEntry[], parts: number): number[] {
  const cuts = [0];
  for (let part = 1; part < parts; part += 1) {
    const start = cuts[part - 1];
    const ideal = Math.round(group.length * part / parts);
    const fits = (cut: number) => cut > start
      && cut - start <= MAX_PER_ROOM
      && group.length - cut <= (parts - part) * MAX_PER_ROOM;
    const newYears = group.flatMap((entry, index) =>
      index > 0 && group[index - 1].era_year !== entry.era_year && fits(index) ? [index] : []);
    cuts.push(newYears.sort((a, b) => Math.abs(a - ideal) - Math.abs(b - ideal))[0] ?? ideal);
  }
  return [...cuts, group.length];
}

/** One room per decade; a crowded decade gets several. */
function draftRooms(entries: readonly MuseumEntry[]): RoomDraft[] {
  const sorted = [...entries].sort((a, b) =>
    a.era_year - b.era_year || a.order - b.order || a.id.localeCompare(b.id));
  const decades = new Map<number, MuseumEntry[]>();
  for (const entry of sorted) {
    const decade = Math.max(1970, Math.floor(entry.era_year / 10) * 10);
    decades.set(decade, [...(decades.get(decade) ?? []), entry]);
  }
  return [...decades].flatMap(([decade, group]) => {
    const parts = Math.ceil(group.length / MAX_PER_ROOM);
    const cuts = splitByYear(group, parts);
    const early = decade === 1970 && (group[0]?.era_year ?? decade) < 1970;
    return Array.from({ length: parts }, (_, part) => {
      const chunk = group.slice(cuts[part], cuts[part + 1]);
      const islandLength = islandLengthFor(chunk.length);
      const first = chunk[0]?.era_year ?? decade;
      const last = chunk[chunk.length - 1]?.era_year ?? decade;
      return {
        key: parts > 1 ? `${decade}-${part + 1}` : String(decade),
        label: parts > 1
          ? first === last ? String(first) : `${first}–${last}`
          : early ? '1960s–70s' : `${decade}s`,
        entries: chunk,
        islandLength,
        depth: islandLength * DESK_PITCH + END_CLEARANCE * 2,
      };
    });
  });
}

interface Slot {
  line: Line;
  aisle: Aisle;
  local: Point3;
  localRotY: number;
}

/** Desk positions in walking order: up one side of an aisle, back the other. */
function slotsFor(islandLength: number, depth: number): Slot[] {
  const along = (count: number) => Array.from(
    { length: count },
    (_, index) => -(depth / 2) + (count - 1) * DESK_PITCH / 2 - index * DESK_PITCH,
  );
  const wall = along(islandLength + 1);
  const island = along(islandLength);
  const line = (name: Line, aisle: Aisle, x: number, rotY: number, zs: number[]): Slot[] =>
    zs.map((z) => ({ line: name, aisle, local: [x, 0, z], localRotY: rotY }));
  return [
    ...line('pine', 'right', WALL_LINE_X, -Math.PI / 2, wall),
    ...line('islandRight', 'right', ISLAND_LINE_X, Math.PI / 2, [...island].reverse()),
    ...line('islandLeft', 'left', -ISLAND_LINE_X, -Math.PI / 2, island),
    ...line('plaster', 'left', -WALL_LINE_X, Math.PI / 2, [...wall].reverse()),
  ];
}

/** cos/sin of the quarter turns rooms are placed at, exact. */
function turn(rotY: number): [number, number] {
  return [Math.round(Math.cos(rotY)), Math.round(Math.sin(rotY))];
}

export function toWorld(
  room: Pick<Room, 'origin' | 'rotY'>,
  [x, y, z]: Point3,
): Point3 {
  const [cos, sin] = turn(room.rotY);
  return [
    room.origin[0] + x * cos + z * sin,
    room.origin[1] + y,
    room.origin[2] - x * sin + z * cos,
  ];
}

export function toLocal(
  room: Pick<Room, 'origin' | 'rotY'>,
  point: Point3,
): Point3 {
  const [cos, sin] = turn(room.rotY);
  const x = point[0] - room.origin[0];
  const z = point[2] - room.origin[2];
  return [x * cos - z * sin, point[1] - room.origin[1], x * sin + z * cos];
}

function placeRoom(draft: RoomDraft, index: number, perSide: number, count: number): Room {
  const left = index < perSide;
  // Up the left side, back down the right: the last room faces the first.
  const bay = left ? index : count - 1 - index;
  return {
    index,
    key: draft.key,
    label: draft.label,
    side: left ? 'left' : 'right',
    depth: draft.depth,
    islandLength: draft.islandLength,
    origin: [(left ? -1 : 1) * AULA_WIDTH / 2, 0, -(bay + 0.5) * ROOM_PITCH],
    rotY: (left ? 1 : -1) * Math.PI / 2,
    stations: [],
    free: [],
  };
}

function furnishRoom(room: Room, entries: readonly MuseumEntry[]) {
  slotsFor(room.islandLength, room.depth).forEach((slot, index) => {
    const entry = entries[index];
    if (!entry) {
      room.free.push({ local: slot.local, localRotY: slot.localRotY, line: slot.line });
      return;
    }
    room.stations.push({
      ...slot,
      key: entry.id,
      entry,
      roomIndex: room.index,
      world: toWorld(room, slot.local),
      rotY: slot.localRotY + room.rotY,
      variation: exhibitVariation(entry.id),
    });
  });
}

function placeHighlights(entries: readonly MuseumEntry[], length: number): Stop[] {
  const spacing = length / Math.max(1, entries.length);
  return entries.map((entry, index) => ({
    key: `aula:${entry.id}`,
    entry,
    roomIndex: null,
    // Staggered, so from the front door each one shows past the one before it.
    world: [
      (index % 2 === 0 ? -1 : 1) * PLINTH_OFFSET_X,
      0,
      -(index + 0.5) * spacing,
    ],
    rotY: 0,
    variation: exhibitVariation(`aula:${entry.id}`),
  }));
}

export function planMuseum(
  entries: readonly MuseumEntry[],
  highlightIds: readonly string[] = [],
): Museum {
  const drafts = draftRooms(entries);
  const perSide = Math.ceil(drafts.length / 2);
  const length = Math.max(1, perSide) * ROOM_PITCH;
  const rooms = drafts.map((draft, index) => {
    const room = placeRoom(draft, index, perSide, drafts.length);
    furnishRoom(room, draft.entries);
    return room;
  });
  const highlighted = highlightIds.flatMap((id) => entries.filter((entry) => entry.id === id));
  // One plinth for every half-room of aula, at most: they need room to walk round.
  const highlights = placeHighlights(highlighted.slice(0, Math.floor(length / 4)), length);
  const stations = rooms.flatMap((room) => room.stations);
  return { rooms, highlights, stations, stops: [...highlights, ...stations], length };
}

export function aisleX(aisle: Aisle) {
  return aisle === 'right' ? AISLE_X : -AISLE_X;
}

/** The room a world point is in, or null in the aula. */
export function roomAt(museum: Museum, point: Point3): Room | null {
  return museum.rooms.find((room) => {
    const [x, , z] = toLocal(room, point);
    return Math.abs(x) <= ROOM_WIDTH / 2 && z <= 0 && z >= -room.depth;
  }) ?? null;
}
