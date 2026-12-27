// ============================================================================
//  streamClient/transport — WebTransport(QUIC) session lifecycle for StreamClient:
//  connect + signaling capability probe, the incoming datagram/uni-stream read
//  loops, the Firefox poisoned-session watchdog + silent rebuild, per-stream
//  demux, and the soft stale-session drop.
//  ---------------------------------------------------------------------------
//  These are `this`-typed implementation functions for StreamClient methods,
//  split out of the god-module purely for file size; the bodies are lifted
//  verbatim and operate on the SAME StreamClient instance (no state moved).
// ============================================================================

import type { StreamClient } from '../streamClient';
import { ByteReader } from './byteReader';
import { fetchSignal } from './signal';
import { logClientEvent, flushNow } from '../clientDebug';
import { noteTransportClosed } from './analyticsEvents';
import { setTransportFacts, clearTransportFacts } from './transportFacts';
import { openDatagramWriter, type DatagramDuplexLike } from './datagramWriter';
import { endVitals } from './vitals';
import { oneStreamUrl, readOneStream } from './serverStreams';
import { inputContext, inputOpened } from './inputAck';
import {
  CLOSED_PREFIX, NO_ANSWER, NO_DECODE, UNOPENED_PREFIX, closeContext, describeCleanClose, describeCloseError,
} from './closeReason';
import { transportRoute } from '../transportRoute';

/** How long WebTransport may sit in `ready` before we record the silence as
 *  evidence. Chrome gives up on a blackholed QUIC handshake at its own idle
 *  timeout (~4 s measured), so this sits BELOW that: above it the row would
 *  never be written on the very networks it exists to describe. Still well
 *  above a healthy handshake, which completes in well under a second. */
const CONNECT_STALL_MS = 3000;
/** … and how long before a page that never had a session tries another path. */
const NO_ANSWER_MS = 5000;
import {
  INPUT_CLASSES,
  KIND_VIDEO,
  KIND_AUDIO,
  KIND_PARAMS,
  KIND_ONE,
  T_PING,
  IS_FIREFOX,
  IS_FIREFOX_ANDROID,
  FF_STALL_CHECK_MS,
  FF_STALL_QUIET_MS,
  FF_STALL_MAX_STREAMS,
  FF_STALL_MAX_REBUILDS,
} from './constants';

