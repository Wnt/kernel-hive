import { useCallback, useMemo } from 'react';
import { useTexture } from '@react-three/drei';
import type { Point3 } from '../scene/exhibitVariation';
import { Instances, type Placement } from './instancing';
import {
  AULA_FRONT,
  AULA_WIDTH,
  DOORWAY_HEIGHT,
  DOORWAY_OUTER,
  PARTITION_CORE,
  PLINTH,
  ROOM_HEIGHT,
  ROOM_PITCH,
  ROOM_WIDTH,
  WALL_THICKNESS,
  type Museum,
  type Room,
} from './plan';
import {
  CEILING_MODULE,
  ceilingTexture,
  floorShade,
  outsideTexture,
  usePainted,
  useTiled,
  wallShadeTexture,
} from './surfaces';

const TEXTURES = '/assets/textures/room';
const HALF_TURN = Math.PI;
const QUARTER = Math.PI / 2;

type FloorKind = 'carpet' | 'tile';

function Floor({
  kind,
  width,
  depth,
  position,
  furniture,
}: {
  kind: FloorKind;
  width: number;
  depth: number;
  position: Point3;
  furniture: Parameters<typeof floorShade>[2];
}) {
  const [albedo, rough] = useTexture([
    `${TEXTURES}/${kind}-albedo.jpg`,
    `${TEXTURES}/${kind}-roughness.jpg`,
  ]);
  const metres = kind === 'carpet' ? 1.6 : 1.5;
  const map = useTiled(albedo, [width, depth], metres, true);
  const roughnessMap = useTiled(rough, [width, depth], metres);
  const paint = useCallback(
    () => floorShade(width, depth, furniture),
    [depth, furniture, width],
  );
  const shade = usePainted(paint);
  return (
    <group position={position}>
      <mesh rotation={[-QUARTER, 0, 0]} receiveShadow>
        <planeGeometry args={[width, depth]} />
        <meshStandardMaterial
          color={kind === 'carpet' ? '#46525f' : '#a8a7a3'}
          map={map}
          roughness={kind === 'carpet' ? 1 : 0.62}
          roughnessMap={roughnessMap}
          envMapIntensity={kind === 'carpet' ? 0.8 : 1}
        />
      </mesh>
      <mesh rotation={[-QUARTER, 0, 0]} position={[0, 0.003, 0]} renderOrder={1}>
        <planeGeometry args={[width, depth]} />
        <meshBasicMaterial map={shade} transparent depthWrite={false} toneMapped={false} />
      </mesh>
    </group>
  );
}

function Ceiling({ width, depth, position }: { width: number; depth: number; position: Point3 }) {
  const painted = usePainted(ceilingTexture);
  const map = useTiled(painted, [width, depth], CEILING_MODULE, true);
  const troffers = useMemo<Placement[]>(() => {
    const placements: Placement[] = [];
    // The texture repeats from the plane's corner, so the lamps do too.
    for (let x = CEILING_MODULE / 2; x < width - 0.4; x += CEILING_MODULE) {
      for (let z = CEILING_MODULE / 2; z < depth - 0.4; z += CEILING_MODULE) {
        placements.push({ position: [x - width / 2, -0.004, depth / 2 - z] });
      }
    }
    return placements;
  }, [depth, width]);
  return (
    <group position={position}>
      <mesh rotation={[QUARTER, 0, 0]}>
        <planeGeometry args={[width, depth]} />
        <meshBasicMaterial map={map} color="#d4d6da" />
      </mesh>
      <Instances placements={troffers} shadows={false}>
        <boxGeometry args={[1.24, 0.02, 0.62]} />
        <meshStandardMaterial color="#e3e4e2" roughness={0.6} />
      </Instances>
      <Instances
        placements={troffers.map(({ position: [x, , z] }) => ({ position: [x, -0.016, z] }))}
        shadows={false}
      >
        <boxGeometry args={[1.16, 0.006, 0.54]} />
        <meshBasicMaterial color={[3.4, 3.35, 3.2]} />
      </Instances>
    </group>
  );
}

type WallFinish = 'pine' | 'plaster';

