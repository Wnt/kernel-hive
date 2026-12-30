// What of a machine one aims at: its screen, by which it is used, or something that comes apart.
import { Mesh, type Intersection, type Object3D, type Raycaster } from 'three';
import { LIT_LAMPS } from './parts';
import type { HallMachine, Unit } from './place';
import { surfaceName } from './surfaces';
import type { Thing } from './tour';
import units from './units.json';
import { joinedName } from './wholeModel';

const JOINED = joinedName('');
/** The groups of the closed model that each unit stands in for (publish-hall.py writes them down). */
const GROUPS: Record<string, string[] | undefined> = units;
/** A single key or a pane of glass: what lies under it tells whose it is. */
const OVER = /^(key|cover)_|^clear$/;
const NOTHING = ['', 'Scene', LIT_LAMPS];
/** Metres that a pane or a bezel's edge may lie before the picture. */
const PANE = 0.03;

type Asked = Pick<HallMachine, 'id' | 'open' | 'station'>;

/** A lamp, a button or a door says in its file which group it is on. */
function carrierOf({ userData: { hq } }: Object3D): string[] {
  const { of } = (typeof hq === 'string' ? JSON.parse(hq) : hq ?? {}) as { of?: string };
  return of ? [of] : [];
}

/** A machine without a screen that is given its work at this group. */
const DESK: Record<string, string | undefined> = { ibm7094: 'console' };

const used = ({ id, station }: Asked) => station !== false || DESK[id] !== undefined;
/** Whether one uses the machine by this mesh: it has the station's picture on it. */
const shows = ({ id, station }: Asked, mesh: Object3D) => (
  station === false ? DESK[id] !== undefined && [mesh.name, mesh.parent?.name].includes(DESK[id]) : surfaceName(id, mesh as Mesh) !== null);

/** The unit that a mesh is of; `use` when it is of none, null when that cannot be told. */
function belongs(mesh: Object3D, machine: Asked): Unit | 'use' | null {
  if (shows(machine, mesh)) return 'use';
  const names: string[] = [];
  let joined: string | undefined;
  for (let node: Object3D | null = mesh; node && !joined; node = node.parent) {
    if (node.name.startsWith(JOINED)) joined = node.name.slice(JOINED.length);
    // The screen of a terminal that has no picture on it has another name (wholeModel.ts).
    else names.push(node.name === 'glass' ? 'screen' : node.name, ...carrierOf(node));
  }
  // Of two that share a group, such as a computer with its disk, the smaller one is meant.
  const size = ({ unit }: Unit) => GROUPS[unit]?.length ?? 0;
  const [unit] = (machine.open ?? [])
    .filter((one) => one.joined === joined && GROUPS[one.unit]?.some((group) => names.includes(group)))
    .sort((a, b) => size(a) - size(b));
  if (unit) return unit;
  // What else there is of a machine beside it, such as a printer's lead, goes with that.
  const [beside] = joined ? (machine.open ?? []).filter((one) => one.joined === joined) : [];
  if (beside) return beside;
  // The simple model for far away is all of one piece, and the glow of the lamps (parts.ts) is of no group.
  return names.some((name) => name === 'far' || OVER.test(name)) || names.every((name) => NOTHING.includes(name)) ? null : 'use';
}

/** What a ray that hit a machine's model means there, nearest first. */
export function componentAt(hits: Pick<Intersection, 'object' | 'distance'>[], machine: Asked): Unit | 'use' {
  if (hits.some(({ object, distance }) => distance < hits[0].distance + PANE && shows(machine, object))) return 'use';
  let found: Unit | 'use' | null = null;
  for (const { object } of hits) if ((found = belongs(object, machine))) break;
  // An exhibit has nothing to use: beside its parts too one takes it apart.
  return found && found !== 'use' ? found : (!used(machine) && machine.open?.[0]) || 'use';
}

/** What a machine one aims at is there: itself, to be used, or one of its units. */
export function partOf(thing: Thing, ray: Raycaster, machine: HallMachine, model: Object3D | null): Thing {
  const hits = model ? ray.intersectObject(model, true) : [];
  const unit = componentAt(hits, machine);
  if (thing.kind !== 'machine') return thing;
  if (unit === 'use') return hits.length || !model ? thing : { ...thing, beside: true };
  return {
    kind: 'apart', part: thing.part, station: machine.id, unit, body: true, ...(!hits.length && { beside: true as const }),
  };
}

/** What a click means the same for: the meshes of a unit, or all by which the machine is used. */
export function meshesOf(model: Object3D, machine: Asked, wanted: Unit | 'use'): Object3D[] {
  const all: Object3D[] = [];
  model.traverse((part) => { if (part instanceof Mesh && belongs(part, machine) === wanted) all.push(part); });
  return all;
}