export async function connectImpl(this: StreamClient): Promise<void> {
  this.wtReady = false;
  this.transportDown = false;
  this.lastServerDataAt = 0;
  this.exitReason = null;
  this.consecutivePingTimeouts = 0;
  // Missing WebCodecs is terminal. Do not fetch signaling, open WebTransport,
  // arm watchdogs, or enter a retry loop: none of those can add a decoder.
  if (this.decoderUnsupportedReason) {
    this.emitNoVideo('capability');
    this.setState(false, this.stats.lastError);
    return;
  }
  // Fire the HW-decode capability probe early (result usually lands well
  // before the first keyframe needs a decoder). Any failure => software path.
  // Firefox: skip the probe entirely — its isConfigSupported answers are
  // untrustworthy (Bugzilla 1918769); pickAccel() forces 'no-preference'.
  if (IS_FIREFOX) this.hwDecodeOk = false;
  if (this.hwDecodeOk === null) {
    try {
      void VideoDecoder.isConfigSupported({
        codec: 'avc1.42e01e', optimizeForLatency: true, hardwareAcceleration: 'prefer-hardware',
      }).then((s) => { if (this.hwDecodeOk === null) this.hwDecodeOk = !!s.supported; })
        .catch(() => { if (this.hwDecodeOk === null) this.hwDecodeOk = false; });
    } catch { this.hwDecodeOk = false; }
  }
  let opening = false;
  try {
    const sig = await fetchSignal(this.cfg.signalEndpoint);
    if (this.disposed) return;
    this.wireVersion = sig.wireVersion;
    this.signalVideo = sig.video ?? null;
    this.serverMaxUdpPayloadSize = sig.quic?.maxUdpPayloadSize ?? null;
    this.serverMtuDiscovery = sig.quic?.mtuDiscovery ?? null;
    // GO-LIVE FIX (Section 3.4): a High-profile Annex-B stream is silently
    // rejected by VideoDecoder.configure if we pin baseline avc1.42e01e. Use
    // the codec advertised in signaling.video.codec; fall back to baseline so
    // an old server / new client stays compatible.
    if (sig.video?.codec) { this.desiredCodec = sig.video.codec; }

    // Ask WebCodecs about the exact codec advertised by this station before
    // opening WebTransport. A definitive `supported:false` is terminal; a
    // rejected probe is inconclusive and falls through to configure(), whose
    // existing error path remains authoritative.
    if (sig.video?.codec && typeof VideoDecoder.isConfigSupported === 'function') {
      try {
        const support = await VideoDecoder.isConfigSupported({
          codec: sig.video.codec,
          ...(sig.video.width ? { codedWidth: sig.video.width } : {}),
          ...(sig.video.height ? { codedHeight: sig.video.height } : {}),
          optimizeForLatency: true,
          hardwareAcceleration: 'no-preference',
        });
        if (!support.supported) {
          this.decoderUnsupportedReason = 'codec-unsupported';
          this.banner = 'decoder-unsupported';
          this.stats.lastError = `${NO_DECODE} (${sig.video.codec})`;
          logClientEvent('decoder-unsupported', `codec=${sig.video.codec}`);
          this.emitNoVideo('capability');
          this.setState(false, this.stats.lastError);
          return;
        }
      } catch { /* inconclusive probe; configure() will provide the real result */ }
    }

    opening = true;
    const wt = new WebTransport(oneStreamUrl(sig.url), {
      serverCertificateHashes: [{ algorithm: 'sha-256', value: sig.certHash }],
      // Prefer latency over throughput for the client→server direction (spec
      // hint; UAs without the knob simply ignore it).
      congestionControl: 'low-latency',
    });
    this.wt = wt;
    // `closed` REJECTS whenever `ready` rejects, and the real closed-handler is
    // attached only at the END of this function — so a refused handshake, or a
    // throw anywhere between `ready` settling and that handler (Safari 26's
    // missing `datagrams.writable` was one), left `closed` rejecting with
    // nobody listening: iOS Safari session 37ec6b3c logged a bare
    // `unhandled-rejection WebTransportError` with an empty stack. Absorb it
    // here; the handler below still sees the same promise and does its work.
    void wt.closed.catch(() => { /* reported by the handler below or by the connect catch */ });
    // FIREFOX DELIVERY-RACE FIX (primary): attach the incoming uni-stream +
    // datagram readers BEFORE awaiting `ready`. Firefox 151 PERMANENTLY stops
    // surfacing server-opened incoming uni-streams to JS when any arrive
    // before the reader attaches — and our server primes the cached key AU
    // the instant it accepts the session, so it always races JS. Measured on
    // CT950 (10 sessions each): pre-ready attach 10/10 healthy; attach right
    // after `ready` 6/10; attach after the input-stream opens (the OLD order
    // here) 0/10. Chrome is indifferent to the order (3/3 healthy pre-ready).
    this.uniStreamsSeen = 0;
    this.lastUniStreamAt = 0;
    this.sessionReadyAt = performance.now();
    void this.readDatagrams(wt);
    void this.readIncomingStreams(wt);
    // CONNECT-STALL WATCHDOG. `wt.ready` REJECTS on a refused connection — but on
    // a network that silently blackholes UDP/443 (a corporate or captive
    // network, exactly where this was first reported) QUIC gets no answer at
    // all and this await simply never settles: no throw, no `wt-close`, no
    // telemetry, forever. The session then looks identical to "the visitor is
    // just sitting there". Emit one row while it is still hanging so the
    // silence itself becomes evidence. The await itself is cut short only while
    // the page has another path to try (transportRoute.ts).
    const stallTimer = window.setTimeout(() => {
      logClientEvent(
        'connect-stalled',
        `WebTransport ready has not settled after ${CONNECT_STALL_MS}ms — QUIC may be blocked; codec=${sig.video?.codec ?? '(default)'}, wire=v${sig.wireVersion}`,
      );
      flushNow();
    }, CONNECT_STALL_MS);
    let answerTimer = 0;
    try {
      await (transportRoute.untried ? Promise.race([wt.ready, new Promise<never>((_, reject) => {
        answerTimer = window.setTimeout(() => {
          // It may still open one day; nobody is waiting for it then.
          void wt.ready.then(() => wt.close()).catch(() => { /* it never did */ });
          reject(new Error(NO_ANSWER));
        }, NO_ANSWER_MS);
      })]) : wt.ready);
    } finally {
      clearTimeout(stallTimer);
      clearTimeout(answerTimer);
    }
    transportRoute.opened();
    if (this.disposed) { try { wt.close(); } catch { /* noop */ } return; }
    this.wtReady = true;
    this.sessionReadyAt = performance.now();
    // The outgoing datagram writer, on whichever datagram API this browser
    // has (`datagramWriter.ts`: spec `createWritable()` on Safari 26, legacy
    // `writable` on Chromium). Opened BEFORE the facts and the `connect` row
    // so both can say which shape was used — and so a UA with neither fails
    // here, inside the try, as a connect failure that names the cause.
    const dgOpened = openDatagramWriter(wt.datagrams as DatagramDuplexLike);
    this.dgWriter = dgOpened.writer;
    // The transport hop's own identity and characteristics, for the sampled
    // `input.wire` span (`transportFacts.ts`). Recorded here, once `ready`
    // has settled, because before that there is no connection to describe and
    // `getStats()` has nothing to report. Never throws: a UA without
    // `getStats` records that fact and carries the endpoint alone.
    if (!this.cfg.aside) try { setTransportFacts(sig.url, wt, () => this.lastRtt, dgOpened.facts); } catch { /* instrumentation never breaks a connect */ }
    this.armNoVideoTelemetry();
    // Belt-and-braces: if a session still comes up poisoned (the pre-ready
    // attach lost an unknown variant of the race), detect + rebuild it.
    if (IS_FIREFOX) this.armFfStallWatchdog(wt);

    this.setState(true, '-');
    logClientEvent('connect', `transport ok, codec=${sig.video?.codec ?? '(default)'}, wire=v${sig.wireVersion}, maxUdpPayload=${this.serverMaxUdpPayloadSize ?? 'unknown'}, mtud=${this.serverMtuDiscovery ?? 'unknown'}, dgApi=${dgOpened.facts.api}, dgMaxAgeOn=${dgOpened.facts.maxAgeOn}`);

    // Reliable input: PER-TYPE QUIC streams (HOL avoidance). Open ONE client-
    // opened unidirectional reliable stream per input CLASS, each led by its
    // 1-byte class tag, then reused for every length-prefixed record of that
    // class. Separate streams mean a lost/retransmitted mouse-button record can't
    // stall a keypress. The server's accept_uni router reads the tag and demuxes
    // to input::handle. Opened eagerly here (before any input can be sent) so the
    // synchronous send* methods just look up a ready writer.
    inputOpened(this);
    for (const tag of INPUT_CLASSES) {
      try {
        const s = await wt.createUnidirectionalStream();
        const w = s.getWriter() as WritableStreamDefaultWriter<Uint8Array>;
        await w.write(new Uint8Array([tag])); // class-tag prefix (once per stream)
        if (this.disposed) { try { void w.close().catch(() => { /* session gone */ }); } catch { /* noop */ } break; }
        this.inputWriters.set(tag, w);
      } catch (e) {
        this.stats.lastError = `input-stream ${tag}: ${String(e)}`;
      }
    }

    // (Datagram + incoming-stream readers were attached PRE-ready above —
    // the Firefox delivery-race fix; the input writers below can wait.)

    // Surface a clean teardown if the session closes underneath us. A RESOLVED
    // `closed` promise = the server closed cleanly (service stopped) → 'server-
    // finished'; a REJECTED one = a QUIC/transport error → 'transport-down'.
    // `this.wt === wt` guards a session we already replaced ourselves (poisoned-
    // session rebuild) from reporting its own teardown as a drop.
    const around = () => `${inputContext(this)} ${closeContext({
      now: performance.now(), readyAt: this.sessionReadyAt, lastDataAt: this.lastServerDataAt,
      streams: this.uniStreamsSeen, rttMs: this.lastRtt,
    })}`;
    void wt.closed
      .then((info) => { if (!this.disposed && this.wt === wt && !this.transportDown) { this.wtReady = false; this.transportDown = true; this.exitReason = 'server-finished'; noteTransportClosed('server-finished', this.stationId); logClientEvent('wt-close', `clean close (server-finished) ${describeCleanClose(info)} ${around()}`); this.setState(false, 'session closed'); } })
      .catch((e) => { if (!this.disposed && this.wt === wt && !this.transportDown) { this.wtReady = false; this.transportDown = true; this.exitReason = 'transport-down'; noteTransportClosed('transport-down', this.stationId); logClientEvent('wt-close', `transport error: ${describeCloseError(e)} ${around()}`); this.setState(false, `${CLOSED_PREFIX}${String(e)}`); } });
  } catch (e) {
    // A session that reached `ready` and then failed in this function is ours
    // to close: dispose() only closes a transport it saw `wtReady` for, and
    // the line below clears that. Without this, Safari's four failed attempts
    // each left a live QUIC session open behind the poster.
    if (this.wtReady && this.wt) { try { this.wt.close(); } catch { /* already gone */ } }
    const unopened = opening && !this.wtReady;
    this.wtReady = false;
    this.stats.lastError = (e as Error)?.message === NO_ANSWER ? NO_ANSWER
      : `${unopened ? UNOPENED_PREFIX : 'connect: '}${String(e)}`;
    this.exitReason = 'transport-down';
    // The THIRD term a WebTransport session can end on, and the one with no
    // session to close: connect() threw before `ready` ever settled. Named
    // apart from 'transport-down' because they are different faults — one is a
    // link that died, the other is a link that never opened.
    noteTransportClosed('connect-failed', this.stationId);
    logClientEvent('wt-close', `connect failed: ${describeCloseError(e)}`);
    this.setState(false, this.stats.lastError);
  }
}