/** One flat piece of wall, facing the group's +z. */
function WallPanel({
  finish,
  width,
  height = ROOM_HEIGHT,
  position,
  rotY = 0,
  color,
}: {
  finish: WallFinish;
  width: number;
  height?: number;
  /** Centre of the panel's foot. */
  position: Point3;
  rotY?: number;
  color?: string;
}) {
  const [albedo, rough, normal] = useTexture([
    `${TEXTURES}/${finish}-albedo.jpg`,
    `${TEXTURES}/${finish}-roughness.jpg`,
    `${TEXTURES}/pine-normal.jpg`,
  ]);
  const metres = finish === 'pine' ? 1.15 : 1.8;
  const map = useTiled(albedo, [width, height], metres, true);
  const roughnessMap = useTiled(rough, [width, height], metres);
  const normalMap = useTiled(normal, [width, height], metres);
  const shade = usePainted(wallShadeTexture);
  const full = height === ROOM_HEIGHT;
  return (
    <group position={position} rotation={[0, rotY, 0]}>
      <mesh position={[0, height / 2, 0]} receiveShadow>
        <planeGeometry args={[width, height]} />
        <meshStandardMaterial
          color={color ?? (finish === 'pine' ? '#d08a43' : '#efece6')}
          map={map}
          roughness={finish === 'pine' ? 0.78 : 1}
          roughnessMap={roughnessMap}
          normalMap={finish === 'pine' ? normalMap : null}
          normalScale={[0.5, 0.5]}
        />
      </mesh>
      {full && (
        <mesh position={[0, height / 2, 0.004]} renderOrder={1}>
          <planeGeometry args={[width, height]} />
          <meshBasicMaterial map={shade} transparent depthWrite={false} toneMapped={false} />
        </mesh>
      )}
      <mesh position={[0, 0.045, 0.008]} visible={position[1] === 0}>
        <boxGeometry args={[width, 0.09, 0.016]} />
        <meshStandardMaterial
          color={finish === 'pine' ? '#8a5a2c' : '#d9d5cc'}
          roughness={0.7}
        />
      </mesh>
    </group>
  );
}

function Window({ width, height, position, rotY = 0 }: {
  width: number;
  height: number;
  position: Point3;
  rotY?: number;
}) {
  const outside = usePainted(outsideTexture);
  const bars: Placement[] = [
    { position: [0, height / 2 + 0.03, 0.03], scale: [width + 0.12, 0.07, 0.08] },
    { position: [0, -height / 2 - 0.03, 0.03], scale: [width + 0.12, 0.07, 0.08] },
    { position: [-width / 2 - 0.03, 0, 0.03], scale: [0.07, height, 0.08] },
    { position: [width / 2 + 0.03, 0, 0.03], scale: [0.07, height, 0.08] },
    { position: [0, 0, 0.02], scale: [0.05, height, 0.05] },
    { position: [0, height * 0.24, 0.02], scale: [width, 0.045, 0.05] },
    { position: [0, -height / 2 - 0.08, 0.1], scale: [width + 0.24, 0.035, 0.24] },
  ];
  return (
    <group position={position} rotation={[0, rotY, 0]}>
      <mesh position={[0, 0, 0.006]}>
        <planeGeometry args={[width, height]} />
        <meshBasicMaterial map={outside} color={[1.9, 1.95, 2]} />
      </mesh>
      <Instances placements={bars}>
        <boxGeometry />
        <meshStandardMaterial color="#eeece6" roughness={0.55} />
      </Instances>
    </group>
  );
}

/** The wall between a room and the aula: solid middle, doorway each side. */
function DoorwayWall() {
  const stub = ROOM_WIDTH / 2 - DOORWAY_OUTER;
  const headerHeight = ROOM_HEIGHT - DOORWAY_HEIGHT;
  const door = DOORWAY_OUTER - PARTITION_CORE;
  const doorX = (DOORWAY_OUTER + PARTITION_CORE) / 2;
  const jambs: Placement[] = [-1, 1].flatMap((side) => [
    { position: [side * PARTITION_CORE, DOORWAY_HEIGHT / 2, 0], scale: [0.05, DOORWAY_HEIGHT, 0.17] },
    { position: [side * DOORWAY_OUTER, DOORWAY_HEIGHT / 2, 0], scale: [0.05, DOORWAY_HEIGHT, 0.17] },
    { position: [side * doorX, DOORWAY_HEIGHT, 0], scale: [door + 0.05, 0.05, 0.17] },
  ] satisfies Placement[]);
  return (
    <group>
      {[0, HALF_TURN].map((rotY) => {
        const z = (rotY === 0 ? 1 : -1) * WALL_THICKNESS / 2;
        return (
          <group key={rotY}>
            <WallPanel finish="plaster" width={PARTITION_CORE * 2} position={[0, 0, z]} rotY={rotY} />
            {[-1, 1].map((side) => (
              <group key={side}>
                <WallPanel
                  finish="plaster"
                  width={stub}
                  position={[side * (DOORWAY_OUTER + stub / 2), 0, z]}
                  rotY={rotY}
                />
                <WallPanel
                  finish="plaster"
                  width={door}
                  height={headerHeight}
                  position={[side * doorX, DOORWAY_HEIGHT, z]}
                  rotY={rotY}
                />
              </group>
            ))}
          </group>
        );
      })}
      <Instances placements={jambs}>
        <boxGeometry />
        <meshStandardMaterial color="#9a6632" roughness={0.65} />
      </Instances>
    </group>
  );
}

