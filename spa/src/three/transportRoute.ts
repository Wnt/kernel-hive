// ============================================================================
//  transportRoute — LEAVING A PRIMARY PATH THAT KEEPS DROPPING.
//  ---------------------------------------------------------------------------
//  `streamTransportSelect` asks what the browser CAN do. This remembers what it
//  turned out to be able to KEEP: Safari 27.2 opens a WebTransport session,
//  paints and takes input, and then closes it with a `WebTransportError` — nine
//  times in 75 s in one visit (2026-12-25), each one a frozen machine. Native
//  WebRTC carries the same picture, sound and input, so after repeated drops the
//  page moves there.
//
//  Page-wide and in memory. It can move at most twice in a page's life:
//      primary → fallback → primary-for-good (only if the fallback never works)
//  so the page cannot swing between the two paths.
//
//  WHAT COUNTS is only a session that was OPEN and was then torn down with an
//  error. A machine's own restart or reset gives at most one of those: what
//  follows it is a refused connect, a clean close or a wait for a keyframe, and
//  none of them count. Neither does anything while the page is hidden or the
//  device is offline, where every path would have dropped.
//
//  ONE loss is enough when the daemon says that this browser's keys and clicks
//  do not reach it (streamClient/inputAck.ts), or when the server's streams stop
//  while its datagrams still come (streamClient/serverStreams.ts).
//
//  So is a decoder that refuses the video: having `VideoDecoder` does not mean
//  it plays H.264. Firefox 164 for Android has one that answers every configure
//  with NotSupportedError, and native WebRTC plays the same picture there. That
//  move is for good: a machine that is taken, or asleep, fails the fallback too,
//  and going back to such a decoder would leave the page without a picture.
//
//  A PAGE THAT NEVER HAD A SESSION also moves: after two attempts that would not
//  open, or one with no answer. Its network, a proxy or the browser may refuse
//  WebTransport and still let WebRTC through. Once one has opened, a refusal is
//  the machine's and counts for nothing.
// ============================================================================

import { CLOSED_PREFIX, INPUT_LOST, NO_ANSWER, NO_DECODE, STREAMS_STOPPED, UNOPENED_PREFIX } from './streamClient/closeReason';

/** This many drops … */
const DROPS = 2;
/** … within this long, and the page changes path. */
const WINDOW_MS = 60_000;
/** How long the fallback may take to its first picture before we go back. */
export const FALLBACK_TRIAL_MS = 15_000;

export interface Loss {
  why: string;
  /** The visitor asked for a restore: the drop is expected. */
  restore: boolean;
  visible: boolean;
  online: boolean;
}

export class TransportRoute {
  private state: 'primary' | 'fallback' | 'fallback-for-good' | 'primary-for-good' = 'primary';
  private drops: number[] = [];
  private everOpened = false;

  /** True while repeated drops have moved this page to the fallback. */
  get moved(): boolean { return this.state === 'fallback' || this.state === 'fallback-for-good'; }

  /** The page may still leave the primary path. */
  get canMove(): boolean { return this.state === 'primary'; }

  /** No session has opened yet, and there is another path. */
  get untried(): boolean { return this.canMove && !this.everOpened; }

  /** A session opened: attempts that did not are forgotten. */
  opened() {
    if (!this.everOpened) this.drops = [];
    this.everOpened = true;
  }

  /** Records a lost session; true when this one moves the page. */
  lost({ why, restore, visible, online }: Loss, now = performance.now()): boolean {
    if (this.state !== 'primary') return false;
    if (restore || !visible || !online) return false;
    if (why.startsWith(NO_DECODE)) { this.state = 'fallback-for-good'; return true; }
    if (why === INPUT_LOST || why === STREAMS_STOPPED || (why === NO_ANSWER && !this.everOpened)) { this.state = 'fallback'; return true; }
    if (!why.startsWith(this.everOpened ? CLOSED_PREFIX : UNOPENED_PREFIX)) return false;
    this.drops = [...this.drops.filter((at) => now - at < WINDOW_MS), now];
    if (this.drops.length < DROPS) return false;
    this.state = 'fallback';
    return true;
  }

  /** The fallback never gave a picture; true when this sends the page back. */
  fallbackFailed(): boolean {
    if (this.state !== 'fallback') return false;
    this.state = 'primary-for-good';
    return true;
  }
}

export const transportRoute = new TransportRoute();
