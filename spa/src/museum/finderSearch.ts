import type { EnrichedVM } from '../types';
import { parseQuery, rankOf, stationTerms, terms as termsOf, type StationTerms } from '../ui/grid/stationSearch';

interface Found { vm: EnrichedVM; year: number | string }

/** What each row is found by, and its name alone: worked out once, not at every key. */
const known = new WeakMap<Found, { all: StationTerms; name: StationTerms }>();

/** What a machine runs, from its label "1988 · KC 85/4 (CAOS 4.2)" without the year and the name that stand beside it. */
function runsOn({ displayName, eraLabel = '' }: EnrichedVM): string {
  const name = new Set(termsOf(displayName));
  return eraLabel.split(/ [·—] | \(|\)/).slice(1).filter((part) => termsOf(part).some((term) => !name.has(term))).join(' · ');
}

/**
 * The machines that answer to the typed words, the best match first and the order of the
 * hall among equals. `aside` is what else to say of one whose name does not show why it
 * is here: what it runs, such as Windows 2000 Server on a Compaq ProLiant.
 */
export function findMachines<T extends Found>(
  rows: readonly T[], words: string, hardwareOf: (row: T) => string | undefined,
): (T & { aside?: string })[] {
  const query = parseQuery(words);
  if (!query.length) return [];
  return rows.flatMap((row) => {
    const { vm, year } = row;
    const terms = known.get(row) ?? {
      all: stationTerms({ ...vm, year, hardware: hardwareOf(row) }),
      name: stationTerms({ id: '', displayName: vm.displayName, year, lineage: '', arch: '' }),
    };
    known.set(row, terms);
    const rank = rankOf(terms.all, query);
    if (rank === null) return [];
    const named = rankOf(terms.name, query) !== null;
    const runs = runsOn(vm);
    return [{ rank, row: named || !runs ? row : { ...row, aside: runs } }];
  }).sort((a, b) => a.rank - b.rank).map(({ row }) => row);
}
