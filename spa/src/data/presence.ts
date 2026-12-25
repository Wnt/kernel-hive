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

/** '/begin' -> 'begin': the front page's address in a public link (scripts/serve/links.py).
 *  The server knows which words are such addresses. */
export function cameBy(pathname: string): string {
  return /^\/([a-z][a-z0-9-]{1,23})\/?$/i.exec(pathname)?.[1].toLowerCase() ?? '';
}

let hall: 'no' | 'open' | 'told' = 'no';
let tellHall = () => { /* nobody listens yet */ };

/** The 3D hall is drawn and can be walked in. */
export function hallOpened(): void {
  if (hall !== 'no') return;
  hall = 'open';
  tellHall();
}

export function reportPresence(): () => void {
  let from = cameFrom(document.referrer, window.location.search);
  // Read now: the router soon puts the front page's own address in the bar.
  let via = cameBy(window.location.pathname);
  let last = 0;
  const beat = () => {
    if (document.visibilityState !== 'visible') return;
    last = Date.now();
    const inHall = hall === 'open';
    fetch('/visit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ from, via, hall: inHall, as: clientClass() }),
      credentials: 'same-origin',
      cache: 'no-store',
    }).then(() => {
      from = '';
      via = '';
      if (inHall) hall = 'told';
    }, () => { /* the next beat says it again */ });
  };
  // A page looked at again counts from there, but switching back and forth does not count more.
  const look = () => { if (Date.now() - last > BEAT_MS / 4) beat(); };
  beat();
  tellHall = beat;
  const timer = window.setInterval(beat, BEAT_MS);
  document.addEventListener('visibilitychange', look);
  return () => {
    window.clearInterval(timer);
    tellHall = () => { /* nobody listens any more */ };
    document.removeEventListener('visibilitychange', look);
  };
}
