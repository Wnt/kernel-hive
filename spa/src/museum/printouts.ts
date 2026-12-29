// What of the printer's sheets a visitor sees in the hall, and what a place on
// the printer does now. No React and no three.js here.
import type { DeviceAction, DeviceFlags } from '../ui/device/deviceTypes';
import { HPM477_DRAWING } from '../ui/device/hpm477/drawing';
import { pageOfSheet, previewOf, type FeederSheet, type Original } from '../ui/device/hpm477/scanner';
import { originText, type Sheet } from '../ui/device/hpm477/sheets';
import type { Page } from './hall/pages';
import type { Scanned } from './hall/printer';
import type { Leaf } from './hall/sheet';

/** The number a job has in the printer, out of a /print-activity key such as "2026-12-23T07:00:00#12". */
export function jobOf(key: string): number | null {
  const [, number] = /#(\d+)$/.exec(key) ?? [];
  return number === undefined ? null : Number(number);
}

/**
 * What the printer beside a machine has in its bin: the sheets of these jobs from that machine, and
 * what came out at the printer itself since the first of them, such as a copy. Nobody sent that.
 */
export const sheetsFrom = (sheets: readonly Sheet[], station: string, jobs: ReadonlySet<number>) => {
  const since = Math.min(...jobs);
  return sheets.filter(({ origin, job }) => origin && job !== undefined && (
    origin.kind === 'network' ? origin.station === station && jobs.has(job) : job > since));
};

/** `written`: a page with what the visitor wrote on it. */
export const leafOf = (sheet: Sheet, nameOf: (station: string) => string | undefined, written: (url: string) => Page = (url) => url): Leaf => ({
  key: sheet.key,
  pages: sheet.pages.map(({ url }) => written(url)),
  words: originText(sheet.origin, nameOf) ?? 'A printed sheet',
});

/** What using a part of the printer does now; null when there is nothing to do with it. */
export function offerOf(parts: readonly string[] | undefined, flags: DeviceFlags): { part: string; label: string; action: DeviceAction } | null {
  for (const id of parts ?? []) {
    const state = HPM477_DRAWING.parts?.find((part) => part.id === id)?.states.find(({ when }) => flags[when]);
    if (state) return { part: id, label: state.label, action: state.action };
  }
  return null;
}

/** The parts that wait for the visitor's hand, such as the door before a paper jam. */
export const callsOf = (flags: DeviceFlags): string[] => (HPM477_DRAWING.parts ?? [])
  .filter(({ attention }) => attention !== undefined && flags[attention]).map(({ id }) => id);

/** Where a sheet is being taken: to the scanner, or off it. */
export type Going = Scanned | 'pile';

/**
 * Which of the printed sheets lie on the glass and in the feeder, by the names the scanner has for
 * them, and what `other` lies on the glass. `moving`: where this visitor takes some, before the
 * printer says so.
 */
export function onScanner(
  sheets: readonly Sheet[], glass: string | null, feeder: readonly FeederSheet[], moving: ReadonlyMap<string, Going> = new Map(),
): { on: Map<string, Scanned>; other: string | null } {
  const on = new Map<string, Scanned>();
  const sheetOf = (name: string) => {
    const page = pageOfSheet(name);
    return page && sheets.find(({ pages }) => pages.some(({ image }) => image.startsWith(page)));
  };
  for (const { front } of feeder) {
    const sheet = sheetOf(front);
    if (sheet) on.set(sheet.key, 'feeder');
  }
  const there = glass && sheetOf(glass);
  if (there) on.set(there.key, 'glass');
  for (const [key, to] of moving) {
    // There is room for one.
    if (to === 'glass') for (const [old, place] of on) if (place === 'glass') on.delete(old);
    if (to === 'pile') on.delete(key);
    else on.set(key, to);
  }
  const taken = [...moving].some(([key, to]) => to === 'glass' || key === glass);
  return { on, other: glass && !there && !taken ? glass : null };
}

/** What lies on the glass, or is in the feeder, that is no sheet of the visitor's: a picture and its words. */
export const documentOf = (name: string, library: readonly Original[], base: string): Leaf => ({
  key: name, pages: [previewOf(base, name)], words: library.find((one) => one.name === name)?.title ?? 'A printed sheet',
});

/** What the hall says when the scanner will not have a sheet. The printer's own words are for who looks after it. */
export function refusalOf(said: string | null): string {
  if (!said || /scanner is running/.test(said)) return 'The scanner is busy';
  if (/feeder is full/.test(said)) return 'The feeder is full';
  if (/too much writing/.test(said)) return 'There is too much written on this sheet';
  if (/slow down|Too many requests/.test(said)) return 'Wait a moment and try again';
  if (/not answering|not running/.test(said)) return 'The printer is not answering';
  console.warn('[museum]', said);
  return 'The scanner did not take the sheet';
}
