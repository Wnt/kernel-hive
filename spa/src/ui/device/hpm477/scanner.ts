// ============================================================================
//  hpm477/scanner — the scanner's documents and scans: pure functions
//  ---------------------------------------------------------------------------
//  Emulator delivery station-5 (E4): the scanner takes documents from a fixed
//  library of six generated originals (no uploads, operator Q5), on the glass
//  or 1..50 in the feeder, and scans to the visitor's browser (or makes a copy
//  at the panel, which is the firmware's own path: the visitor taps Copy on the
//  live screen). The calls (front end NOTES §B, gated by mfp_route.py):
//
//    GET  /api/originals  the library, what is on the glass and in the feeder
//    GET  /originals/<name>.png   a preview, 248 x 351
//    POST /api/glass   {"original": NAME | null}
//    POST /api/feeder  {"documents": [NAME | {"front", "back"}, ...]} | {"sheets": 0}
//    POST /api/scan    {"dest": "browser", "source", "color", "res", "duplex"}
//    GET  /api/scans   the last 20 scans, images at /scans/<file>.jpg
//
//  Progress is GET /api/state -> `scan`. This module builds the bodies, reads
//  the answers and words the progress; scannerStore.ts holds the state.
// ============================================================================

/** The library's names (mfp_route.ORIGINALS): anything else is refused upstream too. */
const ORIGINAL_NAMES = ['chart', 'letter', 'table', 'drawing', 'photo', 'target'] as const;
export const FEEDER_MAX = 50;

export interface Original {
  name: string;
  title: string;
  /** Preview URL under the station's base. */
  preview: string;
}

/** One sheet in the feeder: a front, and a back for a two-sided sheet. */
export interface FeederSheet { front: string; back?: string | null }

type ScanSource = 'glass' | 'feeder';
type ScanColor = 'color' | 'grey';
export type ScanRes = 75 | 200 | 300;

export interface ScanSettings {
  source: ScanSource;
  color: ScanColor;
  res: ScanRes;
  /** Both sides of each sheet; the feeder only. */
  duplex: boolean;
}

export const DEFAULT_SETTINGS: ScanSettings = { source: 'glass', color: 'color', res: 200, duplex: false };
export const RESOLUTIONS: readonly ScanRes[] = [75, 200, 300];

/** GET /api/state -> `scan` (the last scan or copy of this front end). */
export interface ScanState {
  dest?: string;
  id?: number;
  state?: 'running' | 'done' | 'failed' | string;
  source?: string;
  images?: number;
  pages?: number;
  files?: string[];
  s?: number;
  note?: string | null;
  error?: string;
}

/** GET /api/state -> `scanner` (the fields read here). */
export interface ScannerState {
  models?: boolean | null;
  originals?: boolean | null;
  glass?: { original?: string | null; source?: string };
  feeder?: { sheets?: number; loaded?: boolean; documents?: FeederSheet[] };
}

/** What a visitor wrote on one side of a printed sheet, as the scanner takes it (mfp_bodies.py). */
export interface MarkedSide { page: string; marks: { pen: string; at: number[] }[] }

/** The page a name such as "sheet-1735212345-p000012" was made of, "p000012"; null for a library document. */
export const pageOfSheet = (name: string | null | undefined): string | null => /^sheet-\d{1,12}-(p\d{6,8})$/.exec(name ?? '')?.[1] ?? null;

/** A sheet somebody laid there, of this printer or another. */
const isLaid = (name: string | null | undefined) => /^sheet-\d{1,12}-(p\d{6,8}|paper)$/.test(name ?? '');

/** The picture of what lies on the glass or in the feeder. */
export const previewOf = (base: string, name: string): string => fileUrl(base, 'originals', `${name}.png`);

interface ScanImage { file: string; url: string; w?: number; h?: number; bytes?: number }

/** One scan to the browser, as the viewer shows it. */
export interface Scan {
  id: number;
  time?: string;
  source: string;
  color?: string;
  res?: number;
  duplex?: boolean;
  /** What was scanned: the glass's document, or the feeder's sheets. */
  what: string;
  images: ScanImage[];
  s?: number;
}

const isName = (v: unknown): v is string => typeof v === 'string' && (ORIGINAL_NAMES as readonly string[]).includes(v);

const fileUrl = (base: string, dir: 'originals' | 'scans', file: string) => `${base}/${dir}/${encodeURIComponent(file)}`;

/** GET /api/originals -> the library, in the front end's order, names checked. */
export function readLibrary(json: unknown, base: string): Original[] {
  const items = (json as { items?: unknown[] } | null)?.items;
  if (!Array.isArray(items)) return [];
  const out: Original[] = [];
  for (const it of items) {
    const o = it as { name?: unknown; title?: unknown };
    if (!isName(o?.name)) continue;
    out.push({
      name: o.name,
      title: typeof o.title === 'string' && o.title ? o.title : o.name,
      preview: previewOf(base, o.name),
    });
  }
  return out;
}

/** The title of a library name, falling back to the name. */
export const titleOf = (lib: readonly Original[], name: string | null | undefined): string =>
  (name && lib.find((o) => o.name === name)?.title) || (isLaid(name) ? 'A printed sheet' : name) || '';

