import { useCallback, useMemo } from 'react';
import { useTexture } from '@react-three/drei';
import { SRGBColorSpace, type Texture } from 'three';
import { stableVariation, unitVariation, type Point3 } from '../scene/exhibitVariation';
import ArchiveShelves from './ArchiveShelves';
import { InstancedModel, type Placement } from './instancing';
import { AULA_FRONT, AULA_WIDTH, ROOM_WIDTH, WALL_THICKNESS, type Museum, type Room } from './plan';
import { paintTexture, usePainted } from './surfaces';

const PARAM = '/assets/models/v2/param';
const POSTERS = '/assets/textures/dressing';
const QUARTER = Math.PI / 2;

const PROPS = {
  clock: { url: `${PARAM}/dressing-clock.glb`, targetH: 0.3 },
  jacket: { url: `${PARAM}/dressing-jacket.glb`, targetH: 0.74 },
  extinguisher: { url: `${PARAM}/dressing-extinguisher.glb`, targetH: 0.52 },
  plant: { url: `${PARAM}/dressing-plant.glb`, targetH: 1.15 },
} as const;

const POSTER_NAMES = [
  'microdealer-1982', 'commodore-1984', 'terminal-1978',
  'business-pc-1985', 'workstation-1991', 'portable-1987',
] as const;

/** One accent per era, for its sign and its feature wall. */
const ERA_COLORS = ['#c8641f', '#a83232', '#2f6d9c', '#2b7a68', '#5d5a92', '#3d6f9e', '#8c5a2f', '#44494f'];
const eraColor = (room: Pick<Room, 'index'>) => ERA_COLORS[room.index % ERA_COLORS.length];

function Framed({ texture, width, height, position, rotY = 0, frame = '#2c2a28' }: {
  texture: Texture;
  width: number;
  height: number;
  position: Point3;
  rotY?: number;
  frame?: string;
}) {
  return (
    <group position={position} rotation={[0, rotY, 0]}>
      <mesh position={[0, 0, 0.012]} castShadow>
        <boxGeometry args={[width + 0.05, height + 0.05, 0.024]} />
        <meshStandardMaterial color={frame} roughness={0.5} />
      </mesh>
      <mesh position={[0, 0, 0.0255]}>
        <planeGeometry args={[width, height]} />
        <meshStandardMaterial map={texture} roughness={0.35} />
      </mesh>
    </group>
  );
}

function usePosters() {
  return useTexture(
    POSTER_NAMES.map((name) => `${POSTERS}/${name}.jpg`),
    (loaded) => loaded.forEach((texture) => { texture.colorSpace = SRGBColorSpace; }),
  );
}

/** The board on a room's doorway wall that says which years are inside. */
function EraSign({ room }: { room: Room }) {
  const color = eraColor(room);
  const { label, stations } = room;
  const paint = useCallback(() => paintTexture(1024, 768, (context, width, height) => {
    context.fillStyle = color;
    context.fillRect(0, 0, width, height);
    context.fillStyle = 'rgba(255, 255, 255, 0.94)';
    context.textAlign = 'center';
    context.font = `800 ${label.length > 6 ? 158 : 270}px Inter, system-ui, sans-serif`;
    context.fillText(label, width / 2, 400);
    context.fillRect(width / 2 - 60, 478, 120, 8);
    context.font = '500 56px Inter, system-ui, sans-serif';
    context.fillText(`${stations.length} machines`, width / 2, 588);
  }), [color, label, stations.length]);
  const texture = usePainted(paint);
  return (
    <Framed
      texture={texture}
      width={1.88}
      height={1.41}
      position={[0, 1.62, WALL_THICKNESS / 2]}
      frame={color}
    />
  );
}

/** Pinstripe wallpaper from the Philips corner of ref-06. */
const pinstripes = () => paintTexture(512, 512, (context, width, height) => {
  context.fillStyle = '#f3ede2';
  context.fillRect(0, 0, width, height);
  const colors = ['#c9793f', '#5c8da8', '#b1504b', '#c8a64b', '#6f8d64'];
  for (let x = 6; x < width; x += 16) {
    context.fillStyle = colors[Math.floor(x / 16) % colors.length];
    context.globalAlpha = 0.7;
    context.fillRect(x, 0, 2, height);
  }
  context.globalAlpha = 1;
});