export function RoomShell({ room }: { room: Room }) {
  const { depth } = room;
  const furniture = useMemo(() => [
    ...[...room.stations, ...room.free].map(({ local: [x, , z] }) => (
      { x, z: z + depth / 2, w: 0.7, d: 1.36 })),
    ...room.stations.map(({ local: [x, , z], localRotY }) => (
      { x: x + Math.sin(localRotY) * 0.6, z: z + depth / 2, w: 0.42, d: 0.42, strength: 0.4 })),
    { x: 0, z: -depth / 2 + 0.2, w: 3, d: 0.42 },
  ], [depth, room]);
  return (
    <group>
      <Floor
        kind="carpet"
        width={ROOM_WIDTH}
        depth={depth}
        position={[0, 0, -depth / 2]}
        furniture={furniture}
      />
      <Ceiling width={ROOM_WIDTH} depth={depth} position={[0, ROOM_HEIGHT, -depth / 2]} />
      <WallPanel
        finish="pine"
        width={depth}
        position={[ROOM_WIDTH / 2, 0, -depth / 2]}
        rotY={-QUARTER}
      />
      <WallPanel
        finish="plaster"
        width={depth}
        position={[-ROOM_WIDTH / 2, 0, -depth / 2]}
        rotY={QUARTER}
      />
      <WallPanel finish="plaster" width={ROOM_WIDTH} position={[0, 0, -depth]} />
      {[-1, 1].map((side) => (
        <Window
          key={side}
          width={2}
          height={1.5}
          position={[side * 2.85, 1.72, -depth + 0.01]}
        />
      ))}
      <DoorwayWall />
    </group>
  );
}

export function AulaShell({ museum }: { museum: Museum }) {
  const depth = museum.length + AULA_FRONT;
  const middle = (AULA_FRONT - museum.length) / 2;
  const furniture = useMemo(() => museum.highlights.map(({ world: [x, , z] }) => ({
    x, z: z - middle, w: PLINTH.width, d: PLINTH.depth,
  })), [middle, museum]);
  const bays = Math.round(museum.length / ROOM_PITCH);
  const occupied = new Set(museum.rooms.map((room) => `${room.side}:${room.origin[2]}`));
  const pilasters = [-1, 1].flatMap((side) => Array.from({ length: bays + 1 }, (_, bay): Placement => ({
    position: [side * AULA_WIDTH / 2, ROOM_HEIGHT / 2, -bay * ROOM_PITCH],
    scale: [0.34, ROOM_HEIGHT, 0.3],
  })));
  const blank = (['left', 'right'] as const).flatMap((side) =>
    Array.from({ length: bays }, (_, bay) => -(bay + 0.5) * ROOM_PITCH)
      .filter((z) => !occupied.has(`${side}:${z}`))
      .map((z) => ({ side: side === 'left' ? -1 : 1, z })));
  return (
    <group>
      <Floor
        kind="tile"
        width={AULA_WIDTH}
        depth={depth}
        position={[0, 0, middle]}
        furniture={furniture}
      />
      <Ceiling width={AULA_WIDTH} depth={depth} position={[0, ROOM_HEIGHT, middle]} />
      <WallPanel finish="pine" width={AULA_WIDTH} position={[0, 0, -museum.length]} />
      <Instances placements={pilasters}>
        <boxGeometry />
        <meshStandardMaterial color="#efece6" roughness={0.85} />
      </Instances>
      {blank.map(({ side, z }) => (
        <WallPanel
          key={`${side}:${z}`}
          finish="pine"
          width={ROOM_PITCH}
          position={[side * AULA_WIDTH / 2, 0, z]}
          rotY={-side * QUARTER}
        />
      ))}
      <WallPanel finish="plaster" width={AULA_WIDTH} position={[0, 0, AULA_FRONT]} rotY={HALF_TURN} />
      {[-1, 1].map((side) => (
        <group key={side}>
          <WallPanel
            finish="pine"
            width={AULA_FRONT}
            position={[side * AULA_WIDTH / 2, 0, AULA_FRONT / 2]}
            rotY={-side * QUARTER}
          />
          <Window
            width={2.4}
            height={2.05}
            position={[side * 2.1, 1.35, AULA_FRONT - 0.01]}
            rotY={HALF_TURN}
          />
        </group>
      ))}
    </group>
  );
}
