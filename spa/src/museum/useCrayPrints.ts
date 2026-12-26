import { useEffect, useState, type RefObject } from 'react';
import type { Hall } from './hall/engine';

const POLL_MS = 3000;
const NOTE_MS = 8000;
const ADDRESS = '/cray/prints';

/** Watches what the CRAY prints while one is in its room, and lays it in the Gould. Tells whoever sits
 *  at one of its terminals when a printout has come. */
export function useCrayPrints({ hall, open, here, part, using }: {
  hall: RefObject<Hall | null>;
  open: boolean;
  /** The printer is in the room one is in. */
  here: boolean;
  part: number;
  using: boolean;
}): string {
  const [printed, setPrinted] = useState<string | null>(null);
  useEffect(() => {
    if (!open || !here) return undefined;
    let timer = 0;
    let shown: string | null = null;
    let first = true;
    const ending = new AbortController();
    const ask = async (address: string, cache: RequestCache) => {
      const answer = await fetch(address, { credentials: 'same-origin', cache, signal: ending.signal });
      // Not for this visitor, or no such machine: never asked again.
      if ([401, 403, 404].includes(answer.status) && address === ADDRESS) ending.abort();
      if (!answer.ok) throw new Error(`${address}: ${answer.status}`);
      return answer;
    };
    const look = async () => {
      if (document.visibilityState === 'visible') {
        try {
          const { prints } = await (await ask(ADDRESS, 'no-store')).json() as { prints: { id: string }[] };
          const last = prints[prints.length - 1]?.id ?? null;
          const paper = last && last !== shown ? await (await ask(`${ADDRESS}/${last}`, 'default')).text() : null;
          if (paper !== null) {
            hall.current?.manuals.gould.show(last!, paper, !first);
            if (!first) setPrinted(last);
            shown = last;
          }
          first = false;
        } catch { /* offline for a moment, or told to stop: see below */ }
      }
      if (!ending.signal.aborted) timer = window.setTimeout(() => void look(), POLL_MS);
    };
    void look();
    return () => { ending.abort(); window.clearTimeout(timer); };
  }, [hall, here, open, part]);
  useEffect(() => {
    if (!printed) return undefined;
    const timer = window.setTimeout(() => setPrinted(null), NOTE_MS);
    return () => window.clearTimeout(timer);
  }, [printed]);
  return !printed ? '' : using ? 'Your printout is on the Gould printer by the wall' : 'The CRAY is printing on the Gould printer';
}
