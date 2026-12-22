import { useMemo } from 'react';
import { stableVariation, unitVariation, type Point3 } from '../scene/exhibitVariation';
import { MODELS, type MachineModel } from '../scene/machines';
import { InstancedModel, type Placement } from './instancing';

// The packed honey-pine shelf wall of ref-02 and ref-07: machines that are
// switched off, with a skyline of retail boxes on top. Scenery, not exhibits.

const PARAM = '/assets/models/v2/param';
const BAY = {
  a: { url: `${PARAM}/shelfwall-bay-a.glb`, targetH: 2.1025 },
  b: { url: `${PARAM}/shelfwall-bay-b.glb`, targetH: 2.1425 },
} as const;
const BOXES = [
  { url: `${PARAM}/shelfwall-boxstack-a.glb`, targetH: 0.454 },
  { url: `${PARAM}/shelfwall-boxstack-b.glb`, targetH: 0.495 },
  { url: `${PARAM}/shelfwall-boxstack-c.glb`, targetH: 0.46 },
] as const;
const CLUTTER = [
  { url: `${PARAM}/shelfwall-clutter-a.glb`, targetH: 0.36 },
  { url: `${PARAM}/shelfwall-clutter-b.glb`, targetH: 0.45 },
] as const;
const TALL: readonly MachineModel[] = [
  MODELS.homeCrtA, MODELS.compactA, MODELS.crtD, MODELS.homeCrtC, MODELS.terminalB,
];
const LOW: readonly MachineModel[] = [
  MODELS.c64A, MODELS.amigaA, MODELS.eightBitWedgeA, MODELS.pizzaBoxC, MODELS.acornA3000,
];
const LEVELS = {
  a: { shelves: [0.103, 0.548, 1.008, 1.468], top: 2.108 },
  b: { shelves: [0.113, 0.508, 0.938, 1.408], top: 2.148 },
} as const;
const BAY_PITCH = 0.97;

function pick<T>(items: readonly T[], id: string, salt: number): T {
  return items[Math.floor(unitVariation(id, salt) * 0.999 * items.length)];
}

export default function ArchiveShelves({
  id,
  bays,
  position,
  rotY = 0,
}: {
  id: string;
  bays: number;
  /** Foot of the wall the shelves stand against, at their middle. */
  position: Point3;
  rotY?: number;
}) {
  const groups = useMemo(() => {
    const byModel = new Map<string, { model: MachineModel; placements: Placement[] }>();
    const add = (model: MachineModel, placement: Placement) => {
      const group = byModel.get(model.url) ?? { model, placements: [] };
      group.placements.push(placement);
      byModel.set(model.url, group);
    };
    for (let bay = 0; bay < bays; bay += 1) {
      const kind = bay % 2 === 0 ? 'a' : 'b';
      const x = (bay - (bays - 1) / 2) * BAY_PITCH;
      add(BAY[kind], { position: [x, 0, 0.25] });
      const { shelves, top } = LEVELS[kind];
      shelves.forEach((y, level) => {
        const shelf = `${id}:${bay}:${level}`;
        const jitter = (salt: number, amount: number) => stableVariation(shelf, salt) * amount;
        const set = unitVariation(shelf, 5);
        if (set < 0.12) {
          add(pick(CLUTTER, shelf, 7), {
            position: [x + jitter(9, 0.05), y, 0.28], rotation: [0, jitter(11, 0.08), 0], scale: 0.8,
          });
          return;
        }
        // Mostly pairs of tubes, sometimes a tube beside a flat micro.
        [-0.2, 0.2].forEach((offset, index) => {
          const spot = `${shelf}:${index}`;
          const low = index === 1 && set > 0.72;
          add(pick(low ? LOW : TALL, spot, 13), {
            position: [x + offset + stableVariation(spot, 17) * 0.02, y, 0.29],
            rotation: [0, stableVariation(spot, 19) * 0.12, 0],
            scale: low ? 0.86 : 0.9,
          });
        });
      });
      add(pick(BOXES, `${id}:${bay}`, 23), {
        position: [x, top, 0.27],
        rotation: [0, stableVariation(`${id}:${bay}`, 29) * 0.08, 0],
        scale: 0.94,
      });
    }
    return [...byModel.values()];
  }, [bays, id]);
  return (
    <group position={position} rotation={[0, rotY, 0]}>
      {groups.map(({ model, placements }) => (
        <InstancedModel key={model.url} model={model} placements={placements} />
      ))}
    </group>
  );
}
