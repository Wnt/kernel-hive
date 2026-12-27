import { describe, expect, it } from 'vitest';
import { FAX_GUIDES } from './faxGuides';
import { firstStep, wordsOf, type Manual } from './hall/manualPage';
import spots from './manualSpots.json';

const guides = Object.fromEntries(Object.entries(import.meta.glob<Manual>('./manuals/*.json', { eager: true, import: 'default' }))
  .map(([path, manual]) => [path.replace(/^.*\/|\.json$/g, ''), manual]));
const stations = Object.keys(guides);

describe('the paper guides', () => {
  it('each have a place in the hall, and no place is without its guide', () => {
    const placed = new Set(Object.keys(spots).map((key) => key.split('/')[1]));
    expect([...placed].sort()).toEqual([...stations].sort());
  });

  it('about nothing but faxing are known, for they are put away from visitors without a line', () => {
    expect(stations.filter((station) => guides[station].pages[0].heading === 'Send a fax').sort()).toEqual([...FAX_GUIDES].sort());
  });

  it('count their steps on over lines to type, and from one again after other words', () => {
    const [steps, type] = [{ steps: ['a', 'b'] }, { type: ['c'] }];
    const blocks = [steps, type, steps, type, steps, { p: 'd' }, steps];
    expect([0, 2, 4, 6].map((at) => firstStep(blocks, at))).toEqual([1, 3, 5, 1]);
  });

  it.each(stations)('%s: a few pages, each with something on it', (station) => {
    const manual = guides[station];
    expect(manual.title && manual.subtitle).toBeTruthy();
    expect(manual.pages.length).toBeGreaterThan(1);
    expect(manual.pages.length).toBeLessThan(5);
    for (const page of manual.pages) {
      expect(page.heading).toBeTruthy();
      expect(page.blocks.length).toBeGreaterThan(0);
      for (const block of page.blocks) {
        const [[kind, content], ...more] = Object.entries(block);
        expect(more).toEqual([]);
        expect(['p', 'steps', 'type', 'keys', 'note']).toContain(kind);
        expect(content.length).toBeGreaterThan(0);
        if (kind === 'keys') for (const row of content) expect(row).toHaveLength(2);
      }
      // More would be printed too small to read.
      expect(wordsOf(manual, page).length).toBeLessThan(1500);
    }
  });
});
