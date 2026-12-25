import { call } from '../walkinAdminApi';

// The admins' half of scripts/serve/visits.py.

export interface Bar { t: number; visitors: number; atMachines: number; clicks: number; keys: number }
/** How many of the visitors a way in brought got how far. Each visitor is in one row. */
export interface Way {
  /** The front page's address, as in `/begin`; '' for the rows that are not of one. */
  link: string;
  name: string;
  /** Another site's host name; '' with no `link` is a visitor who came directly. */
  site: string;
  arrived: number;
  hall: number;
  opened: number;
  used: number;
}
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
  ways: Way[];
  /** The museum's public host name. */
  host: string;
  stations: StationUse[];
  leftOut: { admin: number; robot: number };
}

/** Counted since the summer of 2026, by machine and without dates (scripts/serve/usage.py). */
export type AllTime = Record<string, { clicks: number; keys: number }>;

export type LinkChange = { do: 'add' | 'name'; link: string; name: string } | { do: 'remove'; link: string };

/** Changes the front page's addresses, and answers with the new report. */
export async function changeLinks(hours: number, change: LinkChange): Promise<VisitorReport> {
  return shaped(await call<VisitorReport>('/auth/capacity/links', { hours, ...change }));
}

export async function fetchVisitors(hours: number): Promise<VisitorReport> {
  return shaped(await call<VisitorReport>('/auth/capacity/visitors', { hours }));
}

function shaped(doc: VisitorReport): VisitorReport {
  if (!Array.isArray(doc?.points)) throw new Error('the server did not answer with visitor counts');
  return doc;
}

export async function fetchAllTime(): Promise<AllTime> {
  const doc = await call<{ stations?: AllTime }>('/usage/stations.json');
  return doc?.stations ?? {};
}