// ---- liveness / RTT ping (type-9 datagram) --------------------------------
/**
 * SERIALISED: the ABR loop asks every 100 ms but a ping waits `timeoutMs`, so
 * the old code kept up to six in flight and could bank three "consecutive
 * timeouts" ~800 ms into a single hiccup. One at a time makes a strike mean a
 * whole ping interval, and makes the strike count a real elapsed time.
 */
export async function pingRttImpl(this: StreamClient, timeoutMs = 500): Promise<number | null> {
  if (!this.dgWriter || this.disposed || this.pingInFlight) return null;
  this.pingInFlight = true;
  try {
    const seq = this.pingSeq++ >>> 0;
    const b = new Uint8Array(5); b[0] = T_PING;
    new DataView(b.buffer).setUint32(1, seq, true);
    const t0 = performance.now();
    const echoed = new Promise<number>((res) => this.pingWaiters.set(seq, res));
    this.writeDatagram(b);
    const t1 = await Promise.race([
      echoed,
      new Promise<number>((r) => setTimeout(() => r(-1), timeoutMs)),
    ]);
    this.pingWaiters.delete(seq);
    if (t1 > 0) {
      this.lastRtt = t1 - t0;
      this.consecutivePingTimeouts = 0;
      return this.lastRtt;
    }
    // A LOST ECHO IS NOT A LOST TILE. The ping is a datagram (droppable) raced
    // against a setTimeout on a main thread that six decoders can starve, so
    // strikes alone never tear the transport down any more — the session is
    // dropped only once the server has also gone COMPLETELY silent for
    // liveness.SILENCE_MS. Real hard closes still land instantly via
    // `transportDown` (transport.ts wt.closed).
    this.consecutivePingTimeouts++;
    if (!this.transportDown && this.liveness() === 'lost') {
      this.dropStaleSession(
        'ping-timeout',
        `tile silent for ${Math.round(this.msSinceServerData() ?? 0)}ms (${this.consecutivePingTimeouts} unanswered pings)`,
      );
    }
    return null;
  } finally {
    this.pingInFlight = false;
  }
}

