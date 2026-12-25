import { describe, expect, it } from 'vitest';
import type { RuntimeVMManifestEntry } from '../types';
import { closeMachines } from './useManifest';

const ROWS = ['win11', 'irix', 'lisa'].map((id) => ({
  id, transport: 'streamhost', signalEndpoint: `/signal/${id}.json`,
})) as RuntimeVMManifestEntry[];

describe('closeMachines', () => {
  it('leaves a picture and a card of the machines this visitor cannot use', () => {
    const rows = closeMachines(ROWS, { win11: 'invited', irix: 'nobody' });
    expect(rows.map(({ id, transport, signalEndpoint, closed }) => [id, transport, signalEndpoint, closed])).toEqual([
      ['win11', 'showcase', null, 'invited'],
      ['irix', 'showcase', null, 'nobody'],
      ['lisa', 'streamhost', '/signal/lisa.json', undefined],
    ]);
  });
  it('changes nothing when none is closed', () => {
    expect(closeMachines(ROWS, undefined)).toEqual(ROWS);
  });
});
