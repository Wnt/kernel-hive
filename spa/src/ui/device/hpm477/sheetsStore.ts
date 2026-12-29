// ============================================================================
//  hpm477/sheetsStore — what the sheet viewer and the printed-pages list read
//  ---------------------------------------------------------------------------
//  A tiny external store (React's useSyncExternalStore contract): the sheets
//  the unit has printed since its last start, and the viewer's own state (which
//  sheets it shows and which one is up). The hardware port feeds `listing`
//  from every poll and opens the viewer on a take; the components only read.
// ============================================================================

import { groupSheets, type PageRecord, type Sheet } from './sheets';

interface SheetsViewer {
  /** The sheets the viewer pages through, newest first. */
  sheets: Sheet[];
  at: number;
  /** Why it is open: the visitor just took these, or looked at the list. */
  reason: 'taken' | 'list';
}

export interface SheetsView {
  /** Every printed sheet since the last start, newest first, taken ones included. */
  listing: Sheet[];
  viewer: SheetsViewer | null;
}

export interface SheetsPort {
  subscribe: (onChange: () => void) => () => void;
  snapshot: () => SheetsView;
  open: (sheets: Sheet[], at: number, reason: SheetsViewer['reason']) => void;
  show: (at: number) => void;
  close: () => void;
}

export interface SheetsStore extends SheetsPort {
  /** Replace the listing (sheetsOut of GET /api/pages). */
  setRecords: (records: readonly PageRecord[] | null | undefined) => void;
}

const sameListing = (a: Sheet[], b: Sheet[]): boolean => JSON.stringify(a) === JSON.stringify(b);

export function createSheetsStore(base: string): SheetsStore {
  const listeners = new Set<() => void>();
  let view: SheetsView = { listing: [], viewer: null };
  const set = (next: SheetsView) => {
    view = next;
    for (const l of listeners) l();
  };
  return {
    subscribe(onChange) {
      listeners.add(onChange);
      return () => { listeners.delete(onChange); };
    },
    snapshot: () => view,
    setRecords(records) {
      const listing = groupSheets(records, base);
      if (!sameListing(listing, view.listing)) set({ ...view, listing });
    },
    open(sheets, at, reason) {
      if (sheets.length === 0) return;
      set({ ...view, viewer: { sheets, at: Math.min(Math.max(at, 0), sheets.length - 1), reason } });
    },
    show(at) {
      const v = view.viewer;
      if (!v || at < 0 || at >= v.sheets.length) return;
      set({ ...view, viewer: { ...v, at } });
    },
    close() {
      if (view.viewer) set({ ...view, viewer: null });
    },
  };
}