/** POST /api/glass body. */
export function glassBody(name: string | null): { original: string | null } {
  if (name !== null && !isName(name)) throw new Error(`not a library document: ${name}`);
  return { original: name };
}

/** POST /api/feeder body for 1..50 sheets (an empty list takes the document out). */
export function feederBody(sheets: readonly FeederSheet[]): { documents: (string | FeederSheet)[] } | { sheets: 0 } {
  if (sheets.length === 0) return { sheets: 0 };
  if (sheets.length > FEEDER_MAX) throw new Error(`the feeder holds at most ${FEEDER_MAX} sheets`);
  return {
    documents: sheets.map((s) => {
      if (!isName(s.front) || (s.back != null && !isName(s.back))) throw new Error('not a library document');
      return s.back ? { front: s.front, back: s.back } : s.front;
    }),
  };
}

/** POST /api/scan body for a scan to the browser. Two-sided only from the feeder. */
export function scanBody(s: ScanSettings) {
  return { dest: 'browser', source: s.source, color: s.color, res: s.res, duplex: s.source === 'feeder' && s.duplex };
}

/** GET /api/scans -> the scans, newest first, image URLs under the station's base. */
export function readScans(json: unknown, base: string): Scan[] {
  const list = (json as { scans?: unknown[] } | null)?.scans;
  if (!Array.isArray(list)) return [];
  const out: Scan[] = [];
  for (const raw of list) {
    const r = raw as {
      id?: unknown; time?: string; source?: string; color?: string; res?: number; duplex?: boolean;
      original?: unknown; images?: { file?: unknown; w?: number; h?: number; bytes?: number }[]; s?: number;
    };
    if (typeof r?.id !== 'number' || !Array.isArray(r.images)) continue;
    const images = r.images
      .filter((i) => typeof i?.file === 'string' && /^scan-\d{4,8}-\d{1,3}\.jpg$/.test(i.file as string))
      .map((i) => ({ file: i.file as string, url: fileUrl(base, 'scans', i.file as string), w: i.w, h: i.h, bytes: i.bytes }));
    if (images.length === 0) continue;
    out.push({
      id: r.id, time: r.time, source: r.source ?? 'glass', color: r.color, res: r.res, duplex: r.duplex,
      what: describeOriginal(r.original), images, s: r.s,
    });
  }
  return out.sort((a, b) => b.id - a.id);
}

/** A scan record's `original`: a name (glass), a list of sheets (feeder), or nothing. */
function describeOriginal(o: unknown): string {
  if (typeof o === 'string') return o;
  if (Array.isArray(o)) {
    const n = o.length;
    return n === 0 ? '' : `${n} ${n === 1 ? 'sheet' : 'sheets'}`;
  }
  return '';
}

/** What the progress line says for GET /api/state -> `scan`. Empty: nothing to say. */
export function scanProgress(s: ScanState | null | undefined): string {
  if (!s?.state) return '';
  const copy = s.dest === 'copy';
  if (s.state === 'running') {
    if (copy) return s.pages ? `Copying… ${s.pages} ${s.pages === 1 ? 'page' : 'pages'} out so far.` : 'Copying…';
    if (s.note?.startsWith('proving')) return 'Checking the scanner with a quick scan of the glass first…';
    if (s.note) return 'The scanner is still warming up after its start; trying again…';
    return s.images ? `Scanning… ${s.images} ${s.images === 1 ? 'image' : 'images'} so far.` : 'Scanning…';
  }
  if (s.state === 'done') {
    if (copy) return `The copy is in the output bin (${s.pages ?? 0} ${s.pages === 1 ? 'page' : 'pages'}).`;
    const n = s.images ?? s.files?.length ?? 0;
    return `Scanned ${n} ${n === 1 ? 'image' : 'images'}${s.s != null ? ` in ${Math.round(s.s)} s` : ''}.`;
  }
  if (s.state === 'failed') return `The ${copy ? 'copy' : 'scan'} failed: ${s.error ?? 'no reason given'}.`;
  return '';
}

/** The visitor can start a scan to the browser now: a document is where the scan reads. */
export function canScan(settings: ScanSettings, glass: string | null, feeder: readonly FeederSheet[], busy: boolean): string | null {
  if (busy) return 'A scan or copy is running.';
  if (settings.source === 'glass' && !glass) return 'Put a document on the glass first.';
  if (settings.source === 'feeder' && feeder.length === 0) return 'Load the document feeder first.';
  return null;
}

/** A short description of a scan for lists and captions. */
export function scanCaption(s: Scan, lib: readonly Original[] = []): string {
  const from = s.source === 'feeder' ? 'feeder' : 'glass';
  const what = s.what ? ` (${titleOf(lib, s.what)})` : '';
  const pages = `${s.images.length} ${s.images.length === 1 ? 'image' : 'images'}`;
  return `Scan ${s.id}, from the ${from}${what}: ${pages}${s.res ? `, ${s.res} dpi` : ''}${s.color === 'grey' ? ', grey' : ''}`;
}
