// ============================================================================
//  retryBudget — what "attempt N of M" is allowed to mean
//  ---------------------------------------------------------------------------
//  The field log that exposed this read:
//
//      connect-retry attempt=5/4 … attempt=6/4 … attempt=7/4 … attempt=8/4
//
//  A counter past its own maximum is a budget that does not exist. The old code
//  had ONE limit and applied it only before the first paint (`!liveReached`);
//  once a station had painted, the retry ladder ran forever, never terminated
//  and never escalated — so a session that could not recover simply stayed
//  black while the log counted upwards.
//
//  A budget here means: this many attempts, then STOP and say so. There are two
//  of them because the two situations are genuinely different — a cold connect
//  that never worked falls back to the poster, while a proven-live session has
//  a station worth waiting on and earns a longer ladder before it gives up.
// ============================================================================

/** Never painted: after this the station falls back to its poster. */
export const MAX_COLD_ATTEMPTS = 4;
/** Painted at least once: a longer ladder, but still a finite one. */
export const MAX_RELIVE_ATTEMPTS = 6;

// ---- attempt pacing (moved here from useStreamhostSession so the budgets and
//      the delays they meter live in one file) --------------------------------
/** COLD budget for frame #1 — an idle station legitimately takes a while. */
export const KEYFRAME_WAIT_MS = 12000;
/** Once a station has painted it is proven warm, and the daemon forces an IDR
 *  on subscribe on top of priming its freshest cached key — so a RECONNECT that
 *  has not painted within this budget is broken, not slow. Spending the cold
 *  12 s here was the single biggest contributor to a long black area after a
 *  resume: the replacement attempt sat silent for 12 s before even retrying. */
export const RELIVE_KEYFRAME_WAIT_MS = 3000;
/**
 * A RESTORE is a cold start wearing a warm session's clothes. `loadvm` stops
 * the guest, swaps its RAM out from under the encoder and starts it again;
 * measured on the sim's editor journey, frame #1 lands seconds after the POST
 * settles. Spending RELIVE_KEYFRAME_WAIT_MS there guaranteed the FIRST
 * post-restore attempt was abandoned at 3 s and the ladder then walked
 * 250/500/1000/2000 ms of backoff on top — the "still mid-stream.recover up to
 * ~17 s after the click" the visitor-sim journey notes. The station was never
 * broken; the budget was.
 */
const RESTORE_KEYFRAME_WAIT_MS = 12000;

/**
 * How long THIS attempt may wait for frame #1.
 *
 * A restore outranks "live": `markWarm()` is also withheld for it in
 * useStreamhostSession, because `warm` lets abr.ts judge the session on
 * transport-ready + FIRST_FRAME_GRACE_MS, and during a loadvm that means
 * dropStaleSession('stream-stalled') fires against a guest that is simply still
 * being restored.
 */
export function keyframeWaitMs({ restore, live }: { restore: boolean; live: boolean }): number {
  if (restore) return RESTORE_KEYFRAME_WAIT_MS;
  return live ? RELIVE_KEYFRAME_WAIT_MS : KEYFRAME_WAIT_MS;
}
/** Unexpected-loss retry delays; attempt 1 uses index 0. */
export const RETRY_BACKOFF_MS = [600, 1500, 3000, 6000];
/** Restore delays: the host is EXPECTED to be briefly unavailable. */
export const RESTORE_BACKOFF_MS = [250, 500, 1000, 2000];

/**
 * The reason token the keyframe watchdog spends an attempt with.
 *
 * A CONSTANT rather than a literal at the call site, because two places now
 * depend on it meaning the same thing: `useStreamhostSession`'s watchdog
 * writes it, and `sessionTelemetry` recognises it to emit
 * `stream.keyframe.timeout` — the client has no keyframe REQUEST channel to
 * instrument (the daemon forces an IDR on subscribe and runs a heartbeat), so
 * the keyframe WAIT expiring is the only keyframe event a browser can
 * honestly report. A string literal in two files would be a coupling nobody
 * could see; this one fails to compile.
 */
export const RETRY_REASON_NO_KEYFRAME = 'no keyframe within budget';

/** How fetchSignal words the server's "this copy is no longer yours" (signal_route.py). */
const SIGNAL_GONE = 'signal 410';
/** … and "it is somebody else's turn at the station" (capacity.py). */
const SIGNAL_TAKEN = 'signal 423';
export const GONE_MESSAGE = 'this machine went back to the museum';

/** What the visitor is told once the budget is spent. */
export function giveUpMessage(reason: string, liveReached: boolean): string {
  if (reason.includes(SIGNAL_GONE)) return GONE_MESSAGE;
  if (reason.includes(SIGNAL_TAKEN)) return 'it is not your turn at this machine right now';
  return liveReached
    ? 'lost the connection to this tile — tap Reconnect to try again'
    : 'timed out negotiating tile stream (poster fallback)';
}

export interface RetryVerdict {
  /** The attempt number to act on and to LOG — never above `limit`. */
  attempt: number;
  limit: number;
  /** The budget is spent: stop retrying and show a terminal state. */
  exhausted: boolean;
}

export function retryLimit(liveReached: boolean): number {
  return liveReached ? MAX_RELIVE_ATTEMPTS : MAX_COLD_ATTEMPTS;
}

/**
 * Consume one attempt from the applicable budget.
 *
 * `attempt` is CLAMPED to the limit, so `attempt=8/4` can no longer be printed:
 * the log tells the truth about the budget or the budget is wrong.
 *
 * A visitor's own copy that has gone back does not return however often one
 * asks, so its 410 spends the whole budget at once.
 */
export function consumeRetry(prevAttempt: number, liveReached: boolean, reason = ''): RetryVerdict {
  const limit = retryLimit(liveReached);
  const raw = Math.max(0, prevAttempt) + 1;
  if (reason.includes(SIGNAL_GONE)) return { attempt: limit, limit, exhausted: true };
  return { attempt: Math.min(raw, limit), limit, exhausted: raw >= limit };
}