// ---- incoming datagrams (RTT echoes) -------------------------------------
export async function readDatagramsImpl(this: StreamClient, wt: WebTransport) {
  try {
    const r = (wt.datagrams.readable as ReadableStream<Uint8Array>).getReader();
    for (;;) {
      const { value, done } = await r.read();
      if (done || this.disposed || this.wt !== wt) break;
      this.datagramsSeen++;
      // PROOF OF LIFE (liveness.ts): any datagram at all, echo or not.
      this.lastServerDataAt = performance.now();
      if (value && value.length >= 5 && value[0] === T_PING) {
        const seq = (value[1] | (value[2] << 8) | (value[3] << 16) | (value[4] << 24)) >>> 0;
        const w = this.pingWaiters.get(seq);
        if (w) { w(performance.now()); this.pingWaiters.delete(seq); }
      }
    }
  } catch { /* stream gone */ }
}

// ---- incoming uni-streams (video AUs, and audio when tagged) -------------
export async function readIncomingStreamsImpl(this: StreamClient, wt: WebTransport) {
  try {
    const streams = wt.incomingUnidirectionalStreams.getReader();
    for (;;) {
      const { value, done } = await streams.read();
      if (done || this.disposed || this.wt !== wt) break;
      // Feed the poisoned-session watchdog: every accepted stream counts.
      this.uniStreamsSeen++;
      this.totalUniStreamsSeen++;
      this.lastUniStreamAt = performance.now();
      // PROOF OF LIFE (liveness.ts): a stream arriving outranks a lost echo.
      this.lastServerDataAt = this.lastUniStreamAt;
      // Each stream is handled independently so a slow audio stream can't stall
      // per-frame video streams (and vice-versa).
      void this.handleStream(value as unknown as ReadableStream<Uint8Array>);
    }
  } catch { /* accept loop gone */ }
}

