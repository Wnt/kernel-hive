// ============================================================================
//  hpm477/sound/activity — the printer's mechanism events (the small interface)
//  ---------------------------------------------------------------------------
//  GET /mfp/<station>/api/activity?since=<seq> (scripts/serve/mfp_activity.py):
//  a closed vocabulary of what the mechanism did, each with the HOST time it
//  happened. Today the server derives it from the emulator's engine-model log
//  and the scanner state; a dedicated physical-activity feed from the emulator
//  (motors, fuser heater, polygon, solenoids, fan) would arrive as more kinds
//  of the same shape, and nothing past this file would change but the cue
//  table in schedule.ts.
// ============================================================================

export type ActivityKind =
  | 'power-on' | 'power-off' | 'wake' | 'reserve' | 'pick' | 'top' | 'image-end' | 'duplex'
  | 'deliver' | 'release' | 'jam' | 'jam-clear' | 'door' | 'tray'
  | 'adf-feed' | 'adf-load' | 'scan-start' | 'scan-end';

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
  source?: 'glass' | 'feeder';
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
