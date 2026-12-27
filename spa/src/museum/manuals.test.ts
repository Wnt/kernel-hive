import { describe, expect, it } from 'vitest';
import { FAX_GUIDES } from './faxGuides';
import { firstStep, forLine, wordsOf, type Manual } from './hall/manualPage';
import spots from './manualSpots.json';

const guides = Object.fromEntries(Object.entries(import.meta.glob<Manual>('./manuals/*.json', { eager: true, import: 'default' }))
  .map(([path, manual]) => [path.replace(/^.*\/|\.json$/g, ''), manual]));
const stations = Object.keys(guides);

/** Guides written before docs/lab/PAPER-GUIDES.md that wait for their turn: this list only gets shorter. */
const OLD = new Set<string>([
  'alpine', 'alto', 'amstradcpc', 'apple2e', 'armeval', 'atari800xl', 'atarist', 'bbcmicro', 'besm6', 'bootos',
  'c128', 'c64', 'c64basic', 'cbm2', 'cbm8032', 'cdc6600', 'chokanji', 'cpm22', 'crayconsole', 'craystation',
  'datarover', 'daybreak', 'debian22', 'decos', 'dragon32', 'fmtowns', 'freebsd411', 'freedos', 'gt40', 'its',
  'kc854', 'linux012', 'lisa', 'macsys1', 'magiccap', 'medley', 'minix2', 'mpf2', 'msdoswin1', 'msx2', 'msxturbor',
  'multics', 'mvs38', 'netbsd14', 'newsos', 'ninefront', 'nt4', 'oberon', 'openbsd', 'oricatmos', 'os2warp',
  'palmos', 'palmpc', 'pcbsd', 'pdp1', 'pdp11', 'pdp7', 'perq', 'pet2001', 'plus4', 'redhat62', 'riscos3', 'sculpt',
  'sinclairql', 'slackware', 'suse64', 'svi328', 'svi328cpm', 'svi728', 'svi738', 'templeos', 'trs80m3',
  'ubuntu', 'vax43bsd', 'vic20', 'vision', 'win2000', 'win311', 'win95', 'win98se', 'winxp', 'xenix', 'zx81',
  'zxspectrum',
]);

const words = (text: string) => text.split(/\s+/).length;

/** What is wrong with a guide by the measures of docs/lab/PAPER-GUIDES.md. */
function faults({ pages }: Manual): string[] {
  const found: string[] = [];
  const say = (wrong: boolean, text: string) => { if (wrong) found.push(text); };
  say(pages.length < 2 || pages.length > 5, `${pages.length} pages: two to five`);
  pages.forEach(({ heading, blocks }, at) => {
    const all = <K extends string>(kind: K) => blocks.flatMap((block) => (kind in block ? [(block as unknown as Record<K, string | string[]>)[kind]] : [])).flat();
    const [steps, texts, notes] = [all('steps'), all('p'), all('note')];
    const tell = (wrong: boolean, text: string) => say(wrong, `page ${at + 1}: ${text}`);
    tell(!at !== (heading === 'What you see'), 'the first page, and no other, is "What you see"');
    tell(!at && !notes.some((note) => note.startsWith('Stuck?')), 'no "Stuck?" note');
    tell(!at && !all('task').length, 'no first task');
    tell(!steps.length || steps.length > 5, `${steps.length} steps: one to five, about four`);
    tell(!all('done').length, 'nothing says how one knows that it worked');
    for (const step of steps) tell(words(step) > 18, `a step of ${words(step)} words: "${step}"`);
    tell(words(texts.join(' ')) > (at ? 30 : 45), `${words(texts.join(' '))} words before the steps`);
    for (const note of notes) tell(words(note) > 30, `a note of ${words(note)} words`);
    tell(all('type').length > 7, 'more than seven lines to type');
    tell(blocks.reduce((sum, block) => sum + ('keys' in block ? block.keys.length : 0), 0) > 5, 'more than five keys');
  });
  return found;
}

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

  it('leave out their pages about telephoning for a visitor without a line', () => {
    const page = { heading: 'a', blocks: [] };
    const manual = { title: 't', subtitle: 's', pages: [page, { ...page, line: true }] };
    expect([true, false].map((line) => forLine(manual, line).pages.length)).toEqual([2, 1]);
    for (const station of stations.filter((id) => !OLD.has(id))) {
      const { pages } = guides[station];
      // They come last, so that the numbers of the other pages hold for everybody.
      const first = pages.findIndex(({ line }) => line);
      expect(first < 0 || (first > 0 && pages.slice(first).every(({ line }) => line)), station).toBe(true);
      for (const { heading, line } of pages) if (/\bfax/i.test(heading)) expect(line, `${station}: ${heading}`).toBe(true);
    }
  });

  it.each(stations.filter((id) => !OLD.has(id)))('%s is short enough to follow', (station) => {
    expect(faults(guides[station])).toEqual([]);
  });

  it('are off the waiting list once they are fit', () => {
    expect(stations.filter((id) => OLD.has(id) && !faults(guides[id]).length)).toEqual([]);
  });

  it.each(stations)('%s: a few pages, each with something on it', (station) => {
    const manual = guides[station];
    expect(manual.title && manual.subtitle).toBeTruthy();
    expect(manual.pages.length).toBeGreaterThan(1);
    expect(manual.pages.length).toBeLessThanOrEqual(5);
    for (const page of manual.pages) {
      expect(page.heading).toBeTruthy();
      expect(page.blocks.length).toBeGreaterThan(0);
      for (const block of page.blocks) {
        const [[kind, content], ...more] = Object.entries(block);
        expect(more).toEqual([]);
        expect(['p', 'task', 'steps', 'done', 'type', 'keys', 'note']).toContain(kind);
        expect(content.length).toBeGreaterThan(0);
        if (kind === 'keys') for (const row of content) expect(row).toHaveLength(2);
      }
      // More would be printed too small to read.
      expect(wordsOf(manual, page).length).toBeLessThan(1500);
    }
  });
});
