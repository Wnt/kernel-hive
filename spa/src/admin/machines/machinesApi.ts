import { call } from '../walkinAdminApi';

// The admin half of scripts/serve/station_access.py.

export type Access = 'everyone' | 'invited' | 'nobody';

export interface Machine {
  id: string;
  access: Access;
  /** When an admin last moved it; "" for never. */
  movedAt: string;
  /** What systemd says of its unit: active, inactive, activating... "" when unknown. */
  machine: string;
}

export interface Machines {
  stations: Machine[];
  /** What went wrong with the last change, for the admin; "" for nothing. */
  problem: string;
}

/** The development server answers an unknown path with the page itself. */
function shaped(doc: Machines): Machines {
  if (typeof doc !== 'object' || doc === null || !Array.isArray(doc.stations)) throw new Error('the server did not answer with the machines');
  return doc;
}

export async function fetchMachines(): Promise<Machines> {
  return shaped(await call<Machines>('/auth/stations/status', {}));
}

export async function moveMachine(station: string, access: Access): Promise<Machines> {
  return shaped(await call<Machines>('/auth/stations/access', { station, access }));
}
