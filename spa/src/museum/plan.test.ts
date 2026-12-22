import { describe, expect, it } from 'vitest';
import { validateGalleryManifest } from '../data/galleryManifest';
import { renderedManifest } from '../data/lineupFixture';
import { storedLineup } from '../data/useManifest';
import type { Point3 } from '../scene/exhibitVariation';
import {
  AULA_FRONT,
  AULA_WIDTH,
  DESK,
  DOORWAY_OUTER,
  PARTITION_CORE,
  planMuseum,
  PLINTH,
  ROOM_WIDTH,
  roomAt,
  toLocal,
  type Museum,
  type MuseumEntry,
} from './plan';
import { aulaPose, roomPose, stopPose, walkGraph, walkRoute } from './walk';

const manifest = validateGalleryManifest(renderedManifest);
if (!manifest) throw new Error('rendered gallery manifest failed validation');
const lineup: MuseumEntry[] = storedLineup(manifest.entries).filter((vm) => vm.listed !== false);

const synthetic = (count: number): MuseumEntry[] => Array.from({ length: count }, (_, index) => ({
  id: `m${index}`,
  displayName: `Machine ${index}`,
  era_year: 1965 + (index * 7) % 60,
  order: index,
}));

const cases: Array<[string, MuseumEntry[]]> = [
  ['the listed lineup', lineup],
  ['one machine', synthetic(1)],
  ['37 machines', synthetic(37)],
  ['400 machines', synthetic(400)],
];

/** Does the floor point stand inside a desk, a plinth or a wall? */
function blocked(museum: Museum, point: Point3) {
  const [x, , z] = point;
  if (Math.abs(x) < AULA_WIDTH / 2 - 0.1) {
    if (z > AULA_FRONT || z < -museum.length) return 'outside the building';
    return museum.highlights.some(({ world }) =>
      Math.abs(x - world[0]) < PLINTH.width / 2 && Math.abs(z - world[2]) < PLINTH.depth / 2)
      ? 'inside a plinth' : null;
  }
  const room = museum.rooms.find((candidate) => {
    const local = toLocal(candidate, point);
    return Math.abs(local[0]) <= ROOM_WIDTH / 2 && local[2] <= 0.1 && local[2] >= -candidate.depth;
  });
  if (!room) return 'outside the building';
  const [across, , along] = toLocal(room, point);
  if (along > -0.1 && (Math.abs(across) < PARTITION_CORE || Math.abs(across) > DOORWAY_OUTER)) {
    return 'inside a wall';
  }
  return [...room.stations, ...room.free].some((slot) =>
    Math.abs(across - slot.local[0]) < DESK.depth / 2 + 0.15
    && Math.abs(along - slot.local[2]) < DESK.width / 2)
    ? 'inside a desk' : null;
}

describe.each(cases)('museum plan: %s', (_name, entries) => {
  const museum = planMuseum(entries, entries.slice(0, 40).map(({ id }) => id));

  it('gives every machine exactly one desk', () => {
    expect(museum.stations.map(({ key }) => key).sort()).toEqual(entries.map(({ id }) => id).sort());
  });

  it('visits the machines in chronological rooms', () => {
    const firstYears = museum.rooms.map((room) => room.stations[0].entry.era_year);
    expect(firstYears).toEqual([...firstYears].sort((a, b) => a - b));
  });

  it('keeps desks apart', () => {
    for (const room of museum.rooms) {
      room.stations.forEach((a, index) => room.stations.slice(index + 1).forEach((b) => {
        const apart = Math.abs(a.local[0] - b.local[0]) >= DESK.depth
          || Math.abs(a.local[2] - b.local[2]) >= DESK.width;
        expect(apart, `${a.key} overlaps ${b.key}`).toBe(true);
      }));
    }
  });

  it.each([16 / 9, 0.46])('lets a visitor stand in front of every machine (aspect %s)', (aspect) => {
    for (const station of museum.stops) {
      const { position, yaw } = stopPose(station, aspect);
      expect(blocked(museum, position), station.key).toBeNull();
      // Looking at the desk's front, and nothing nearer sits on that line.
      const facing: Point3 = [
        position[0] - Math.sin(yaw), 0, position[2] - Math.cos(yaw),
      ];
      const before = Math.hypot(position[0] - station.world[0], position[2] - station.world[2]);
      const after = Math.hypot(facing[0] - station.world[0], facing[2] - station.world[2]);
      expect(after).toBeLessThan(before);
      expect(roomAt(museum, position)?.index ?? null).toBe(station.roomIndex);
    }
  });

  it('walks between consecutive machines without crossing furniture or walls', () => {
    const graph = walkGraph(museum);
    const stops = [
      aulaPose(museum, 1.6).position,
      ...museum.rooms.map((room) => roomPose(room, 1.6).position),
      ...museum.stops.map((station) => stopPose(station, 1.6).position),
    ];
    stops.forEach((from, index) => {
      const to = stops[(index + 1) % stops.length];
      const route = walkRoute(museum, graph, from, to);
      route.slice(1).forEach((end, leg) => {
        const start = route[leg];
        for (let step = 0; step <= 40; step += 1) {
          const t = step / 40;
          const point: Point3 = [
            start[0] + (end[0] - start[0]) * t, 0, start[2] + (end[2] - start[2]) * t,
          ];
          expect(blocked(museum, point), `stop ${index} leg ${leg}`).toBeNull();
        }
      });
    });
  });
});
