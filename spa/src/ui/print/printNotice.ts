// ============================================================================
//  ui/print/printNotice — "your station is printing": the notice's logic.
//  ---------------------------------------------------------------------------
//  When a station that prints (registry retronet plane `print`) sends a job to
//  the HP M477 (`hpm477`), the printer's own front end sees it (emulator
//  delivery station-6, E6): `/api/state.printing` and `/api/jobs` name every
//  job's sender, its state and its pages. GET /print-activity
//  (scripts/serve/print_activity_route.py) maps the sender to a station
//  through the registry and answers this station's newest jobs. This module is
//  the pure half: jobs in, ONE notice out. PrintActivity.tsx draws it and owns
//  the timers.
//
//  One notice per job: a job the visitor dismissed never comes back, and a
//  newer job replaces an older notice rather than stacking a second one.
//  "Printed" is a fact about THIS job now: the printer counted its pages out
//  (state `done` with pages), even when two stations print at once.
// ============================================================================

import { PRINTER_STATION } from '../grid/printPlane';

const PRINTER_ID = PRINTER_STATION;
const PRINTER_NAME = 'the HP M477 printer';
export const POLL_MS = 3000;
/** While a job is on its way through the printer: the visitor waits for the sheet. */
export const POLL_OPEN_MS = 1000;
/** A "printed" notice leaves on its own after this; "printing" never does. */
export const PRINTED_LINGER_MS = 45_000;

type JobState = 'receiving' | 'waiting' | 'printing' | 'done' | 'no-pages' | 'lost' | 'unknown';

export interface PrintJob {
  /** Unique across restarts of the printer. */
  key: string;
  state: JobState;
  proto: string | null;
  sides: number;
  /** Pages of the job that are out. */
  pages: number;
  opened: string | null;
}

export interface PrintActivityAnswer {
  printer: string;
  jobs: PrintJob[];
  jammed: boolean;
  offline?: boolean;
}

/** printing: received, waiting in the printer or coming out. printed: its pages are in the bin.
 *  attention: the printer jammed while the job was open. */
export type NoticeStage = 'printing' | 'printed' | 'attention';

export interface Notice {
  job: string;
  stage: NoticeStage;
}

const OPEN: readonly JobState[] = ['receiving', 'waiting', 'printing'];
export const isOpen = (j: PrintJob): boolean => OPEN.includes(j.state);

/** The stage a job shows, or null when it shows nothing (it printed nothing, or the unit went away). */
export function stageOf(job: PrintJob, jammed: boolean): NoticeStage | null {
  if (isOpen(job)) return jammed ? 'attention' : 'printing';
  if (job.state === 'done' && job.pages > 0) return 'printed';
  return null;
}

/** Jobs already finished when the page opened: they never replay. */
export function finishedKeys(a: PrintActivityAnswer): string[] {
  return a.jobs.filter((j) => !isOpen(j)).map((j) => j.key);
}

/** One poll into the notice: the newest job with something to show that this visitor has not
 *  dismissed and did not find finished on arrival. `ignore` holds both. */
export function noticeFrom(a: PrintActivityAnswer, ignore: ReadonlySet<string>): Notice | null {
  for (let i = a.jobs.length - 1; i >= 0; i -= 1) {
    const j = a.jobs[i];
    if (ignore.has(j.key)) continue;
    const stage = stageOf(j, a.jammed);
    if (stage) return { job: j.key, stage }; // a newer job that printed nothing does not hide an older one
  }
  return null;
}

export function noticeText(stage: NoticeStage): string {
  switch (stage) {
    case 'printing': return `Printing on ${PRINTER_NAME}…`;
    case 'printed': return 'Printed: take your page';
    case 'attention': return `${PRINTER_NAME[0].toUpperCase()}${PRINTER_NAME.slice(1)} needs attention: paper jam`;
  }
}

export const PRINTER_PATH = `/os/${PRINTER_ID}`;
/** A second window sized for the printer's drawing (panel, trays, output bin). */
export const BESIDE_TARGET = 'kh-printer';
export const BESIDE_FEATURES = 'popup=yes,width=980,height=820';

export function pollUrl(station: string): string {
  return `/print-activity?${new URLSearchParams({ station }).toString()}`;
}
