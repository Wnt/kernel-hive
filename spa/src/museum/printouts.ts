// What of the printer's sheets a visitor sees in the hall, and what a place on
// the printer does now. No React and no three.js here.
import type { DeviceAction, DeviceFlags } from '../ui/device/deviceTypes';
import { HPM477_DRAWING } from '../ui/device/hpm477/drawing';
import { originText, type Sheet } from '../ui/device/hpm477/sheets';
import type { Leaf } from './hall/heldSheets';

/** The number a job has in the printer, out of a /print-activity key such as "2026-12-23T07:00:00#12". */
export function jobOf(key: string): number | null {
  const [, number] = /#(\d+)$/.exec(key) ?? [];
  return number === undefined ? null : Number(number);
}

/** The sheets that came of these jobs from one station: what the visitor printed there. */
export const sheetsFrom = (sheets: readonly Sheet[], station: string, jobs: ReadonlySet<number>) => sheets.filter(({ origin, job }) => (
  origin?.kind === 'network' && origin.station === station && job !== undefined && jobs.has(job)));

export const leafOf = (sheet: Sheet, nameOf: (station: string) => string | undefined): Leaf => ({
  key: sheet.key,
  pages: sheet.pages.map(({ url }) => url),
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
