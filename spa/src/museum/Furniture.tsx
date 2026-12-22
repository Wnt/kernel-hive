import { useMemo } from 'react';
import { useTexture } from '@react-three/drei';
import { SRGBColorSpace } from 'three';
import { stableVariation, unitVariation, type Point3 } from '../scene/exhibitVariation';
import { MODELS } from '../scene/machines';
import { InstancedModel, Instances, type Placement } from './instancing';
import { DESK, PLINTH, type FreeSlot, type Room, type Stop } from './plan';

const TEXTURES = '/assets/textures/room';
const PARAM = '/assets/models/v2/param';
const DUST_COVER = { url: `${PARAM}/dressing-dust-large.glb`, targetH: 0.42 };

const CHAIRS = [
  MODELS.chairPlywoodOrange,
  MODELS.chairTubularRed,
  MODELS.officeChairA,
  MODELS.chairTaskBlue,
] as const;

const TOPS = { beech: '#d9ab6c', white: '#dedcd6', honey: '#c98f4e' } as const;

/** Desk-local to room-local. */
function place(slot: { local: Point3; localRotY: number }, [x, y, z]: Point3): Point3 {
  const [sin, cos] = [Math.sin(slot.localRotY), Math.cos(slot.localRotY)];
  return [
    slot.local[0] + x * cos + z * sin,
    y,
    slot.local[2] - x * sin + z * cos,
  ];
}

function isWallSlot(slot: FreeSlot) {
  return slot.line === 'pine' || slot.line === 'plaster';
}

export function RoomFurniture({ room }: { room: Room }) {
  const [wood, woodRough] = useTexture([
    `${TEXTURES}/desk-albedo.jpg`,
    `${TEXTURES}/desk-roughness.jpg`,
  ], (loaded) => {
    loaded[0].colorSpace = SRGBColorSpace;
  });
  const { tops, steel, chairs, shelves, covers } = useMemo(() => {
    const islandFree = room.free.filter((slot) => !isWallSlot(slot));
    const desks = [...room.stations, ...islandFree];
    const legX = DESK.width / 2 - 0.05;
    const legZ = DESK.depth / 2 - 0.05;
    const legHeight = DESK.height - DESK.top;
    const chairLists: Placement[][] = CHAIRS.map(() => []);
    for (const station of room.stations) {
      const id = station.key;
      if (unitVariation(id, 79) < 0.24) continue;
      // Chairs come in runs of one kind along a line, as bought.
      const run = `${room.key}:${station.line}`;
      const mixed = unitVariation(id, 83) > 0.8 ? id : run;
      const kind = Math.floor(unitVariation(mixed, 89) * 0.999 * CHAIRS.length);
      chairLists[kind].push({
        position: place(station, [stableVariation(id, 97) * 0.2, 0, 0.56 + unitVariation(id, 101) * 0.14]),
        rotation: [0, station.localRotY + Math.PI + stableVariation(id, 103) * 0.35, 0],
      });
    }
    return {
      tops: desks.map((slot): Placement => ({
        position: place(slot, [0, DESK.height - DESK.top / 2, 0]),
        rotation: [0, slot.localRotY, 0],
        color: slot.line === 'plaster' ? TOPS.white
          : slot.line === 'pine' ? TOPS.honey : TOPS.beech,
      })),
      steel: desks.flatMap((slot): Placement[] => [
        ...[-1, 1].flatMap((sx) => [-1, 1].map((sz): Placement => ({
          position: place(slot, [sx * legX, legHeight / 2, sz * legZ]),
          rotation: [0, slot.localRotY, 0],
          scale: [0.034, legHeight, 0.034],
        }))),
        ...[-1, 1].map((sz): Placement => ({
          position: place(slot, [0, legHeight - 0.025, sz * legZ]),
          rotation: [0, slot.localRotY, 0],
          scale: [legX * 2, 0.045, 0.022],
        })),
      ]),
      chairs: chairLists,
      shelves: room.free.filter(isWallSlot).map((slot): Placement => ({
        position: place(slot, [0, 0, -0.1]),
        rotation: [0, slot.localRotY, 0],
      })),
      covers: islandFree.map((slot): Placement => ({
        position: place(slot, [0, DESK.height, 0]),
        rotation: [0, slot.localRotY + 0.06, 0],
      })),
    };
  }, [room]);
  return (
    <group>
      <Instances placements={tops}>
        <boxGeometry args={[DESK.width, DESK.top, DESK.depth]} />
        <meshStandardMaterial map={wood} roughnessMap={woodRough} roughness={0.7} />
      </Instances>
      <Instances placements={steel}>
        <boxGeometry />
        <meshStandardMaterial color="#a9adb0" metalness={0.35} roughness={0.5} />
      </Instances>
      {chairs.map((placements, index) => placements.length > 0 && (
        <InstancedModel key={index} model={CHAIRS[index]} placements={placements} />
      ))}
      {shelves.length > 0 && <InstancedModel model={MODELS.shelfUnit} placements={shelves} />}
      {covers.length > 0 && <InstancedModel model={DUST_COVER} placements={covers} />}
    </group>
  );
}

/** White display plinths with a pine top, after the glass cases in ref-02. */
export function Plinths({ stops }: { stops: readonly Stop[] }) {
  const { bodies, tops, plinthFeet } = useMemo(() => ({
    bodies: stops.map(({ world: [x, , z] }): Placement => ({
      position: [x, PLINTH.height / 2 + 0.02, z],
      scale: [PLINTH.width - 0.06, PLINTH.height - 0.12, PLINTH.depth - 0.06],
    })),
    tops: stops.map(({ world: [x, , z] }): Placement => ({
      position: [x, PLINTH.height - 0.02, z],
      scale: [PLINTH.width, 0.04, PLINTH.depth],
    })),
    plinthFeet: stops.map(({ world: [x, , z] }): Placement => ({
      position: [x, 0.04, z],
      scale: [PLINTH.width - 0.2, 0.08, PLINTH.depth - 0.2],
    })),
  }), [stops]);
  return (
    <group>
      <Instances placements={bodies}>
        <boxGeometry />
        <meshStandardMaterial color="#e9e4d8" roughness={0.6} />
      </Instances>
      <Instances placements={tops}>
        <boxGeometry />
        <meshStandardMaterial color="#c98f4e" roughness={0.6} />
      </Instances>
      <Instances placements={plinthFeet}>
        <boxGeometry />
        <meshStandardMaterial color="#4b4a47" roughness={0.8} />
      </Instances>
    </group>
  );
}
