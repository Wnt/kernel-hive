import { create } from 'zustand';
import type { Museum, Room, Stop } from './plan';
import { aulaPose, roomPose, stopPose, type Pose } from './walk';

// ============================================================================
//  MUSEUM — the guided visit
//  ---------------------------------------------------------------------------
//  The visitor is always AT a place: the front of the aula, the doorway of a
//  room, or in front of one machine. A place is a short string, which is also
//  what the address bar carries (?at=c64), so reload and Back land on the spot.
//  The itinerary puts every place in one walking order for Next and Previous.
// ============================================================================

export const AULA = 'aula';

type Place =
  | { kind: 'aula' }
  | { kind: 'room'; room: Room }
  | { kind: 'stop'; stop: Stop };

export const roomPlace = (room: Pick<Room, 'key'>) => `room:${room.key}`;

export function itinerary(museum: Museum): string[] {
  return [
    AULA,
    ...museum.highlights.map((stop) => stop.key),
    ...museum.rooms.flatMap((room) => [
      roomPlace(room),
      ...room.stations.map((station) => station.key),
    ]),
  ];
}

export function resolvePlace(museum: Museum, at: string): Place {
  const room = museum.rooms.find((candidate) => roomPlace(candidate) === at);
  if (room) return { kind: 'room', room };
  const stop = museum.stops.find(({ key }) => key === at);
  return stop ? { kind: 'stop', stop } : { kind: 'aula' };
}

export function placeRoom(museum: Museum, at: string): Room | null {
  const place = resolvePlace(museum, at);
  if (place.kind === 'room') return place.room;
  if (place.kind === 'stop' && place.stop.roomIndex !== null) {
    return museum.rooms[place.stop.roomIndex];
  }
  return null;
}

export function placePose(museum: Museum, at: string, aspect: number): Pose {
  const place = resolvePlace(museum, at);
  if (place.kind === 'room') return roomPose(place.room, aspect);
  if (place.kind === 'stop') return stopPose(place.stop, aspect);
  return aulaPose(museum, aspect);
}

export function neighbour(route: readonly string[], at: string, by: 1 | -1): string {
  const index = Math.max(0, route.indexOf(at));
  return route[(index + by + route.length) % route.length];
}

interface Visit {
  at: string;
  /** False while walking; screens only go live once the visitor has stopped. */
  arrived: boolean;
  /** The view is blinked shut for a jump across the building. */
  veiled: boolean;
  goTo: (at: string) => void;
}

export const useVisit = create<Visit>((set, get) => ({
  at: AULA,
  arrived: false,
  veiled: false,
  goTo: (at) => {
    if (get().at !== at) set({ at, arrived: false });
  },
}));
