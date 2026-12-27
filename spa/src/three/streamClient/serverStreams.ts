// ============================================================================
//  serverStreams — SAFARI STOPS TAKING THE SERVER'S STREAMS AFTER 16 MiB.
//  ---------------------------------------------------------------------------
//  The daemon sends each picture, sound packet and parameter record on a stream
//  of its own. Safari does not extend the connection's receive window past 16 MiB
//  when the data came in many streams (WebKit bug 317084, no fix): on win311 the
//  picture froze after some two minutes of use, while pings and moves went on.
//
//  So a WebKit browser asks for ONE stream that carries every record, each with
//  its length in front (daemon: transport/wire.rs). An older daemon ignores the
//  request and answers with many streams, which this client still reads. For
//  that, and for whatever else may stop them, the silence itself is watched: the
//  daemon sends a record every second, even from a still machine.
// ============================================================================

import type { StreamClient } from '../streamClient';
import { ByteReader } from './byteReader';
import { IS_WEBKIT } from './constants';
import { STREAMS_STOPPED } from './closeReason';
import { isVisible } from './resumeSignals';

/** No record is larger; a length past it means the framing is lost. */
const MAX_RECORD = 64 << 20;
/** This long without a record, while datagrams still come, is a stop. */
const STREAMS_QUIET_MS = 3000;

export function oneStreamUrl(url: string, webkit = IS_WEBKIT): string {
  if (!webkit) return url;
  return `${url}${url.includes('?') ? '&' : '?'}streams=one`;
}

type Handle = (record: ByteReader, kind: number | null) => Promise<void>;

/** Reads the one stream to its end, handing on each record in order. */
export async function readOneStream(client: StreamClient, br: ByteReader, handle: Handle) {
  const { wt } = client;
  for (;;) {
    const size = await br.readU32LE();
    if (size === null || client.disposed || client.wt !== wt) return;
    if (size > MAX_RECORD) throw new Error(`record of ${size} bytes`);
    const bytes = await br.readBytes(size);
    if (!bytes || client.disposed || client.wt !== wt) return;
    // Counted as the stream it would have been: watchdogs read these.
    client.uniStreamsSeen += 1;
    client.totalUniStreamsSeen += 1;
    client.lastUniStreamAt = performance.now();
    client.lastServerDataAt = client.lastUniStreamAt;
    const record = ByteReader.of(bytes);
    try {
      await handle(record, await record.readU8());
    } catch (e) {
      client.stats.lastError = `record: ${String(e)}`; // the next one stands on its own
    }
  }
}

type Watched = Pick<StreamClient, 'wt' | 'wtReady' | 'lastUniStreamAt' | 'lastServerDataAt' | 'dropStaleSession'>;

/** Ends the session, and says so, when the server's streams have stopped. */
export function streamsStopped(client: Watched, now: number, webkit = IS_WEBKIT): boolean {
  if (!webkit || !client.wt || !client.wtReady || client.lastUniStreamAt <= 0 || !isVisible()) return false;
  // Both clocks: after a sleep neither has moved, and that is no stop.
  if (now - client.lastUniStreamAt < STREAMS_QUIET_MS) return false;
  if (client.lastServerDataAt - client.lastUniStreamAt < STREAMS_QUIET_MS - 1000) return false;
  client.dropStaleSession('stream-stalled', STREAMS_STOPPED);
  return true;
}
