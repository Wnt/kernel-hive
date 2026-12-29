import { matchesQuery, parseQuery, stationTerms } from '../../ui/grid/stationSearch';
import type { Access, Machine } from './machinesApi';

export const POSITIONS: Array<{ value: Access; label: string }> = [
  { value: 'everyone', label: 'Everyone' },
  { value: 'invited', label: 'Invited visitors' },
  { value: 'nobody', label: 'Nobody' },
];

const RUNNING: Record<string, string> = {
  active: 'running', activating: 'starting', deactivating: 'stopping', inactive: 'stopped', failed: 'failed',
};

export const runs = (machine: string) => RUNNING[machine] ?? 'not known';

/** The rows to show: those that are not open to everyone first, then by name. */
export function shownMachines(rows: readonly Machine[], names: ReadonlyMap<string, string>, search: string) {
  const wanted = parseQuery(search);
  return rows
    .map((row) => ({ ...row, name: names.get(row.id) ?? row.id }))
    .filter(({ id, name }) => matchesQuery(stationTerms({ id, displayName: name, year: '', lineage: '', arch: '' }), wanted))
    .sort((a, b) => Number(a.access === 'everyone') - Number(b.access === 'everyone') || a.name.localeCompare(b.name));
}

/** What to ask before a move that takes the machine from somebody; null when it does not. */
export function question(name: string, from: Access, to: Access): string | null {
  if (to === 'nobody') {
    return `Take ${name} out of use? The machine stops and everybody using it is cut off. Admins cannot use it either.`;
  }
  if (from === 'everyone' && to === 'invited') {
    return `Keep ${name} for invited visitors? The machine starts again, which cuts off everybody using it now.`;
  }
  return null;
}
