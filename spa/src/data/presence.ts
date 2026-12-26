import { clientClass } from '../analytics/intent';
import { onMinute } from './minute';

// An open page that is looked at says so once a minute, for the admins' visitor
// counts (scripts/serve/visits.py). A page at a machine is counted by its turn too.

const BEAT_MS = 60_000;
/** What was done waits this long for more, and goes in one message. */
const GATHER_MS = 15_000;
/** The most of it in one message (scripts/serve/deeds.py). */
const MOST = 40;

/** What a page tells of itself (SAID in scripts/serve/deeds.py). */
export type Deed = 'page' | 'metres' | 'room' | 'look' | 'card' | 'guide' | 'apart' | 'part' | 'sit' | 'find';
/** They add up, instead of being told one by one. */
const SUMS = new Set<Deed>(['metres', 'part']);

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

/** The museum's other address that sent the visitor here (scripts/serve/hosts.py), taken out of the
 *  address bar, so that it is not in a link they copy. */
function takeCame(): string {
  const { pathname, search, hash } = window.location;
  const rest = new URLSearchParams(search);
  const came = rest.get('came') ?? '';
  if (rest.has('came')) {
    rest.delete('came');
    window.history.replaceState(window.history.state, '', `${pathname}${rest.size > 0 ? `?${rest}` : ''}${hash}`);
  }
  return came;
}

let hall: 'no' | 'open' | 'told' = 'no';
let tellHall = () => { /* nobody listens yet */ };

/** The 3D hall is drawn and can be walked in. */
export function hallOpened(): void {
  if (hall !== 'no') return;
  hall = 'open';
  tellHall();
}

interface Done { at: number; what: Deed; of: string; n: number }
let done: Done[] = [];
let tellDone = () => { /* nobody listens yet */ };

/** The visitor did something: what, at which machine, room or page, and how many times. Never more than that. */
export function did(what: Deed, of = '', n = 1): void {
  const sum = SUMS.has(what) && done.find((one) => one.what === what && one.of === of);
  if (sum) sum.n += n;
  else if (done.length < MOST * 5) done.push({ at: Date.now(), what, of, n });
  tellDone();
}

export function reportPresence(): () => void {
  let from = cameFrom(document.referrer, window.location.search);
  // Read now: the router soon puts the front page's own address in the bar.
  let via = cameBy(window.location.pathname);
  let came = takeCame();
  let last = 0;
  let gathering = 0;
  const beat = (leaving = false) => {
    if (document.visibilityState !== 'visible' && !leaving) return;
    last = Date.now();
    const telling = done.slice(0, MOST);
    done = done.slice(MOST);
    const inHall = hall === 'open';
    fetch('/visit', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ from, via, came, hall: inHall, did: telling.map(({ at, what, of, n }) => [Math.round((last - at) / 1000), what, of, n]), as: clientClass() }),
      keepalive: leaving,
      credentials: 'same-origin',
      cache: 'no-store',
    }).then(() => {
      from = '';
      via = '';
      came = '';
      if (inHall) hall = 'told';
    }, () => { done = [...telling, ...done].slice(0, MOST * 5); /* the next beat says it again */ });
  };
  const gather = () => {
    if (!gathering && done.length) gathering = window.setTimeout(() => { gathering = 0; beat(); }, GATHER_MS);
  };
  // A page looked at again counts from there, but switching back and forth does not count more.
  const look = () => {
    if (document.visibilityState !== 'visible') { if (done.length) beat(true); } else if (Date.now() - last > BEAT_MS / 4) beat();
  };
  beat();
  tellHall = beat;
  tellDone = gather;
  const endBeats = onMinute(() => beat());
  document.addEventListener('visibilitychange', look);
  return () => {
    endBeats();
    window.clearTimeout(gathering);
    tellDone = () => { /* nobody listens any more */ };
    tellHall = () => { /* nobody listens any more */ };
    document.removeEventListener('visibilitychange', look);
  };
}
