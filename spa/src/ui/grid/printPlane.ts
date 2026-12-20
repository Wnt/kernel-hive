// Print plane on the station grid: which cards print to the HP M477 (or are it),
// and the "Can print" filter toggle. Pure, so the badge and filter share one
// definition and are unit-testable. The fact comes from the manifest's `print`
// field (registry retronet.planes / mfp block via emit_gallery_manifest).

import type { VMManifestEntry } from '../../types';

type PrintFact = Pick<VMManifestEntry, 'print'>;

/** The station every client prints to. */
export const PRINTER_STATION = 'hpm477';

/** Short chip text, or null when the station has nothing to do with printing. */
export function printChipLabel(vm: PrintFact): string | null {
  if (vm.print === 'client') return 'Prints';
  if (vm.print === 'printer') return 'Network printer';
  return null;
}

/** Tooltip and accessible name for the chip. */
export function printChipTitle(vm: PrintFact): string | null {
  if (vm.print === 'client') return 'Prints to the HP M477 over the retronet: open the printer';
  if (vm.print === 'printer') return 'The HP M477 network printer the other stations print to';
  return null;
}

/** Should this station show when the "Can print" toggle is on? Clients only:
 *  the printer is not something that prints to itself. */
export function matchesCanPrint(vm: PrintFact): boolean {
  return vm.print === 'client';
}

/** How many stations the toggle would show; 0 hides the toggle entirely. */
export function countCanPrint(vms: readonly PrintFact[]): number {
  return vms.filter(matchesCanPrint).length;
}

/** Where a client's chip goes: the printer station. The printer's own chip goes nowhere (the card is it). */
export function printerPath(vm: PrintFact): string | null {
  return vm.print === 'client' ? `/os/${PRINTER_STATION}` : null;
}
