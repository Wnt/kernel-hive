// The printouts a visitor carries through the museum, from the printers of the machines and from the
// office's. They are the visitor's until they leave one behind, which can be undone: neither a walk to
// another room, a scan nor a page loaded anew (keptPocket.ts) loses them, and they are still there
// when the machine has printed on.
import { Ink, type Stroke } from './hall/ink';
import { printedPage, type Page } from './hall/pages';
import type { Leaf } from './hall/sheet';

export interface Printout {
  id: string;
  leaves: Leaf[];
  /** Sheets of the office printer, by its names for them: they lie there no longer. */
  sheets?: string[];
  /** The newest sheet the printer had then. It counts from the start again when it is started anew. */
  newest?: number;
  /** On its way to the scanner. */
  going?: boolean;
  /** What the scanner called them when they were laid there last. */
  laid?: string[];
  /** Written on since then: it can be laid there again, in place of what lies there. */
  anew?: boolean;
}

/** As much as one can carry. */
export const MOST = 6;

export class Pocket {
  /** What this visitor has written on any paper. */
  readonly ink = new Ink();
  private printouts: readonly Printout[] = [];
  private listeners = new Set<() => void>();

  subscribe = (listener: () => void) => {
    this.listeners.add(listener);
    return () => { this.listeners.delete(listener); };
  };
  snapshot = () => this.printouts;

  private set(printouts: Printout[]) {
    this.printouts = printouts;
    for (const listener of this.listeners) listener();
  }

  get full() { return this.printouts.length >= MOST; }
  has(id: string) { return this.printouts.some((one) => one.id === id); }

  /** There is something here for a scanner, and the visitor has not laid anything in one yet. */
  get waits() { return !this.tried && this.printouts.length > 0; }
  private tried = false;
  laid() { this.tried = true; }

  /** False when there is no hand free for it. */
  take(printout: Printout): boolean {
    if (this.has(printout.id)) return true;
    if (this.full) return false;
    this.set([...this.printouts, printout]);
    return true;
  }

  change(id: string, how: Partial<Printout>) {
    if (this.has(id)) this.set(this.printouts.map((one) => (one.id === id ? { ...one, ...how } : one)));
  }

  /** The printout this page is of, as it was printed. */
  holding(page: Page) { return this.printouts.find(({ leaves }) => leaves.some(({ pages }) => pages.some((one) => printedPage(one) === page))); }

  /** The visitor lets go of one. It can be had back until the next one is left behind, or `forget`. */
  leave(id: string) {
    const at = this.printouts.findIndex((one) => one.id === id);
    if (at < 0) return;
    this.left = { printout: this.printouts[at], at };
    this.set(this.printouts.filter((one) => one.id !== id));
  }
  private left: { printout: Printout; at: number } | null = null;
  leftBehind = () => this.left?.printout ?? null;
  takeBack() {
    if (!this.left) return;
    const { left: { printout, at }, printouts } = this;
    this.left = null;
    this.set(printouts.some(({ id }) => id === printout.id) ? [...printouts] : [...printouts.slice(0, at), printout, ...printouts.slice(at)]);
  }
  forget() { this.left = null; this.set([...this.printouts]); }

  /** Those kept from before the page was loaded. */
  restore(printouts: readonly Printout[]) {
    const back = printouts.filter(({ id }) => !this.has(id));
    if (back.length) this.set([...back, ...this.printouts]);
  }

  /** The papers in hand go back to the others, with what was written on them meanwhile. */
  settle({ id, leaves }: Printout, before: string) {
    const written = this.markedAs(leaves) !== before;
    this.change(id, written ? { anew: true } : {});
  }
  /** What is written on papers, to tell whether something was added. */
  markedAs(leaves: readonly Leaf[]) { return JSON.stringify(leaves.map(({ pages }) => pages.map((page) => this.ink.strokesOn(page)))); }

  // --- the sheets on the office printer's table ----------------------------------------
  /** When each page there was printed: started anew the printer gives other pages the same addresses. */
  readonly printed = new Map<string, string>();
  /** What was written on pages before the page was loaded. */
  readonly waiting = new Map<string, { printed: string; marks: Stroke[] }>();
  /** The pages that are there now. */
  lie(pages: ReadonlyMap<string, string>) {
    for (const [url, printed] of pages) {
      const was = this.printed.get(url);
      if (was !== undefined && was !== printed) this.ink.put(url, []);
      this.printed.set(url, printed);
      const kept = this.waiting.get(url);
      if (kept?.printed === printed && !this.ink.strokesOn(url).length) this.ink.put(url, kept.marks);
      this.waiting.delete(url);
    }
  }
}

export const pocket = new Pocket();

/** A sheet with what is written on it. */
export const written = (leaf: Leaf): Leaf => ({ ...leaf, pages: leaf.pages.map((page) => pocket.ink.pageOf(page)) });

/** Whether it lies on the scanner's glass or in its feeder, or is on its way there. */
export const onItsWay = ({ going, anew, laid = [] }: Printout, glass: string | null, feeder: readonly { front: string }[]) => (
  Boolean(going) || !anew && laid.some((name) => name === glass || feeder.some(({ front }) => front === name)));

/** What it is called: its first words, and how many sheets it has. */
export function nameOf({ leaves }: Printout): string {
  const words = leaves[0].words.slice(0, 60).trim() || 'A printout';
  return leaves.length > 1 ? `${words} (${leaves.length} sheets)` : words;
}