// ---- Firefox poisoned-session watchdog + silent rebuild -------------------
/** Arm the per-session delivery watchdog. Disarms itself as soon as the
 *  session proves healthy (> FF_STALL_MAX_STREAMS streams accepted) or the
 *  session is replaced/disposed; fires rebuildPoisonedSession() when the
 *  incoming uni-stream feed is silent past FF_STALL_QUIET_MS with at most
 *  FF_STALL_MAX_STREAMS streams ever delivered (the primed key AU + slack). */
export function armFfStallWatchdogImpl(this: StreamClient, wt: WebTransport) {
  if (this.ffStallTimer) { clearInterval(this.ffStallTimer); this.ffStallTimer = 0; }
  this.ffStallTimer = window.setInterval(() => {
    if (this.disposed || this.wt !== wt) {
      clearInterval(this.ffStallTimer); this.ffStallTimer = 0;
      return;
    }
    if (this.uniStreamsSeen > FF_STALL_MAX_STREAMS) {
      // Healthy session — delivery works; the startup race decided in our favor.
      clearInterval(this.ffStallTimer); this.ffStallTimer = 0;
      return;
    }
    const quietSince = Math.max(this.lastUniStreamAt, this.sessionReadyAt);
    if (performance.now() - quietSince >= FF_STALL_QUIET_MS) {
      clearInterval(this.ffStallTimer); this.ffStallTimer = 0;
      this.rebuildPoisonedSession(wt);
    }
  }, FF_STALL_CHECK_MS);
}

/** Tear down a session whose incoming uni-stream delivery is dead and connect
 *  a fresh one, WITHOUT surfacing a disconnect (the decoder + UI state carry
 *  over; the new session re-primes a key AU and painting resumes). */
export function rebuildPoisonedSessionImpl(this: StreamClient, oldWt: WebTransport) {
  if (this.disposed || this.wt !== oldWt) return;
  const maxRebuilds = FF_STALL_MAX_REBUILDS;
  if (this.sessionRebuilds >= maxRebuilds) {
    logClientEvent(
      'ff-session-giveup',
      `incoming video delivery still stalled (${this.uniStreamsSeen} current streams, ${this.totalUniStreamsSeen} total, framesRecv=${this.stats.framesRecv}) — rebuild budget ${this.sessionRebuilds}/${maxRebuilds} exhausted`,
    );
    return;
  }
  this.sessionRebuilds++;
  logClientEvent(
    'ff-session-rebuild',
    `incoming video delivery stalled (${this.uniStreamsSeen} current streams, ${this.totalUniStreamsSeen} total, framesRecv=${this.stats.framesRecv}) — rebuild ${this.sessionRebuilds}/${maxRebuilds}`,
  );
  // Detach FIRST so the old session's closed-handlers and read loops see
  // `this.wt !== oldWt` and no-op instead of reporting a drop.
  this.wt = null;
  this.wtReady = false;
  try { void this.dgWriter?.close().catch(() => { /* session gone */ }); } catch { /* noop */ }
  this.dgWriter = null;
  for (const w of this.inputWriters.values()) {
    try { void w.close().catch(() => { /* session gone */ }); } catch { /* noop */ }
  }
  this.inputWriters.clear();
  try { oldWt.close(); } catch { /* noop */ }
  void this.connect();
}

/** One record: what a stream carries, or a part of the one stream. */
async function handleRecord(client: StreamClient, br: ByteReader, kind: number | null) {
  if (kind === KIND_VIDEO) {
    client.feedVideoAU(await br.readToEnd());
  } else if (kind === KIND_AUDIO) {
    await client.audioPlayer.handleStream(br);
  } else if (kind === KIND_PARAMS) {
    await client.handleParamsStream(br);
  } else {
    await br.readToEnd(); // unknown kind → drain + drop
  }
}

