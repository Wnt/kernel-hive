import { describe, expect, it } from 'vitest';
import { fleetFor, type FleetEntry } from './fleetTable';

describe('fleetFor', () => {
  const doc = {
    schemaVersion: 1 as const,
    tierLabels: {},
    entries: [{ id: 'win95', listed: true }, { id: 'android', listed: false }] as FleetEntry[],
  };
  const ids = (role: string) => fleetFor(role, doc).entries.map(({ id }) => id);

  it('leaves stations that are not on display out for a guest only', () => {
    expect(ids('guest')).toEqual(['win95']);
    for (const role of ['admin', 'viewer', 'anon']) expect(ids(role)).toEqual(['win95', 'android']);
  });

  it('passes on a table that is loading or missing', () => {
    expect(fleetFor('guest', undefined)).toBeUndefined();
    expect(fleetFor('guest', null)).toBeNull();
  });
});
