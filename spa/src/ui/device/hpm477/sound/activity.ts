// ============================================================================
//  hpm477/sound/activity — the printer's mechanism events (the small interface)
//  ---------------------------------------------------------------------------
//  GET /mfp/<station>/api/activity?since=<seq> (scripts/serve/mfp_activity.py):
//  a closed vocabulary of what the mechanism did, each with the HOST time it
//  happened. The server maps it from the emulator front end's own event stream
//  (delivery station-7): the engine model's sheets, the engine starting and
//  stopping (derived from the sheets), and the scanner model's carriage and
//  feeder motors. There is no fan, polygon or fuser-heater model; schedule.ts
//  ties those to engine-start / engine-stop as a stylisation.
// ============================================================================

export type ActivityKind =
  | 'power-on' | 'engine-start' | 'engine-stop' | 'reserve' | 'pick' | 'top' | 'image-end' | 'duplex'
  | 'deliver' | 'release' | 'jam' | 'jam-clear' | 'door' | 'tray'
  | 'carriage-start' | 'carriage-stop' | 'feeder-start' | 'feeder-stop' | 'adf-feed' | 'adf-load';

export interface ActivityEvent {
  seq: number;
  /** Host epoch seconds. */
  t: number;
  kind: ActivityKind;
  slot?: number;
  sides?: number;
  door?: string;
  open?: boolean;
  tray?: number;
  out?: boolean;
  /** engine-stop: idle (4 s after the last sheet), jam, door, power. */
  why?: string;
  /** adf-feed: which sheet of the stack reached the scan window. */
  sheet?: number;
  sheets?: number;
}

export interface ActivityAnswer {
  seq: number;
  /** The host's clock when it answered (epoch seconds). */
  now: number;
  events: ActivityEvent[];
  /** The cursor the caller held is not the server's (it restarted): start again. */
  reset?: boolean;
}

const isAnswer = (x: unknown): x is ActivityAnswer => {
  const a = x as Partial<ActivityAnswer> | null;
  return !!a && typeof a.seq === 'number' && typeof a.now === 'number' && Array.isArray(a.events);
};

/** One poll. `since` null asks for the cursor only (a page never replays the past). */
export async function fetchActivity(
  base: string, since: number | null, fetchFn: typeof fetch = fetch,
): Promise<ActivityAnswer | null> {
  const q = since == null ? '' : `?since=${since}`;
  const r = await fetchFn(`${base}/api/activity${q}`, { cache: 'no-store' });
  if (!r.ok) return null;
  const body: unknown = await r.json();
  if (!isAnswer(body)) return null;
  return { ...body, events: body.events.filter((e) => typeof e?.t === 'number' && typeof e?.kind === 'string') };
}
