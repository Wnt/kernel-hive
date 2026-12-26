import { call } from '../walkinAdminApi';

// The admin half of scripts/serve/capacity.py. Percent throughout.

export interface Load {
  /** Of the time the machines wanted a core, the share they waited for one. Null while it is not known. */
  machines_wait: number | null;
  /** Share of the time in which something waited for it (Linux pressure stall, "some"). */
  cpu_some: number;
  io_some: number;
  memory_some: number;
  /** ... and in which nothing at all could go on ("full"). A CPU has no such state. */
  io_full: number;
  memory_full: number;
  /** How much of it is in use. */
  cpu_used: number;
  memory_used: number;
}
export type Point = Load & { t: number };

export interface CapacityStatus {
  turns: boolean;
  guard: boolean;
  /** The guard closes when the machines waited this much over the last minute, percent. */
  waitLimit: number;
  /** How much they did, and where a closed guard opens again. */
  waiting: number | null;
  opensBelow: number;
  /** The two switches may be used. */
  turnsReady: boolean;
  hostFull: boolean;
  now: Load | null;
  tenMinutes: Load | null;
  live: {
    stations: Array<{ station: string; players: number; waiting: number; secondsLeft: number | null }>;
    inUse: number;
    players: number;
    waiting: number;
  };
}

export interface History {
  hours: number;
  stepSeconds: number;
  from: number;
  to: number;
  points: Point[];
}

/** The development server answers an unknown path with the page itself. */
function shaped<T>(doc: T, key: keyof T): T {
  if (typeof doc !== 'object' || doc === null || !(key in doc)) throw new Error('the server did not answer with readings');
  return doc;
}

export async function fetchCapacity(): Promise<CapacityStatus> {
  return shaped(await call<CapacityStatus>('/auth/capacity/status', {}), 'live');
}

export async function changeLimits(change: Partial<Pick<CapacityStatus, 'turns' | 'guard' | 'waitLimit'>>): Promise<CapacityStatus> {
  return shaped(await call<CapacityStatus>('/auth/capacity/limits', change), 'live');
}

export async function fetchHistory(hours: number): Promise<History> {
  return shaped(await call<History>('/auth/capacity/history', { hours }), 'points');
}
