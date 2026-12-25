import { describe, expect, it } from 'vitest';
import type { EnrichedVM } from '../types';
import { findMachines } from './finderSearch';

const row = (id: string, displayName: string, year: number, lineage = '') => (
  { vm: { id, displayName, year, lineage, arch: '' } as unknown as EnrichedVM, year });
const rows = [
  row('suse64', 'SuSE Linux 6.4', 2000), row('c64', 'Commodore 64 (GEOS)', 1982), row('c64basic', 'Commodore 64 BASIC', 1982),
  row('win2000', 'Windows 2000', 2000), row('w2kalpha', 'Windows 2000 for Alpha', 1999), row('zxspectrum', 'ZX Spectrum', 1982),
  row('nokia9300', 'Nokia 9300 Communicator', 2005, 'Symbian'),
];
const find = (words: string) => findMachines(rows, words, ({ vm }) => (vm.id === 'w2kalpha' ? 'AlphaStation 500' : undefined)).map(({ vm }) => vm.id);

describe('the search in the hall', () => {
  it('knows machines by their short names', () => {
    expect(find('C64')).toEqual(['c64', 'c64basic']);
    expect(find('speccy')).toEqual(['zxspectrum']);
  });
  it('finds what a shorthand stands for, the named one first', () => {
    expect(find('w2k')).toEqual(['w2kalpha', 'win2000']);
  });
  it('still goes by name, hardware and year', () => {
    expect(find(' commodore 64 b')).toEqual(['c64basic']);
    expect(find('alphastation')).toEqual(['w2kalpha']);
    expect(find('1999')).toEqual(['w2kalpha']);
  });
  it('looks further only when nothing has that name', () => {
    expect(find('symbian')).toEqual(['nokia9300']);
    expect(find('nothing like it')).toEqual([]);
    expect(find('?')).toEqual([]);
    expect(find('constructor')).toEqual([]);
  });
});
