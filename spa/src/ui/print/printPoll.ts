import { isOpen, pollUrl, POLL_MS, POLL_OPEN_MS, type PrintActivityAnswer } from './printNotice';

/** Asks every few seconds what a station has printed, for as long as the page is
 *  seen, and every second while a sheet is on its way. `first`: the first answer, whose finished jobs are old news. Returns a stop. */
export function watchPrints(station: string, onAnswer: (answer: PrintActivityAnswer, first: boolean) => void): () => void {
  let stopped = false;
  let first = true;
  let timer = 0;
  let wait = POLL_MS;
  const tick = async () => {
    if (document.visibilityState === 'visible') {
      try {
        const r = await fetch(pollUrl(station), { credentials: 'same-origin', cache: 'no-store' });
        if (r.status === 401 || r.status === 403 || r.status === 404) stopped = true; // not for this visitor
        if (r.ok) {
          const a = (await r.json()) as PrintActivityAnswer;
          if (Array.isArray(a.jobs) && !stopped) {
            onAnswer(a, first);
            first = false;
            wait = a.jobs.some(isOpen) ? POLL_OPEN_MS : POLL_MS;
          }
        }
      } catch { /* offline for a moment: the next poll asks again */ }
    }
    if (!stopped) timer = window.setTimeout(() => void tick(), wait);
  };
  void tick();
  return () => { stopped = true; clearTimeout(timer); };
}
