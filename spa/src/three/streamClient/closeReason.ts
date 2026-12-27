// ============================================================================
//  closeReason — WHY a WebTransport session ended, in one log line.
//  ---------------------------------------------------------------------------
//  `String(error)` is "WebTransportError" in Safari and nothing more, which is
//  all the log had for nine drops in 75 s. The object also says whether the
//  session or a stream failed and with what code; next to it go the session's
//  age and how long the server had been silent, which tell an idle timeout from
//  a sudden close. The daemon writes its own half on `SESSION_ENDED`.
//  Never an address: a message is cut short and URLs and addresses taken out.
// ============================================================================

/** What `onState` says first when an OPEN session was closed with an error. */
export const CLOSED_PREFIX = 'closed: ';
/** What it says when the daemon never got this browser's input streams. */
export const INPUT_LOST = 'keys and clicks do not arrive';
/** … and when nothing the server sends as a stream comes in any more. */
export const STREAMS_STOPPED = 'the picture stopped arriving';

/** … when this browser has a decoder that refuses the video (a prefix) … */
export const NO_DECODE = "this browser does not decode the machine's video";
/** … when the signal came but no WebTransport session opened … */
export const UNOPENED_PREFIX = 'not opened: ';
/** … and when the attempt got no answer at all, as where a network drops UDP. */
export const NO_ANSWER = `${UNOPENED_PREFIX}no answer`;

const MAX_TEXT = 120;

function tidy(text: unknown): string {
  return String(text ?? '')
    .replace(/\b\w+:\/\/\S+/g, '<url>')
    .replace(/\b\d{1,3}(\.\d{1,3}){3}(:\d+)?\b/g, '<addr>')
    .replace(/\[?\b[0-9a-f]{0,4}(:[0-9a-f]{0,4}){3,7}\]?(:\d+)?/gi, '<addr>')
    .replace(/\s+/g, ' ').trim().slice(0, MAX_TEXT);
}

export function describeCloseError(error: unknown): string {
  const e = (error ?? {}) as { name?: string; message?: string; source?: string; streamErrorCode?: number | null };
  return `${tidy(e.name) || 'error'} source=${tidy(e.source) || '-'} code=${e.streamErrorCode ?? '-'} msg="${tidy(e.message ?? error)}"`;
}

export function describeCleanClose(info: { closeCode?: number; reason?: string } | undefined): string {
  return `code=${info?.closeCode ?? '-'} reason="${tidy(info?.reason)}"`;
}

/** The session around the close, as whole milliseconds and counts. */
export function closeContext(s: {
  now: number; readyAt: number; lastDataAt: number; streams: number; rttMs: number | null;
}): string {
  const silent = s.lastDataAt > 0 ? Math.round(s.now - s.lastDataAt) : '-';
  return `ageMs=${Math.round(s.now - s.readyAt)} silentMs=${silent} streams=${s.streams} rttMs=${s.rttMs === null ? '-' : Math.round(s.rttMs)}`;
}
