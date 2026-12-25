import { call } from '../walkinAdminApi';

// The admins' half of scripts/serve/visits.py.

export interface Bar { t: number; visitors: number; atMachines: number; clicks: number; keys: number }
export interface Named { name: string; visitors: number }
interface StationUse extends Named { seconds: number; clicks: number; keys: number }

export interface VisitorReport {
  hours: number;
  stepSeconds: number;
  from: number;
  to: number;
  /** When counting began. */
  since: number | null;
  now: { visitors: number; atMachines: number };
  totals: { visitors: number; visits: number; atMachines: number; medianSeconds: number; clicks: number; keys: number; waited: number };
  points: Bar[];
  countries: Named[];
  devices: Named[];
  sources: Named[];
  stations: StationUse[];
  leftOut: { admin: number; robot: number };
}

/** Counted since the summer of 2026, by machine and without dates (scripts/serve/usage.py). */
export type AllTime = Record<string, { clicks: number; keys: number }>;

export async function fetchVisitors(hours: number): Promise<VisitorReport> {
  const doc = await call<VisitorReport>('/auth/capacity/visitors', { hours });
  if (!Array.isArray(doc?.points)) throw new Error('the server did not answer with visitor counts');
  return doc;
}

export async function fetchAllTime(): Promise<AllTime> {
  const doc = await call<{ stations?: AllTime }>('/usage/stations.json');
  return doc?.stations ?? {};
}