export function RoomDecor({ room }: { room: Room }) {
  const posters = usePosters();
  const [floral] = useTexture([`${POSTERS}/wallpaper-orange-floral.jpg`], ([loaded]) => {
    loaded.colorSpace = SRGBColorSpace;
  });
  const stripes = usePainted(pinstripes);
  const poster = (salt: number) =>
    posters[Math.floor(unitVariation(room.key, salt) * 0.999 * posters.length)];
  const first = Math.floor(unitVariation(room.key, 31) * 6);
  const pine = useMemo(() => {
    const count = Math.max(2, Math.floor(room.depth / 2.6));
    return Array.from({ length: count }, (_, index) => ({
      index,
      z: -(index + 0.5) * room.depth / count + stableVariation(`${room.key}:${index}`, 37) * 0.25,
      y: 1.86 + stableVariation(`${room.key}:${index}`, 41) * 0.08,
    }));
  }, [room]);
  const pineX = ROOM_WIDTH / 2 - 0.01;
  // Every third place on the pine wall holds a jacket instead of a poster.
  const isJacket = (index: number) => (index + room.index) % 3 === 1;
  const jackets = pine.filter(({ index }) => isJacket(index)).map(({ y, z }): Placement => ({
    position: [pineX - 0.1, y - 0.4, z], rotation: [0, -QUARTER, 0],
  }));
  const wallpaperZ = -room.depth * 0.62;
  return (
    <group>
      <EraSign room={room} />
      <ArchiveShelves id={room.key} bays={3} position={[0, 0, -room.depth]} />
      {pine.filter(({ index }) => !isJacket(index)).map(({ index, y, z }) => (
        <Framed
          key={index}
          texture={posters[(first + index) % posters.length]}
          width={0.62}
          height={0.82}
          position={[pineX, y, z]}
          rotY={-QUARTER}
        />
      ))}
      <mesh position={[-ROOM_WIDTH / 2 + 0.008, 1.4, wallpaperZ]} rotation={[0, QUARTER, 0]} receiveShadow>
        <planeGeometry args={[2.1, 2.8]} />
        <meshStandardMaterial map={room.index % 2 === 0 ? floral : stripes} roughness={0.9} />
      </mesh>
      <Framed
        texture={poster(43)}
        width={0.56}
        height={0.75}
        position={[-ROOM_WIDTH / 2 + 0.012, 1.85, wallpaperZ - 0.45]}
        rotY={QUARTER}
      />
      <Framed
        texture={poster(47)}
        width={0.62}
        height={0.82}
        position={[-ROOM_WIDTH / 2 + 0.01, 1.85, -room.depth * 0.24]}
        rotY={QUARTER}
      />
      <Framed
        texture={poster(53)}
        width={0.72}
        height={0.95}
        position={[0, 1.6, -WALL_THICKNESS / 2 - 0.002]}
        rotY={Math.PI}
      />
      <InstancedModel
        model={PROPS.clock}
        placements={[{
          position: [-ROOM_WIDTH / 2 + 0.03, 1.95, wallpaperZ + 0.5], rotation: [0, QUARTER, 0],
        }]}
      />
      {jackets.length > 0 && <InstancedModel model={PROPS.jacket} placements={jackets} />}
      <InstancedModel
        model={PROPS.extinguisher}
        placements={[{ position: [-1.15, 0.02, -0.2], rotation: [0, Math.PI, 0] }]}
      />
    </group>
  );
}

const nameBoard = () => paintTexture(1536, 512, (context, width, height) => {
  context.fillStyle = '#faf8f1';
  context.fillRect(0, 0, width, height);
  context.fillStyle = '#201d17';
  context.textAlign = 'center';
  context.font = '700 188px Georgia, serif';
  context.fillText('Kernel Hive', width / 2, 270);
  const stripe = ['#5f9e3f', '#e3b52c', '#dc7a2a', '#c43c36', '#7d4c91', '#3a83b8'];
  stripe.forEach((color, index) => {
    context.fillStyle = color;
    context.fillRect(width / 2 - 390 + index * 130, 352, 130, 22);
  });
});

export function AulaDecor({ museum }: { museum: Museum }) {
  const board = usePainted(nameBoard);
  const posters = usePosters();
  const end = -museum.length;
  const x = AULA_WIDTH / 2;
  return (
    <group>
      <ArchiveShelves id="aula-end" bays={7} position={[0, 0, end]} />
      {/* The lit dealer sign of ref-09, with our own name on it. */}
      <group position={[x - 0.01, 1.78, AULA_FRONT * 0.45]} rotation={[0, -QUARTER, 0]}>
        <mesh position={[0, 0, 0.05]} castShadow>
          <boxGeometry args={[2.16, 0.76, 0.1]} />
          <meshStandardMaterial color="#d8d8d4" roughness={0.4} />
        </mesh>
        <mesh position={[0, 0, 0.102]}>
          <planeGeometry args={[2.1, 0.7]} />
          <meshBasicMaterial map={board} color={[1.5, 1.5, 1.5]} />
        </mesh>
      </group>
      {[0.28, 0.66].map((along, index) => (
        <Framed
          key={along}
          texture={posters[index * 2]}
          width={0.72}
          height={0.95}
          position={[-x + 0.01, 1.7, AULA_FRONT * along]}
          rotY={QUARTER}
        />
      ))}
      <InstancedModel
        model={PROPS.plant}
        placements={[
          { position: [-x + 0.42, 0, AULA_FRONT - 0.45], rotation: [0, 0.4, 0] },
          { position: [x - 0.42, 0, AULA_FRONT - 0.45], rotation: [0, 1.9, 0] },
        ]}
      />
    </group>
  );
}
