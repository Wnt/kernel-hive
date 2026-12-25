import { clientClass } from '../analytics/intent';

// An open page that is looked at says so once a minute, for the admins' visitor
// counts (scripts/serve/visits.py). A page at a machine is counted by its turn too.

const BEAT_MS = 60_000;

/** The site that led here: its name only, never the page on it. */
export function cameFrom(referrer: string, search: string): string {
  const named = new URLSearchParams(search).get('utm_source');
  if (named) return named;
  try {
    return new URL(referrer).hostname;
  } catch {
    return '';
  }
}

export function reportPresence(): () => void {
  let from = cameFrom(document.referrer, window.location.search);
  let last = 0;
  const beat = () => {
    if (document.visibilityState !== 'visible') return;
    last = Date.now();
    fetch('/visit', {
      method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ from, as: clientClass() }), credentials: 'same-origin', cache: 'no-store',
    }).then(() => { from = ''; }, () => { /* the next beat says it again */ });
  };
  // A page looked at again counts from there, but switching back and forth does not count more.
  const look = () => { if (Date.now() - last > BEAT_MS / 4) beat(); };
  beat();
  const timer = window.setInterval(beat, BEAT_MS);
  document.addEventListener('visibilitychange', look);
  return () => {
    window.clearInterval(timer);
    document.removeEventListener('visibilitychange', look);
  };
}
