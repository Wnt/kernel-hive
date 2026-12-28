// Which of the things one can open a ray hits.
import { Box3, type Mesh, type Object3D, type Raycaster } from 'three';
import type { StandingBoard } from './board';
import type { Place } from './place';
import type { Thing } from './tour';

/** Metres from which a visitor can open a thing. */
export const REACH = { machine: 3.4, card: 3.4, manual: 3.4, paper: 3.4, apart: 3.4, away: 3.4, part: 3.4, board: 6 };

/** Whether the eye itself is in what one aims at: whoever bends over a table is in the roomy box of its machine. */
const holds = ({ geometry, matrixWorld }: Mesh, { ray: { origin } }: Raycaster) => {
  if (!geometry.boundingBox) geometry.computeBoundingBox();
  return new Box3().copy(geometry.boundingBox!).containsPoint(origin.clone().applyMatrix4(matrixWorld.clone().invert()));
};

/** `shape`: the machine of a station as it looks, to tell it from the roomy box one aims at. */
export function thingUnder(
  ray: Raycaster, part: number, place: Place | null, boards: StandingBoard[], shape: (station: string) => Object3D | null,
): Thing | null {
  const targets = new Map<Object3D, Thing>();
  for (const { holder, target, card, sign, guide, paper, id } of place?.group.visible ? place.machines : []) {
    if (!holder.visible) continue;
    targets.set(target, { kind: 'machine', part, station: id });
    if (sign) targets.set(sign, { kind: 'away', part, station: id });
    if (guide) targets.set(guide.target, { kind: 'manual', part, station: id });
    if (paper) targets.set(paper.target, { kind: 'paper', part, station: id });
    if (!card) continue;
    targets.set(card.target, { kind: 'card', part, station: id });
    for (const { target: button, unit } of card.buttons) targets.set(button, { kind: 'apart', part, station: id, unit });
  }
  for (const { group, target, part: room } of boards) if (group.visible) targets.set(target, { kind: 'board', part: room });
  const reaches = (station: string) => {
    const model = shape(station);
    return (model && ray.intersectObject(model, true)[0]?.distance) ?? Infinity;
  };
  // From inside its box a machine is aimed at where one sees it, and only there.
  const within = [...targets].filter(([target, { kind }]) => kind === 'machine' && holds(target as Mesh, ray))
    .map(([, thing]) => ({ thing, distance: reaches((thing as { station: string }).station) }));
  const hits = [...ray.intersectObjects([...targets.keys()], false)
    .map(({ object, distance }) => ({ thing: targets.get(object)!, distance })), ...within]
    .filter(({ thing, distance }) => distance < REACH[thing.kind]).sort((a, b) => a.distance - b.distance);
  if (!hits.length) return null;
  const touches = (station: string, before = Infinity) => reaches(station) < before;
  // A machine's box is roomy, to be easy to hit. With something else behind it,
  // such as its card or a board, only the machine itself is in the way.
  const found = hits.length < 2 ? hits[0]
    : hits.find(({ thing }, i) => thing.kind !== 'machine'
      || touches(thing.station, hits.slice(i).find((other) => other.thing.kind !== 'machine')?.distance)) ?? hits[0];
  // The box round a card stands before the buttons printed on it.
  const button = found.thing.kind === 'card' && hits.find(({ thing }) => thing.kind === 'apart');
  return (button || found).thing;
}
