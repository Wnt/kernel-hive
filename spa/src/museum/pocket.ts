// The printouts a visitor carries through the museum, from the printers of the machines and from the
// office's. They are the visitor's as long as the page is open: neither a walk to another room nor a
// look at a machine's own page loses them, and they are still there when the machine has printed on.
import { Ink } from './hall/ink';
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

  drop(id: string) { if (this.has(id)) this.set(this.printouts.filter((one) => one.id !== id)); }
}

export const pocket = new Pocket();

/** A sheet with what is written on it. */
export const written = (leaf: Leaf): Leaf => ({ ...leaf, pages: leaf.pages.map((page) => pocket.ink.pageOf(page)) });

/** Whether it lies on the scanner's glass or in its feeder, or is on its way there. */
export const onItsWay = ({ going, laid = [] }: Printout, glass: string | null, feeder: readonly { front: string }[]) => (
  Boolean(going) || laid.some((name) => name === glass || feeder.some(({ front }) => front === name)));

/** What it is called: its first words, and how many sheets it has. */
export function nameOf({ leaves }: Printout): string {
  const words = leaves[0].words.slice(0, 60).trim() || 'A printout';
  return leaves.length > 1 ? `${words} (${leaves.length} sheets)` : words;
}
