// What the address bar and the browser's history know of a visit. `?at=<stop>` is where one stands,
// and `&sit=1` that one uses the machine there. Sitting down is a step in the history, so Back gets
// up again; walking is none. Where a walker stands is kept in the tab, for this one entry of the
// history: a reload finds it there, and a link that is opened does not.
import type { Ground } from './hall/ground';
import type { Stop } from './hall/tour';
import type { View, Visitor } from './hall/visitor';

const SIT = 'sit';
const SPOT = 'kernel-hive.hall.spot';
const ENTRY = 'kernelHive.entry';
/** So far from a kept spot one may be put, if the hall was rebuilt meanwhile. */
const NEAR_IT = 0.3;

type Spot = View & { entry: string; part: number; at: [number, number] };

export const sitsIn = (search: string) => new URLSearchParams(search).has(SIT);

/** The same address at a stop, or at the machine there in use; without a key only the seat is left. */
export function searchAt(search: string, key: string | null, sit = false): string {
  const query = new URLSearchParams(search);
  if (key !== null) query.set('at', key);
  query.delete(SIT);
  if (sit) query.set(SIT, '1');
  return query.size ? `?${query}` : '';
}

/** Which entry of the history the page is at: the router gives a key to those it makes, and one that a link made gets
 *  its own here. It is written while the page is quiet: on its way out the browser no longer takes it. */
function entryNow(): string {
  const { state } = window.history as { state: { key?: unknown; [ENTRY]?: unknown } | null };
  const known = state?.key ?? state?.[ENTRY];
  if (typeof known === 'string') return known;
  const entry = Math.random().toString(36).slice(2);
  window.history.replaceState({ ...state, [ENTRY]: entry }, '');
  return entry;
}

/** Remembers where the visitor stands. One who is being taken to a stop is found there: the address names it. */
export function keepSpot({ at, yaw, pitch, fov, trip }: Pick<Visitor, 'at' | 'yaw' | 'pitch' | 'fov' | 'trip'>, part: number) {
  if (trip && !trip.own) { forgetSpot(); return; }
  const spot: Spot = { entry: entryNow(), part, at: [...at], yaw, pitch, fov };
  try { sessionStorage.setItem(SPOT, JSON.stringify(spot)); } catch { /* storage blocked: the address is all there is */ }
}

export function forgetSpot() {
  try { sessionStorage.removeItem(SPOT); } catch { /* there is none */ }
}

function read(): Partial<Spot> | null {
  try { return JSON.parse(sessionStorage.getItem(SPOT) ?? 'null') as Partial<Spot> | null; } catch { return null; }
}

/** The spot kept with this entry of the history, as a stop to open the hall at; null if one can no longer stand there. */
export function keptSpot(ground: Pick<Ground, 'near' | 'part'>): Stop | null {
  const entry = entryNow();
  const spot = read();
  if (!spot || spot.entry !== entry || !Array.isArray(spot.at)) return null;
  const { at: [x, z], yaw, pitch, fov, part } = spot;
  if (![x, z, yaw, pitch, fov].every(Number.isFinite)) return null;
  if (ground.near(x, z, NEAR_IT) < 0 || Math.max(0, ground.part(x, z)) !== part) return null;
  return { key: '', part, station: null, at: [x, z], view: { yaw: yaw!, pitch: pitch!, fov: fov! } };
}

/** Keeps the spot of whoever leaves or reloads the page. A phone may drop a tab in the background
 *  without a word more, so also when it is hidden. */
export function keepOnLeaving(keep: () => void): () => void {
  const hidden = () => { if (document.hidden) keep(); };
  window.addEventListener('pagehide', keep);
  document.addEventListener('visibilitychange', hidden);
  return () => {
    window.removeEventListener('pagehide', keep);
    document.removeEventListener('visibilitychange', hidden);
  };
}