export async function handleStreamImpl(this: StreamClient, rs: ReadableStream<Uint8Array>) {
  try {
    if (this.wireVersion < 2) {
      // Legacy: whole stream is one video AU (header + Annex-B).
      const reader = rs.getReader();
      const buf = await new ByteReader(reader).readToEnd();
      this.feedVideoAU(buf);
      return;
    }
    // Tagged: first byte selects the payload kind.
    const br = new ByteReader(rs.getReader());
    const kind = await br.readU8();
    if (kind === KIND_ONE) await readOneStream(this, br, (record, tag) => handleRecord(this, record, tag));
    else await handleRecord(this, br, kind);
  } catch (e) {
    this.stats.lastError = `stream: ${String(e)}`;
  }
}

/** Surface one terminal state for a transport that has become unusable even
 *  though Firefox/QUIC has not settled `wt.closed` yet. The React hook owns the
 *  retry and will dispose this client after receiving onState(false). */
export function dropStaleSessionImpl(this: StreamClient, reason: 'ping-timeout' | 'stream-stalled' | 'input-lost' | 'no-decode', detail: string) {
  if (this.disposed || this.transportDown || !this.wt) return;
  this.transportDown = true;
  this.exitReason = reason;
  this.banner = 'reconnecting';
  logClientEvent('wt-close', `${reason}: ${detail}`);
  this.setState(false, detail);
  try { this.wt.close(); } catch { /* already gone */ }
}

// ---- full client teardown (lifecycle plane) ------------------------------
/** Tear the client down: timers, lifecycle hooks, decoder, audio, writers and
 *  the transport itself. Lifted out of streamClient.ts for file size; it
 *  operates on the SAME instance and is the body of StreamClient.dispose(). */
export function disposeImpl(this: StreamClient): void {
  if (this.disposed) return;
  this.disposed = true;
  // capture BEFORE wtReady is cleared — it decides whether close() is safe
  const wtReadyForClose = this.wtReady;
  this.wtReady = false;
  // Stop the transport-stats poll and forget this connection, so a reconnect's
  // spans never carry the previous connection's RTT or id (transportFacts.ts).
  if (!this.cfg.aside) clearTransportFacts();
  // Flush the last vitals samples and forget this station's envelope. The
  // final minute before a session is torn down is the minute an investigation
  // wants most, and without this it dies in the tab with the client.
  if (!this.cfg.aside) endVitals();
  if (this.ffStallTimer) { clearInterval(this.ffStallTimer); this.ffStallTimer = 0; }
  if (this.noVideoTimer) { clearTimeout(this.noVideoTimer); this.noVideoTimer = 0; }
  if (this.lifecycleHooksInstalled) {
    window.removeEventListener('pagehide', this.onPageHide);
    document.removeEventListener('visibilitychange', this.onVisibilityChange);
    this.lifecycleHooksInstalled = false;
  }
  if (IS_FIREFOX_ANDROID) {
    const g = globalThis as typeof globalThis & {
      __kernelHiveStreamDebug?: () => Record<string, unknown>;
    };
    if (g.__kernelHiveStreamDebug === this.debugProbe) delete g.__kernelHiveStreamDebug;
  }
  this.setState(false, this.stats.lastError);
  try { this.videoDecoder?.close(); } catch { /* noop */ }
  this.videoDecoder = null;
  this.audioPlayer.dispose();
  try { void this.dgWriter?.close().catch(() => { /* session gone */ }); } catch { /* noop */ }
  this.dgWriter = null;
  for (const w of this.inputWriters.values()) {
    try { void w.close().catch(() => { /* session gone */ }); } catch { /* noop */ }
  }
  this.inputWriters.clear();
  this.pingWaiters.clear();
  this.submitTimes.clear();
  // Only close a transport that actually finished its opening handshake.
  // close()-ing one still connecting throws WebTransportError "close() is
  // called while connecting", which connectImpl's catch then reports as a
  // CONNECT FAILURE — turning our own teardown into a phantom fault and
  // costing the replacement attempt a whole extra retry cycle. connectImpl
  // holds its own reference and closes it the moment `ready` settles (it
  // rechecks `this.disposed` there), so nothing is leaked by waiting.
  if (wtReadyForClose) { try { this.wt?.close(); } catch { /* noop */ } }
  this.wt = null;
}
