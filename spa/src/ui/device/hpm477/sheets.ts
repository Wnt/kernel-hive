// ============================================================================
//  hpm477/sheets — the printed sheets: records in, sheets out
//  ---------------------------------------------------------------------------
//  The front end lists every page the unit delivered since its last start
//  (GET /api/pages, "tray") and answers POST /api/take with the records it took
//  out of the bin. A visitor looks at SHEETS, not pages: both sides of a duplex
//  sheet are one sheet. This module groups the records, orders them newest
//  first and builds the image URL; the viewer (SheetViewer.tsx) and the
//  "Printed pages" list (ServicePanel.tsx) show the result. Pure functions.
//
//  Where a sheet came from (emulator delivery station-6, E6): about 2 s after a
//  page is out its record names its job, the job's `source` (network, copy,
//  fax, local) and, for a network job, the sender's address, protocol and what the
//  job says about itself (`user`, `host`, `name`). The /mfp route adds
//  `station`, the registry id at the sender's address. `user`, `host` and
//  `name` are whatever a guest put in its job: untrusted text, rendered only as
//  React text (escaped), stripped of control characters and cut short here.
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
  /** E6: the job this page belongs to (the front end's job id), once known. */
  job?: number | null;
  /** E6: network (seen on the wire), copy (made at the panel), local (the printer's own: a report), unknown. */
  source?: string | null;
  /** E6: the sender's address (network jobs). */
  sender?: string | null;
  /** The /mfp route: the registry id of the station at `sender`, or null. */
  station?: string | null;
  proto?: string | null;
  user?: string | null;
  host?: string | null;
  name?: string | null;
}

/** Where a sheet came from, as far as the printer and the wire tell. */
export type Origin =
  | { kind: 'network'; station: string | null; proto: string | null; user: string | null; host: string | null; name: string | null }
  | { kind: 'copy' }
  | { kind: 'fax' }
  | { kind: 'local' };

interface SheetPage {
  serial: number;
  image: string;
  url: string;
  /** Which side of a duplex sheet; null for a one-sided sheet. */
  face: 'front' | 'back' | null;
  taken: boolean;
}

export interface Sheet {
  /** Stable id: its first page. The printer numbers a sheet only after it has shown a page of it. */
  key: string;
  pages: SheetPage[];
  /** Highest page serial: how new the sheet is. */
  newest: number;
  /** When it was printed, by the printer's clock. */
  printed?: string;
  /** True while the sheet is lying in the output bin. */
  inBin: boolean;
  /** Where it came from (E6); undefined while the front end does not know yet. */
  origin?: Origin;
  /** The front end's job id (E6): sheets of one job are grouped in the viewer. */
  job?: number;
}

/** Guest text made safe to show: printable characters only, at most `n` of them. */
export function clean(v: unknown, n = 40): string | null {
  if (typeof v !== 'string') return null;
  // eslint-disable-next-line no-control-regex
  const s = v.replace(/[\u0000-\u001f\u007f-\u009f\u200b-\u200f\u202a-\u202e\u2066-\u2069]/g, ' ').replace(/\s+/g, ' ').trim();
  if (!s) return null;
  return s.length > n ? `${s.slice(0, n - 1)}…` : s;
}

const STATION_ID = /^[a-z0-9][a-z0-9-]{0,40}$/;

/** Where a page record came from (E6), or undefined while its job is not known. */
export function senderOf(rec: PageRecord): Origin | undefined {
  if (rec.source === 'copy' || rec.source === 'fax') return { kind: rec.source };
  if (rec.source === 'local') return { kind: 'local' };
  if (rec.source !== 'network') return undefined;
  const station = typeof rec.station === 'string' && STATION_ID.test(rec.station) ? rec.station : null;
  const proto = rec.proto === 'raw' || rec.proto === 'lpd' || rec.proto === 'ipp' ? rec.proto : null;
  return { kind: 'network', station, proto, user: clean(rec.user, 24), host: clean(rec.host, 24), name: clean(rec.name, 48) };
}

const PROTO_NAMES: Record<string, string> = { raw: 'raw 9100', lpd: 'LPD', ipp: 'IPP' };

