import { describe, expect, it } from 'vitest';
import type { EnrichedVM } from '../types';
import { renderedEntries } from '../data/lineupFixture';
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
  it('finds what a shorthand stands for', () => {
    expect(find('w2k')).toEqual(['win2000', 'w2kalpha']);
  });
  it('still goes by name, hardware and year', () => {
    expect(find(' commodore 64 b')).toEqual(['c64basic']);
    expect(find('alphastation')).toEqual(['w2kalpha']);
    expect(find('1999')).toEqual(['w2kalpha']);
  });
  it('finds the family too, and nothing for words that say nothing', () => {
    expect(find('symbian')).toEqual(['nokia9300']);
    expect(find('nothing like it')).toEqual([]);
    expect(find('?')).toEqual([]);
    expect(find('constructor')).toEqual([]);
  });
});

// The real lineup: what is wrong with a search shows only among all the machines.
const all = (renderedEntries as unknown as EnrichedVM[]).map((vm) => ({ vm, year: vm.era_year ?? vm.year }));
const found = (words: string) => findMachines(all, words, () => undefined);
const ids = (words: string) => found(words).map(({ vm }) => vm.id);

describe('the search among all the machines', () => {
  it('finds with win2 what win2k finds', () => {
    expect(ids('win2')).toEqual(['win2000', 'w2kalpha', 'proliant380', 'win2008']);
    expect(ids('win2k')).toEqual(['win2000', 'w2kalpha', 'proliant380']);
  });
  it('does not stop at the machines with the word in their name', () => {
    expect(ids('solaris')[0]).toBe('solaris');
    expect(ids('solaris')).toEqual(expect.arrayContaining(['v120', 'ultra80', 'ultra45', 'blade1000', 'voyager', 'ultra40']));
    expect(ids('hpux')).toEqual(['hpuxvue', 'c3700', 'hp370']);
    expect(ids('apple')).toEqual(expect.arrayContaining(['apple2', 'xserve', 'macos9', 'g5', 'lisa']));
  });
  it('puts the names before what only runs there or belongs to the family', () => {
    expect(ids('ibm').slice(0, 4)).toEqual(['aix432', 'mvs38', 'ps2m80', 'p5550q']);
    expect(ids('os 2')[0]).toBe('os2warp');
  });
  it('keeps its order while one types windows, with the names that begin with it first', () => {
    for (const words of ['wi', 'win', 'wind', 'windows']) {
      const names = found(words).map(({ vm }) => vm.displayName);
      const begin = names.filter((name) => name.startsWith('Windows'));
      expect(begin.length).toBeGreaterThan(8);
      expect(names.slice(0, begin.length), words).toEqual(begin);
      expect(begin, words).toEqual(found('windows').map(({ vm }) => vm.displayName).slice(0, begin.length));
    }
  });
  it('says what a machine runs when its name does not show why it is there', () => {
    const asides = new Map(found('win2').map(({ vm, aside }) => [vm.id, aside]));
    expect(asides.get('proliant380')).toBe('Windows 2000 Server');
    expect(asides.get('win2008')).toBe('Windows Server 2008');
    expect(asides.get('win2000')).toBeUndefined();
    expect(found('caos')[0].aside).toBe('CAOS 4.2');
  });
  it.each([
    'win2k', 'windows 2000', 'winxp', 'macosx', 'mac os 9', 'solaris', 'redhat', 'red hat linux', 'os/2 warp', 'hpux', 'unix', 'freebsd',
    'amiga 500', 'commodore 64', 'c64', 'spectrum', 'nextstep', 'msdos', 'speccy', 'pdp11',
  ])('only ever narrows while one types %s', (words) => {
    for (let typed = 3; typed <= words.length; typed += 1) {
      const before = ids(words.slice(0, typed - 1));
      expect(ids(words.slice(0, typed)).filter((id) => !before.includes(id)), words.slice(0, typed)).toEqual([]);
    }
  });
  it('finds a machine by a program on it', () => {
    for (const words of ['bob', 'microsoft bob', 'chip\'s challenge']) expect(ids(words), words).toContain('win311');
  });
  it('finds every machine by its own name, among the first', () => {
    for (const { vm } of all) expect(ids(vm.displayName).slice(0, 3), vm.displayName).toContain(vm.id);
  });
});
