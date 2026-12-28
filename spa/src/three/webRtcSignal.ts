// The signal document as the WebRTC fallback reads it, and what a lost input asks.

export interface WebRtcSignal {
  offerUrl: string;
  iceServers?: RTCIceServer[];
  jitterBufferTargetMs?: number;
}

interface SignalDocument {
  webrtc?: WebRtcSignal;
  /** The session ticket the serving plane minted for this connect (the same
   *  `/wt/<exp>.<nonce>.<sig>` the WebTransport client uses as its path). On the
   *  fallback it becomes the first message on the reliable input channel so the
   *  daemon can verify an unticketed peer cannot inject input (empty on a
   *  keyless LAN station, where the daemon's ticket gate is inert). */
  path?: string;
}

export interface AnswerDocument {
  type?: RTCSdpType;
  sdp?: string;
}

export const ticketOf = (doc: SignalDocument) => (typeof doc.path === 'string' ? doc.path : '');

export async function fetchWebRtcSignal(endpoint: string): Promise<SignalDocument> {
  const res = await fetch(endpoint, { cache: 'no-store' });
  if (!res.ok) throw new Error(`signal ${res.status}`);
  return await res.json() as SignalDocument;
}

const RENEW_MS = 5_000;

/** A new ticket for a new connection: a ticket lives for minutes, a page for
 *  hours. `refused` is the server's own no (a turn that ended, a copy that is
 *  gone); null is no answer yet, as from a machine that is restarting. */
export async function renewTicket(endpoint: string): Promise<{ ticket: string } | 'refused' | null> {
  let late = 0;
  const timeout = new Promise<null>((resolve) => { late = window.setTimeout(() => resolve(null), RENEW_MS); });
  const answer = fetchWebRtcSignal(endpoint).then(
    (doc) => ({ ticket: ticketOf(doc) }),
    (error) => (/signal 4\d\d/.test(String(error)) ? 'refused' as const : null),
  );
  try { return await Promise.race([answer, timeout]); } finally { window.clearTimeout(late); }
}

const SHORT_MS = 10_000;
const SHORT_LOSSES = 3;

/** Whether an input the server closed is worth a new connection. It is after a
 *  restart of the machine; a server that closes every input at once would have
 *  the picture reconnect for ever. */
export class InputLosses {
  private openedAt = 0;
  private short = 0;

  opened(now = performance.now()) { this.openedAt = now; }

  worthAnother(now = performance.now()): boolean {
    this.short = now - this.openedAt < SHORT_MS ? this.short + 1 : 0;
    return this.short <= SHORT_LOSSES;
  }
}
