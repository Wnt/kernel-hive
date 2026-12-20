// ============================================================================
//  ui/print/printActivity — "your station is printing": the notice's logic.
//  ---------------------------------------------------------------------------
//  When a station that prints (registry retronet plane `print`) sends a job to
//  the HP M477 (`hpm477`), labhost sees it on the printer's tap
//  (scripts/retronet/hpm477_print_activity.py) and GET /print-activity answers
//  it (scripts/serve/print_activity_route.py). This module is the pure half:
//  events in, ONE notice out, and the page check that turns "printing" into
//  "printed". PrintActivity.tsx draws it and owns the timers.
//
//  One notice per job: a job the visitor dismissed never comes back, and a
//  newer job replaces an older notice rather than stacking a second one.
//
//  "Printed" is a correlation, not a fact about THIS job: the printer's page
//  records carry no sender yet (emulator request E6), so the first page that
//  arrives in the output bin after the job started is taken to be its page.
//  Two stations printing at once can swap pages; the notice still sends the
//  visitor to the right printer.
// ============================================================================

import { PRINTER_STATION } from '../grid/printPlane';

export const PRINTER_ID = PRINTER_STATION;
const PRINTER_NAME = 'the HP M477 printer';
export const POLL_MS = 3000;
export const PAGES_POLL_MS = 4000;
/** The printer takes ~20-50 s from a job's last byte to a delivered page. */
export const PAGES_GIVE_UP_MS = 180_000;
/** A "printed" notice leaves on its own after this; "printing" never does. */
export const PRINTED_LINGER_MS = 45_000;

export interface PrintEvent {
  seq: number;
  phase: 'started' | 'done';
  job: string;
  station: string;
  proto: string;
  started_at: number;
  ended_at?: number;
  bytes?: number;
}

export interface PrintActivityAnswer {
  printer: string;
  seq: number;
  events: PrintEvent[];
  offline?: boolean;
}

/** printing: the job is on the wire. sent: the connection closed, the page is
 *  on its way. printed: a new page is in the output bin. attention: a new page
 *  jammed. */
export type NoticeStage = 'printing' | 'sent' | 'printed' | 'attention';

export interface Notice {
  job: string;
  stage: NoticeStage;
  /** Wall-clock ms the job started (the SYN), for the page correlation. */
  startedAt: number;
}

/** Fold a poll's events into the notice. `dismissed` holds jobs the visitor closed. */
export function applyEvents(
  notice: Notice | null,
  events: readonly PrintEvent[],
  station: string,
  dismissed: ReadonlySet<string>,
): Notice | null {
  let next = notice;
  for (const ev of [...events].sort((a, b) => a.seq - b.seq)) {
    if (ev.station !== station || dismissed.has(ev.job)) continue;
    if (ev.phase === 'started' && next?.job !== ev.job) {
      next = { job: ev.job, stage: 'printing', startedAt: ev.started_at };
    } else if (ev.phase === 'done' && next?.job === ev.job && next.stage === 'printing') {
      next = { ...next, stage: 'sent' };
    } else if (ev.phase === 'done' && next?.job !== ev.job && (!next || next.stage === 'printed')) {
      // The start fell between two polls' windows (or before this page opened
      // and the job was short): the job still reached the printer.
      next = { job: ev.job, stage: 'sent', startedAt: ev.started_at };
    }
  }
  return next;
}

/** GET /mfp/hpm477/api/pages, as much of it as this module reads. */
export interface PagesAnswer {
  tray?: { serial?: number; state?: string; time?: string }[];
  jammed?: { serial?: number }[];
  in_printer?: { serial?: number }[];
}

/** The highest page serial the printer has seen: anything above it is new. */
export function pagesBaseline(pages: PagesAnswer | null): number {
  let top = 0;
  for (const list of [pages?.tray, pages?.jammed, pages?.in_printer]) {
    for (const p of list ?? []) if (typeof p.serial === 'number' && p.serial > top) top = p.serial;
  }
  return top;
}

/** What the printer did since `baseline`: a delivered page, a jam, or nothing yet. */
export function pageOutcome(pages: PagesAnswer | null, baseline: number): 'printed' | 'attention' | null {
  if ((pages?.tray ?? []).some((p) => (p.serial ?? 0) > baseline && (p.state ?? 'delivered') === 'delivered')) {
    return 'printed';
  }
  if ((pages?.jammed ?? []).some((p) => (p.serial ?? 0) > baseline)) return 'attention';
  return null;
}

export function noticeText(stage: NoticeStage): string {
  switch (stage) {
    // A small job's connection closes within a second; to the visitor it is
    // still printing until the page is in the bin.
    case 'printing':
    case 'sent': return `Printing on ${PRINTER_NAME}…`;
    case 'printed': return 'Printed: take your page';
    case 'attention': return `${PRINTER_NAME[0].toUpperCase()}${PRINTER_NAME.slice(1)} needs attention: paper jam`;
  }
}

export const PRINTER_PATH = `/os/${PRINTER_ID}`;
/** A second window sized for the printer's drawing (panel, trays, output bin). */
export const BESIDE_TARGET = 'kh-printer';
export const BESIDE_FEATURES = 'popup=yes,width=980,height=820';

/** The query for the next poll: no `since` on the first, so old jobs never replay. */
export function pollUrl(station: string, since: number | null): string {
  const q = new URLSearchParams({ station });
  if (since !== null) q.set('since', String(since));
  return `/print-activity?${q.toString()}`;
}