/** The line under a sheet: "Sent by Solaris 9 (LPD, root@sun, motd)", "Copy from the glass/feeder",
 *  "Fax", "Printer report". `titleOf` names a station id (the gallery's display name). */
export function originText(o: Origin | undefined, titleOf: (id: string) => string | undefined): string | null {
  if (!o) return null;
  if (o.kind === 'copy') return 'Copy from the glass/feeder';
  if (o.kind === 'fax') return 'Fax';
  if (o.kind === 'local') return 'Printer report';
  const who = o.station ? (titleOf(o.station) ?? o.station) : 'another computer on the network';
  const userHost = o.user && o.host ? `${o.user}@${o.host}` : (o.user ?? (o.host ? `@${o.host}` : null));
  const parts = [o.proto ? PROTO_NAMES[o.proto] : null, userHost, o.name].filter((x): x is string => !!x);
  return `Sent by ${who}${parts.length ? ` (${parts.join(', ')})` : ''}`;
}

/** Consecutive sheets of one job, for the viewer's strip, newest first. A sheet with no known job is a
 *  group of its own. `first` is the index of the group's first sheet in `sheets`. */
export function groupJobs(sheets: readonly Sheet[]): { job: number | null; sheets: Sheet[]; first: number }[] {
  const out: { job: number | null; sheets: Sheet[]; first: number }[] = [];
  sheets.forEach((s, i) => {
    const last = out[out.length - 1];
    if (last && s.job !== undefined && last.job === s.job) last.sheets.push(s);
    else out.push({ job: s.job ?? null, sheets: [s], first: i });
  });
  return out;
}

export const pageUrl = (base: string, image: string): string => `${base}/pages/${encodeURIComponent(image)}`;

const sheetOf = (r: PageRecord): string => (r.sheet != null ? `${r.run ?? 0}:${r.sheet}` : `p${r.serial}`);

/** What the front end lists of the pages (GET /api/pages). */
export interface PageLists { tray?: readonly PageRecord[]; in_printer?: readonly PageRecord[] }

/**
 * The sheets that are out, and the one that is coming out. A page has its picture some seconds before
 * the engine says its sheet lies in the bin; meanwhile the front end lists it in `tray` as unknown and
 * then in `in_printer`. Only the first such page counts: the one after it is a later sheet, or the
 * other side of the same. While paper is stuck nothing comes out.
 */
export function sheetsOut({ tray = [], in_printer: inside = [] }: PageLists, jammed = false): PageRecord[] {
  const coming = (r: PageRecord) => r.state === 'in-printer' || (r.state === 'unknown' && r.run != null);
  const [next] = [...tray, ...inside].filter((r) => coming(r) && r.image).sort((a, b) => a.serial - b.serial);
  return [...tray.filter((r) => !coming(r)), ...(next && !jammed ? [next] : [])];
}

/** Group page records into sheets, newest sheet first, front side before back.
 *  Records without an image (a jammed or in-printer page) are not viewable. */
export function groupSheets(records: readonly PageRecord[] | null | undefined, base: string): Sheet[] {
  const by = new Map<string, { recs: PageRecord[] }>();
  for (const r of records ?? []) {
    if (!r.image) continue;
    const k = sheetOf(r);
    const g = by.get(k);
    if (g) g.recs.push(r); else by.set(k, { recs: [r] });
  }
  const sheets: Sheet[] = [];
  for (const { recs } of by.values()) {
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
      key: `p${Math.min(...recs.map((r) => r.serial))}`,
      pages,
      newest: Math.max(...recs.map((r) => r.serial)),
      printed: recs[0].time ?? undefined,
      inBin: pages.some((p) => !p.taken),
      origin: recs.map(senderOf).find((s) => s !== undefined),
      job: recs.map((r) => r.job).find((j): j is number => typeof j === 'number'),
    });
  }
  return sheets.sort((a, b) => b.newest - a.newest);
}

/** The text a visitor reads under a sheet: "Sheet 2 of 3, front and back". */
export function sheetCaption(sheet: Sheet, index: number, total: number): string {
  const sides = sheet.pages.length > 1 ? ', front and back' : '';
  return `Sheet ${index + 1} of ${total}${sides}`;
}
