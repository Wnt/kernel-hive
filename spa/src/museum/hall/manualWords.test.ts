import { describe, expect, it } from 'vitest';
import type { Manual } from './manualPage';

/** Guides written before docs/lab/PAPER-GUIDES.md that wait for their turn: this list only gets shorter. */
const OLD = new Set<string>([
  'alpine', 'alto', 'amstradcpc', 'apple2e', 'armeval', 'atari800xl', 'atarist', 'bbcmicro', 'besm6', 'bootos',
  'c128', 'c64', 'c64basic', 'cbm2', 'cbm8032', 'cdc6600', 'chokanji', 'cpm22', 'crayconsole', 'craystation',
  'datarover', 'daybreak', 'debian22', 'decos', 'dragon32', 'fmtowns', 'freebsd411', 'freedos', 'gt40', 'its',
  'kc854', 'linux012', 'lisa', 'macsys1', 'magiccap', 'medley', 'minix2', 'mpf2', 'msdoswin1', 'msx2', 'msxturbor',
  'multics', 'mvs38', 'netbsd14', 'newsos', 'ninefront', 'nt4', 'oberon', 'openbsd', 'oricatmos', 'os2warp',
  'palmos', 'palmpc', 'pcbsd', 'pdp1', 'pdp11', 'pdp7', 'perq', 'pet2001', 'plus4', 'redhat62', 'riscos3', 'sculpt',
  'sinclairql', 'slackware', 'star', 'suse64', 'svi328', 'svi328cpm', 'svi728', 'svi738', 'templeos', 'trs80m3',
  'ubuntu', 'vax43bsd', 'vic20', 'vision', 'win2000', 'win311', 'win95', 'win98se', 'winxp', 'xenix', 'zx81',
  'zxspectrum',
]);

const files = import.meta.glob<Manual>('../manuals/*.json', { eager: true, import: 'default' });
const guides = Object.entries(files).map(([path, manual]) => [path.replace(/^.*\/|\.json$/g, ''), manual] as const);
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
  it.each(guides.filter(([id]) => !OLD.has(id)))('%s is short enough to follow', (_, manual) => {
    expect(faults(manual)).toEqual([]);
  });

  it('has no guide on the waiting list that is fit already', () => {
    expect(guides.filter(([id, manual]) => OLD.has(id) && !faults(manual).length).map(([id]) => id)).toEqual([]);
  });
});
