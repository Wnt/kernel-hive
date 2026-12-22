import { Suspense, useCallback, useMemo, useRef, useState } from 'react';
import { useFrame, useThree } from '@react-three/fiber';
import type { Point3 } from '../scene/exhibitVariation';
import { AulaDecor, RoomDecor } from './Decor';
import Exhibit from './Exhibit';
import { Plinths, RoomFurniture } from './Furniture';
import Lighting from './Lighting';
import { roomAt, toWorld, type Museum, type Room } from './plan';
import { AulaShell, RoomShell } from './Shell';
import { placeRoom } from './visit';

// Which parts of the building exist right now. The walls and furniture of every
// room are light and stay up while they can be seen; the machines are not, so
// they arrive nearest room first and leave again once the visitor is far away.

/** Rooms' worth of machines kept at once. */
const MACHINE_ROOMS = 3;
const AULA_SIGHT = 7.5;

interface Sight {
  /** Rooms whose shell is drawn. */
  shells: string;
  /** Rooms that should have their machines, nearest first. */
  machines: string;
  light: string;
}

function visibleFrom(museum: Museum, eye: Point3, bound: Room | null) {
  const inside = roomAt(museum, eye);
  const across = (room: Room) => museum.rooms.filter((other) =>
    other !== room && Math.abs(other.origin[2] - room.origin[2]) < 0.01);
  const near = museum.rooms
    .map((room) => ({ room, away: Math.abs(room.origin[2] - eye[2]) }))
    .sort((a, b) => a.away - b.away || a.room.index - b.room.index);
  const shells = inside && inside === bound
    ? [inside, ...near.filter(({ away, room }) => away < 12 && room.side !== inside.side)
      .map(({ room }) => room)]
    : museum.rooms;
  const wanted = [
    ...(bound ? [bound] : []),
    ...(inside ? [inside] : []),
    ...(bound ? across(bound) : near.filter(({ away }) => away < AULA_SIGHT).map(({ room }) => room)),
  ];
  const machines = [...new Set(wanted)].slice(0, MACHINE_ROOMS);
  const lit = inside ?? null;
  const centre: Point3 = lit
    ? toWorld(lit, [0, 0, -lit.depth / 2])
    : [0, 0, Math.round(eye[2] / 4) * 4 - 3];
  return { shells, machines, centre };
}

export default function Building({
  museum,
  at,
  onSelect,
}: {
  museum: Museum;
  at: string;
  onSelect: (key: string) => void;
}) {
  const gl = useThree((state) => state.gl);
  const bound = placeRoom(museum, at);
  const [sight, setSight] = useState<Sight>({ shells: '', machines: '', light: '0,0,0' });
  const [redraw, setRedraw] = useState(0);
  const shown = useRef(sight);

  useFrame(({ camera }) => {
    const eye: Point3 = [camera.position.x, camera.position.y, camera.position.z];
    const { shells, machines, centre } = visibleFrom(museum, eye, bound);
    const next: Sight = {
      shells: shells.map(({ index }) => index).sort((a, b) => a - b).join(),
      machines: machines.map(({ index }) => index).join(),
      light: centre.join(),
    };
    const before = shown.current;
    if (next.shells === before.shells && next.machines === before.machines
      && next.light === before.light) return;
    shown.current = next;
    setSight(next);
  });

  const parse = (list: string) => new Set(list ? list.split(',').map(Number) : []);
  const shells = useMemo(() => parse(sight.shells), [sight.shells]);
  const machines = useMemo(() => parse(sight.machines), [sight.machines]);
  const centre = useMemo(() => sight.light.split(',').map(Number) as Point3, [sight.light]);

  const settled = useCallback(() => setRedraw((count) => count + 1), []);
  const hover = useCallback((key: string | null) => {
    gl.domElement.style.cursor = key ? 'pointer' : '';
  }, [gl]);

  return (
    <>
      <Lighting centre={centre} redraw={redraw} />
      <Suspense fallback={null}>
        <AulaShell museum={museum} />
        <Plinths stops={museum.highlights} />
      </Suspense>
      <Suspense fallback={null}>
        <AulaDecor museum={museum} />
      </Suspense>
      {museum.highlights.map((stop) => (
        <Exhibit
          key={stop.key}
          stop={stop}
          position={stop.world}
          rotY={stop.rotY}
          loaded
          onSettled={settled}
          onSelect={onSelect}
          onHover={hover}
        />
      ))}
      {museum.rooms.map((room) => (
        <group
          key={room.key}
          position={room.origin}
          rotation={[0, room.rotY, 0]}
          visible={shells.has(room.index)}
        >
          <Suspense fallback={null}>
            <RoomShell room={room} />
            <RoomFurniture room={room} />
          </Suspense>
          {shells.has(room.index) && (
            <Suspense fallback={null}>
              <RoomDecor room={room} />
            </Suspense>
          )}
          {machines.has(room.index) && room.stations.map((station) => (
            <Exhibit
              key={station.key}
              stop={station}
              position={station.local}
              rotY={station.localRotY}
              loaded
              onSettled={settled}
              onSelect={onSelect}
              onHover={hover}
            />
          ))}
        </group>
      ))}
    </>
  );
}
