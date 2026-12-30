// What there is to visit: the parts of the building, the places to stand in them
// and the things to open.
import { boardsOf, type Board } from './board';
import { fetchFile, haveSmaller } from './files';
import { loadFloors, type Floor } from './floor';
import { placed } from './ground';
import type { TourPart, Unit } from './place';
import { aim, type View } from './visitor';

export interface Stop {
  /** `<station>` at its place in a room, `aula:<station>` for a highlight, `aula`, `room:<n>`. */
  key: string;
  part: number;
  station: string | null;
  at: [number, number];
  view: View;
}
export interface Tour {
  parts: TourPart[];
  stops: Stop[];
  boards: Board[];
  /** Where one can walk in each part. */
  floors: (Floor | null)[];
}
/** What one can open: a machine, the card and the paper guide beside it, what its own printer printed, a "Take it apart" button on that card or what of the machine it stands for, the board at a
 *  room's entrance, or the sign on the printer that came beside a machine, which takes it away again. */
export type Thing = { kind: 'card' | 'manual' | 'paper' | 'away'; part: number; station: string }
  /** `beside`: only near it, in the roomy box one aims at. */
  | { kind: 'machine'; part: number; station: string; beside?: true }
  /** `body`: not the button, but the machine's own part that comes apart. */
  | { kind: 'apart'; part: number; station: string; unit: Unit; body?: true; beside?: true }
  /** A drive or a door on a machine, or its button; `name` says what a click does. */
  | { kind: 'part'; part: number; station: string; id: string; name: string }
  | { kind: 'board'; part: number };

const FOV = { machine: 44, room: 64 };
/** Metres to look higher at a machine with something to click on its top. */
const HIGHER: Record<string, number> = { decos: 0.25 };

/** The machines of a room in the one order every list of them has: by year, and
 *  those of a year as they stand in the hall. */
export const inOrder = ({ machines }: Pick<TourPart, 'machines'>, yearOf: (station: string) => number | string | undefined): string[] => (
  machines.map(({ id }) => id).filter((id) => yearOf(id) !== undefined).sort((a, b) => Number(yearOf(a)) - Number(yearOf(b))));

export async function loadTour(listed: ReadonlySet<string>): Promise<Tour> {
  const [{ parts, phone }, drawn] = await Promise.all([
    fetchFile('tour.json').then((response) => response.json() as Promise<{ parts: TourPart[]; phone?: string[] }>),
    // The baked plan does without: one only gets less close to everything.
    loadFloors().catch((error: unknown) => { console.warn('[museum]', error); return []; }),
  ]);
  haveSmaller(phone);
  // One that got a station after the hall was baked is used like any other.
  for (const machine of parts.flatMap(({ machines }) => machines)) {
    if (machine.station === false && listed.has(machine.id)) delete machine.station;
  }
  const stops = parts.flatMap((part, index) => {
    const move = placed(part.place);
    return part.walk.stops.flatMap((stop): Stop[] => {
      const machine = part.machines.find(({ key }) => key === stop.key);
      // A station that has left the lineup since the hall was baked is not shown.
      if (machine && machine.station !== false && !listed.has(machine.id)) return [];
      const at = move(stop.stand);
      const [x, z] = move([stop.look[0], stop.look[2]]);
      return [{
        key: machine ? `${index ? '' : 'aula:'}${machine.id}` : index ? `room:${index}` : 'aula',
        part: index,
        station: machine?.id ?? null,
        at,
        view: { ...aim(at, [x, stop.look[1] + (HIGHER[machine?.id ?? ''] ?? 0), z]), fov: machine ? FOV.machine : FOV.room },
      }];
    });
  });
  const boards = boardsOf(parts);
  const floors = parts.map(({ file }) => drawn.find(({ plan }) => plan.file === file)?.floor ?? null);
  return { parts, stops, boards, floors };
}
