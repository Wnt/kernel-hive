// What an operator's `eval` (clientDebug.ts) answers, made to fit the telemetry's size limits.

const EVAL_RESULT_MAX = 16 * 1024; // cap reassembled eval-result telemetry

/** JSON serialization for arbitrary diagnostic values. The replacer avoids
 * throwing on the common browser values that plain JSON.stringify cannot
 * represent and gives DOM nodes a compact, non-recursive summary. */
export function safeSerializeEvalValue(out: unknown): string {
  try {
    const seen = new WeakSet<object>();
    const encoded = JSON.stringify(out, (_key, value: unknown) => {
      if (typeof value === 'undefined') return '[Undefined]';
      if (typeof value === 'function') return '[Function]';
      if (typeof value === 'bigint') return `[BigInt ${String(value)}]`;
      if (typeof value === 'symbol') return String(value);
      if (value && typeof value === 'object') {
        if (seen.has(value)) return '[Circular]';
        seen.add(value);
        if (value instanceof Error) {
          return {
            name: value.name,
            message: value.message,
            stack: value.stack,
            cause: (value as Error & { cause?: unknown }).cause,
          };
        }
        if (typeof Node !== 'undefined' && value instanceof Node) {
          const node = value as Node & {
            tagName?: string;
            id?: string;
            className?: string;
          };
          const tag = node.tagName || node.nodeName || 'Node';
          const id = node.id ? `#${node.id}` : '';
          const cls = typeof node.className === 'string' && node.className.trim()
            ? `.${node.className.trim().split(/\s+/).join('.')}`
            : '';
          return `[DOM ${tag}${id}${cls}]`;
        }
      }
      return value;
    });
    if (typeof encoded === 'string') return encoded;
  } catch { /* fall through to String */ }
  try { return String(out); } catch { return '[Unserializable]'; }
}

export function thrownString(err: unknown): string {
  try { return String(err); } catch { return '[Unprintable thrown value]'; }
}

export function thrownStack(err: unknown): string {
  try {
    if (err && typeof err === 'object' && 'stack' in err) {
      const stack = (err as { stack?: unknown }).stack;
      return stack == null ? '' : String(stack);
    }
  } catch { /* hostile getter */ }
  return '';
}

/** Keep the complete eval-result as valid JSON while bounding it to 16 KiB.
 * String fields are proportionally shortened until the encoded envelope fits;
 * the explicit marker makes loss visible to the operator. */
export function fitEvalEnvelope(envelope: Record<string, unknown>): string {
  try {
    let payload = asciiJson(envelope);
    if (payload.length <= EVAL_RESULT_MAX) return payload;

    const strings = Object.entries(envelope)
      .filter((entry): entry is [string, string] =>
        ['result', 'error', 'stack'].includes(entry[0]) && typeof entry[1] === 'string');
    const marker = '…[truncated]';
    let lo = 0;
    let hi = 1;
    let best = asciiJson({
      seq: envelope.seq,
      sessionId: envelope.sessionId,
      ok: envelope.ok,
      truncated: true,
    });
    for (let attempt = 0; attempt < 24; attempt++) {
      const ratio = (lo + hi) / 2;
      const candidate: Record<string, unknown> = { ...envelope, truncated: true };
      for (const [key, value] of strings) {
        const keep = Math.floor(value.length * ratio);
        candidate[key] = keep < value.length ? `${value.slice(0, keep)}${marker}` : value;
      }
      payload = asciiJson(candidate);
      if (payload.length <= EVAL_RESULT_MAX) {
        best = payload;
        lo = ratio;
      } else {
        hi = ratio;
      }
    }
    return best;
  } catch (err) {
    return asciiJson({
      seq: envelope.seq,
      sessionId: envelope.sessionId,
      ok: false,
      error: `eval result serialization failed: ${thrownString(err)}`,
    });
  }
}

/** The server caps request bodies in bytes while telemetry batching measures
 * JSON text length. Escaping non-ASCII code units keeps those units identical
 * for eval payloads, including astral characters represented as surrogate
 * pairs, so a 16 KiB character cap cannot become a larger UTF-8 upload. */
function asciiJson(value: unknown): string {
  return JSON.stringify(value).replace(/[\u007f-\uffff]/g, (char) =>
    `\\u${char.charCodeAt(0).toString(16).padStart(4, '0')}`,
  );
}
