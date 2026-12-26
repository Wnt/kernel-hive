import type { EnrichedVM } from '../types';
import { aliasOf, matchesQuery, parseQuery, stationTerms } from '../ui/grid/stationSearch';

interface Found { vm: EnrichedVM; year: number | string }

/**
 * The machines the typed words name, the nearest first. A machine goes by its name, its
 * short name ("c64"), its hardware and its year. A known shorthand ("w2k") finds what it
 * stands for too, and words that name no machine are looked for as on the 2D page.
 */
export function findMachines<T extends Found>(rows: readonly T[], words: string, hardwareOf: (row: T) => string | undefined): T[] {
  const wanted = words.trim().toLowerCase();
  const named = rows.filter((row) => `${row.vm.displayName} ${row.vm.id} ${hardwareOf(row) ?? ''} ${row.year}`.toLowerCase().includes(wanted));
  if (named.length && !aliasOf(wanted)) return named;
  const query = parseQuery(wanted);
  if (!query.length) return named;
  return [...named, ...rows.filter((row) => !named.includes(row) && matchesQuery(stationTerms(row.vm), query))];
}
