// What a visitor carries, and what they wrote on it, in the browser's own store: it is there again
// after the page is loaded anew. Papers are kept as pictures, for their machine may have printed on by then.
import { TIGHT } from './hall/lean';
import type { Stroke } from './hall/ink';
import { pageFrom, type Page } from './hall/pages';
import { pocket, type Pocket, type Printout } from './pocket';

const KEEP_MS = 30 * 24 * 3600_000;
const WIDE = TIGHT ? 1240 : 1680;

/** One printout as it is kept; the paper never changes, the rest does. */
interface KeptPaper { id: string; since: number; leaves: { key: string; words: string; pages: Blob[] }[] }
interface KeptState extends Pick<Printout, 'sheets' | 'newest' | 'laid' | 'anew'> { id: string; at: number; marks: Stroke[][][] }
/** What is written on a sheet that lies on the office printer's table. */
interface KeptMarks { id: string; at: number; printed: string; marks: Stroke[] }
interface Kinds { papers: KeptPaper; states: KeptState; table: KeptMarks }
type Kind = keyof Kinds;
const KINDS: Kind[] = ['papers', 'states', 'table'];

export interface Shelf {
  all: <K extends Kind>(kind: K) => Promise<Kinds[K][]>;
  put: <K extends Kind>(kind: K, value: Kinds[K]) => Promise<void>;
  drop: (kind: Kind, id: string) => Promise<void>;
}

const done = <T>(request: IDBRequest<T>) => new Promise<T>((resolve, reject) => {
  request.onsuccess = () => resolve(request.result);
  request.onerror = () => reject(request.error ?? new Error('the store does not answer'));
});

function browserShelf(): Shelf {
  let opened: Promise<IDBDatabase> | null = null;
  const open = () => {
    opened ??= (async () => {
      const request = indexedDB.open('museum-pocket', 1);
      request.onupgradeneeded = () => { for (const kind of KINDS) request.result.createObjectStore(kind, { keyPath: 'id' }); };
      return done(request);
    })();
    return opened;
  };
  const store = async (kind: Kind, mode: IDBTransactionMode) => (await open()).transaction(kind, mode).objectStore(kind);
  return {
    all: async (kind) => done((await store(kind, 'readonly')).getAll()),
    put: async (kind, value) => { await done((await store(kind, 'readwrite')).put(value)); },
    drop: async (kind, id) => { await done((await store(kind, 'readwrite')).delete(id)); },
  };
}

async function blobOf(page: Page): Promise<Blob> {
  if (typeof page === 'string') throw new Error(`${page} is not in hand`);
  const canvas = await page(WIDE);
  return new Promise((resolve, reject) => {
    canvas.toBlob((blob) => (blob ? resolve(blob) : reject(new Error('no picture of a page'))), 'image/png');
  });
}

/** Brings back what was carried, and from then on keeps what is taken, written on or left behind. */
export async function keepPocket(carried: Pocket, shelf: Shelf, picture = blobOf, now = Date.now): Promise<{ settled: () => Promise<void> }> {
  let line = Promise.resolve();
  /** One thing after the other: what was left behind and taken again must not go last. */
  const next = (does: () => Promise<void>) => {
    line = line.then(does).catch((error: unknown) => console.warn('[museum]', error));
  };
  const known = new Map<string, Printout>();
  const stateOf = ({ id, leaves, sheets, newest, laid, anew }: Printout): KeptState => ({
    id, at: now(), sheets, newest, laid, anew, marks: leaves.map(({ pages }) => pages.map((page) => carried.ink.strokesOn(page))),
  });
  const keepState = (id: string) => next(async () => {
    const printout = carried.snapshot().find((one) => one.id === id);
    if (printout) await shelf.put('states', stateOf(printout));
  });
  const look = () => {
    const there = carried.snapshot();
    for (const id of known.keys()) {
      if (there.some((one) => one.id === id)) continue;
      known.delete(id);
      next(async () => {
        if (carried.has(id)) return;
        await shelf.drop('papers', id);
        await shelf.drop('states', id);
      });
    }
    for (const printout of there) {
      const { id } = printout;
      const was = known.get(id);
      if (was === printout) continue;
      known.set(id, printout);
      if (!was) {
        next(async () => {
          const leaves: KeptPaper['leaves'] = [];
          for (const { key, words, pages } of printout.leaves) {
            const blobs: Blob[] = [];
            for (const page of pages) blobs.push(await picture(page));
            leaves.push({ key, words, pages: blobs });
          }
          if (carried.has(id)) await shelf.put('papers', { id, since: now(), leaves });
        });
      }
      keepState(id);
    }
  };

  try {
    const [papers, states, table] = await Promise.all([shelf.all('papers'), shelf.all('states'), shelf.all('table')]);
    const old = (at = 0) => at < now() - KEEP_MS;
    const back: Printout[] = [];
    for (const { id, leaves: kept, since } of papers.sort((a, b) => a.since - b.since)) {
      const state = states.find((one) => one.id === id);
      if (old(state?.at ?? since)) {
        next(async () => { await shelf.drop('papers', id); await shelf.drop('states', id); });
        continue;
      }
      if (carried.has(id)) continue;
      const leaves = kept.map(({ key, words, pages }, i) => ({
        key, words, pages: pages.map((blob, side) => {
          const page = pageFrom(() => Promise.resolve(blob));
          const marks = state?.marks[i]?.[side];
          if (marks?.length) carried.ink.put(page, marks);
          return page;
        }),
      }));
      const printout: Printout = { id, leaves, sheets: state?.sheets, newest: state?.newest, laid: state?.laid, anew: state?.anew };
      known.set(id, printout);
      back.push(printout);
    }
    carried.restore(back);
    for (const { id, at, printed, marks } of table) {
      if (old(at)) next(() => shelf.drop('table', id));
      else carried.waiting.set(id, { printed, marks });
    }
  } catch (error) {
    // Without a store what one carries is there as long as the page is.
    console.warn('[museum]', error);
  }

  carried.ink.onWritten = (page) => {
    if (typeof page === 'string') {
      const printed = carried.printed.get(page);
      const marks = carried.ink.strokesOn(page);
      if (printed) next(() => (marks.length ? shelf.put('table', { id: page, at: now(), printed, marks }) : shelf.drop('table', page)));
      return;
    }
    const on = carried.holding(page);
    if (on) keepState(on.id);
  };
  carried.subscribe(look);
  look();
  return { settled: async () => { for (let last; last !== line;) { last = line; await last; } } };
}

let keeping = false;
/** Once for the page. */
export function keepWhatOneCarries() {
  if (keeping) return;
  keeping = true;
  void keepPocket(pocket, browserShelf());
}
