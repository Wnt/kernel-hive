import { call } from '../walkinAdminApi';

// The admins' half of scripts/serve/visits.py.

export interface Bar { t: number; visitors: number; atMachines: number; clicks: number; keys: number; did: Record<string, number> }
/** How far visitors came. The first is all of them. */
export interface Steps { arrived: number; hall: number; explored: number; opened: number; used: number; beyond: number }
/** How many of the visitors a way in brought got how far. Each visitor is in one row. */
export interface Way extends Steps {
  /** The front page's address, as in `/begin`; '' for the rows that are not of one. */
  link: string;
  name: string;
  /** Another site's host name; '' with no `link` is a visitor who came directly. */
  site: string;
}
export interface Named { name: string; visitors: number }
interface StationUse extends Named { seconds: number; clicks: number; keys: number }

/** What was done, by how many, how often, and where most (scripts/serve/deeds.py). */
interface DeedKind { what: string; visitors: number; times: number; of: Array<Named & { times: number }> }
interface Paths {
  visits: number;
  ways: Array<{ steps: string[]; more: boolean; visits: number }>;
  ends: Array<{ name: string; visits: number }>;
}
interface Loyalty { visitors: number; back: number; gaps: { day: number; days: number; week: number }; visitsEach: Record<string, number> }

/** A video or the source code on another site (scripts/serve/outside.py). A number it hides is not there. */
export interface Thing {
  id: string;
  kind: 'video' | 'repo';
  title: string;
  /** The front page's address in its description. */
  link: string;
  published: number;
  now: Record<string, number>;
  gained: Record<string, number>;
}
export interface Outside {
  things: Thing[];
  points: Array<{ t: number } & Record<string, number>>;
  since: number | null;
  sites: Record<string, { by: string; at: number; problem: string }>;
}

/** The way in one looks at; null is all of them. */
export type WayIn = Pick<Way, 'link' | 'site'> | null;

export interface VisitRow {
  id: number;
  start: number;
  last: number;
  country: string;
  device: string;
  /** The museum's own host name they came by. */
  host: string;
  link: string;
  site: string;
  hall: boolean;
  /** Which visit of this visitor it was. */
  nth: number;
  machines: number;
  inputs: number;
  did: Record<string, number>;
}
export interface OneVisit extends Omit<VisitRow, 'machines' | 'inputs' | 'did'> {
  /** All visits of the same visitor, this one too. */
  others: number[];
  stations: Array<{ name: string; seconds: number; clicks: number; keys: number }>;
  log: Array<{ t: number; what: string; of: string; n: number }>;
}

export interface VisitorReport {
  hours: number;
  stepSeconds: number;
  from: number;
  to: number;
  /** When counting began. */
  since: number | null;
  /** When it began to count what they do. */
  didSince: number | null;
  now: { visitors: number; atMachines: number };
  totals: { visitors: number; visits: number; atMachines: number; medianSeconds: number; clicks: number; keys: number; waited: number };
  points: Bar[];
  countries: Named[];
  devices: Named[];
  /** The museum's own host names they came by (scripts/serve/hosts.py). */
  hosts: Named[];
  ways: Way[];
  steps: Steps;
  did: DeedKind[];
  paths: Paths;
  loyalty: Loyalty;
  /** Not there on a server that asks no other site. */
  outside?: Outside;
  /** The museum's main host name. */
  host: string;
  stations: StationUse[];
  leftOut: { admin: number; robot: number };
}

/** Counted since the summer of 2026, by machine and without dates (scripts/serve/usage.py). */
export type AllTime = Record<string, { clicks: number; keys: number }>;

export type LinkChange = { do: 'add' | 'name'; link: string; name: string } | { do: 'remove'; link: string };

/** Changes the front page's addresses, and answers with the new report, of all ways in. */
export async function changeLinks(hours: number, change: LinkChange): Promise<VisitorReport> {
  return shaped(await call<VisitorReport>('/auth/capacity/links', { hours, ...change }));
}

export async function fetchVisitors(hours: number, way: WayIn): Promise<VisitorReport> {
  return shaped(await call<VisitorReport>('/auth/capacity/visitors', { hours, way }));
}

function shaped(doc: VisitorReport): VisitorReport {
  if (!Array.isArray(doc?.points)) throw new Error('the server did not answer with visitor counts');
  return doc;
}

export async function fetchAllTime(): Promise<AllTime> {
  const doc = await call<{ stations?: AllTime }>('/usage/stations.json');
  return doc?.stations ?? {};
}

export async function fetchVisits(hours: number, way: WayIn): Promise<VisitRow[]> {
  return (await call<{ visits: VisitRow[] }>('/auth/capacity/visits', { hours, way })).visits;
}

export const fetchVisit = (visit: number) => call<OneVisit>('/auth/capacity/visits', { visit });
