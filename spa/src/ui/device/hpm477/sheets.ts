// ============================================================================
//  hpm477/sheets — the printed sheets: records in, sheets out
//  ---------------------------------------------------------------------------
//  The front end lists every page the unit delivered since its last start
//  (GET /api/pages, "tray") and answers POST /api/take with the records it took
//  out of the bin. A visitor looks at SHEETS, not pages: both sides of a duplex
//  sheet are one sheet. This module groups the records, orders them newest
//  first and builds the image URL; the viewer (SheetViewer.tsx) and the
//  "Printed pages" list (ServicePanel.tsx) show the result. Pure functions.
// ============================================================================

/** One page record as the front end reports it (the fields read here). */
export interface PageRecord {
  serial: number;
  time?: string | null;
  /** File name under /pages/, e.g. "p000001-cmyk.png"; absent for a jammed page. */
  image?: string | null;
  state?: string;
  taken?: unknown;
  run?: number | null;
  sheet?: number | null;
  side?: number | null;
  duplex?: boolean;
  /** 'front' | 'back' of a duplex sheet (the front end's own words). */
  face?: string;
  /** Reserved for emulator request E6 (pages grouped into jobs with the sender's
   *  address). Not sent today; see senderOf. */
  sender?: string | null;
}

interface SheetPage {
  serial: number;
  image: string;
  url: string;
  /** Which side of a duplex sheet; null for a one-sided sheet. */
  face: 'front' | 'back' | null;
  taken: boolean;
}

export interface Sheet {
  /** Stable id: the run and sheet number, or the page serial of a lone page. */
  key: string;
  pages: SheetPage[];
  /** Highest page serial: how new the sheet is. */
  newest: number;
  /** True while the sheet is lying in the output bin. */
  inBin: boolean;
  /** Where it came from. Undefined until emulator request E6 adds a sender to
   *  the page records; the viewer shows the line only when this is set. */
  sender?: string;
}

/** The sender of a page record. E6 hook: today the records carry no sender, so
 *  this is always undefined. When E6 lands, return the station name derived
 *  from the retronet address here, and nothing else needs to change. */
export function senderOf(rec: PageRecord): string | undefined {
  return typeof rec.sender === 'string' && rec.sender ? rec.sender : undefined;
}

export const pageUrl = (base: string, image: string): string => `${base}/pages/${encodeURIComponent(image)}`;

const sheetKey = (r: PageRecord): string => (r.sheet != null ? `${r.run ?? 0}:${r.sheet}` : `p${r.serial}`);

/** Group page records into sheets, newest sheet first, front side before back.
 *  Records without an image (a jammed or in-printer page) are not viewable. */
export function groupSheets(records: readonly PageRecord[] | null | undefined, base: string): Sheet[] {
  const by = new Map<string, { recs: PageRecord[] }>();
  for (const r of records ?? []) {
    if (!r.image) continue;
    const k = sheetKey(r);
    const g = by.get(k);
    if (g) g.recs.push(r); else by.set(k, { recs: [r] });
  }
  const sheets: Sheet[] = [];
  for (const [key, { recs }] of by) {
    // The front side reads first; otherwise the order they were delivered in.
    recs.sort((a, b) => (a.face === 'back' ? 1 : 0) - (b.face === 'back' ? 1 : 0) || a.serial - b.serial);
    const pages = recs.map((r): SheetPage => ({
      serial: r.serial,
      image: r.image as string,
      url: pageUrl(base, r.image as string),
      face: r.duplex ? (r.face === 'back' ? 'back' : 'front') : null,
      taken: !!r.taken,
    }));
    sheets.push({
      key,
      pages,
      newest: Math.max(...recs.map((r) => r.serial)),
      inBin: pages.some((p) => !p.taken),
      sender: recs.map(senderOf).find((s) => s !== undefined),
    });
  }
  return sheets.sort((a, b) => b.newest - a.newest);
}

/** The text a visitor reads under a sheet: "Sheet 2 of 3, front and back". */
export function sheetCaption(sheet: Sheet, index: number, total: number): string {
  const sides = sheet.pages.length > 1 ? ', front and back' : '';
  return `Sheet ${index + 1} of ${total}${sides}`;
}
