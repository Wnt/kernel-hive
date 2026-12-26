// ============================================================================
//  inputAck — DO THE KEYS AND CLICKS ARRIVE?
//  ---------------------------------------------------------------------------
//  Keys, buttons and the wheel each ride a stream the BROWSER opens; moves ride
//  datagrams and the picture rides streams the server opens. In one Safari 27.2
//  visit (2026-12-25) none of the browser's streams reached the daemon in 14
//  connections, while picture and moves were fine: a machine that looks alive
//  and answers nothing. Writes resolve all the same, so only the daemon can tell.
//
//  KIND_PARAMS subtype 4 carries a bit per class whose stream has arrived. The
//  daemon sends it once at the start with no bits, which says "I acknowledge",
//  and again for each stream. A daemon that never speaks of it (older, or a
//  session that may only watch) is never judged. The records ride independent
//  streams and may overtake each other, so the bits only ever add up.
// ============================================================================

import type { StreamClient } from '../streamClient';
import { INPUT_CLASSES } from './constants';
import { logClientEvent } from '../clientDebug';
import { isVisible } from './resumeSignals';
import { transportRoute } from '../transportRoute';
import { INPUT_LOST } from './closeReason';

/** From the later of "streams opened" and "daemon acknowledges" to the verdict. */
export const INPUT_ACK_MS = 2500;
const ALL = INPUT_CLASSES.reduce((bits, tag) => bits | (1 << tag), 0);

interface Watch { wt: WebTransport; opened: boolean; acked: number | null; timer: number }
const watches = new WeakMap<StreamClient, Watch>();

function watchOf(client: StreamClient): Watch | null {
  const { wt } = client;
  if (!wt) return null;
  let watch = watches.get(client);
  if (!watch || watch.wt !== wt) {
    if (watch) clearTimeout(watch.timer);
    watch = { wt, opened: false, acked: null, timer: 0 };
    watches.set(client, watch);
  }
  return watch;
}

function judge(client: StreamClient, watch: Watch) {
  if (client.disposed || client.transportDown || client.wt !== watch.wt) return;
  if (watch.acked === null || watch.acked === ALL) return;
  // Only worth a verdict while the page can act on it, and while it is looked at.
  if (!transportRoute.canMove) return;
  if (!isVisible()) { arm(client, watch); return; }
  logClientEvent('input-lost', inputContext(client));
  client.dropStaleSession('input-lost', INPUT_LOST);
}

function arm(client: StreamClient, watch: Watch) {
  if (!watch.opened || watch.acked === null) return;
  clearTimeout(watch.timer);
  watch.timer = window.setTimeout(() => judge(client, watch), INPUT_ACK_MS);
}

/** This client has begun to open its input streams. */
export function inputOpened(client: StreamClient) {
  const watch = watchOf(client);
  if (!watch) return;
  watch.opened = true;
  arm(client, watch);
}

/** The daemon says which input streams it has. */
export function inputAcked(client: StreamClient, bits: number) {
  const watch = watchOf(client);
  if (!watch) return;
  const first = watch.acked === null;
  watch.acked = (watch.acked ?? 0) | (bits & ALL);
  if (watch.acked === ALL) clearTimeout(watch.timer);
  else if (first) arm(client, watch);
}

const count = (bits: number) => INPUT_CLASSES.filter((tag) => bits & (1 << tag)).length;

/** For the log: streams opened here, streams the daemon has (`-`: it never says). */
export function inputContext(client: StreamClient): string {
  const acked = watches.get(client)?.acked ?? null;
  return `inputOpened=${client.inputWriters.size} inputAcked=${acked === null ? '-' : count(acked)}`;
}
