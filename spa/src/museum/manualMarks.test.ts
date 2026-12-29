import { describe, expect, it } from 'vitest';
import type { Manual } from './hall/manualPage';
import { plain, runsOf, writeMarked } from './hall/marked';

const guides = Object.entries(import.meta.glob<Manual>('./manuals/*.json', { eager: true, import: 'default' }))
  .map(([path, manual]) => [path.replace(/^.*\/|\.json$/g, ''), manual] as const);

/** A guide's words by whether they may have marks: lines to type and names of keys are set apart as they are. */
function textsOf({ title, subtitle, pages }: Manual) {
  const [marked, bare]: string[][] = [[], [title, subtitle]];
  for (const { heading, blocks } of pages) {
    bare.push(heading);
    for (const block of blocks) {
      // Lines to type may hold any sign: a program has its own brackets.
      if ('type' in block) continue;
      if ('keys' in block) for (const [key, does] of block.keys) { bare.push(key); marked.push(does); }
      else marked.push(...Object.values(block as Record<string, string | string[]>).flat());
    }
  }
  return { marked, bare };
}

/** Words that a hand obeys: they stand in marks. "Type the line below" or "type a name" is no command by itself.
 *  The words within marks are taken out first. */
const UNMARKED: [string, RegExp][] = [
  ['a key', /\b(Enter|Esc|Escape|Backspace|Ctrl|Shift|Caps Lock|Page (Up|Down)|F\d{1,2}|space bar|arrow keys?|([Uu]p|[Dd]own|Left|Right) arrow)\b/],
  ['a key to press', /\b([Pp]ress|[Hh]old) (the )?([A-Z0-9]|Space|Tab|Home|End|Del|Delete|Alt|Option)\b/],
  ['a command', /\b[Tt]ype (?!and\b|the\b|your\b|its\b|it\b|line\b|this line\b|a (line|name|new name|word|small letter)\b)[^.@]{1,40} and press @/],
  ['a label', /\b([Cc]lick|[Tt]ap)( on)? [A-Z]/],
];
const ELSEWHERE = /\bpages? [1-9]|\b(on|from) the first page|\bfirst page tells|\bpage (before|above)\b|\bas page|(?<!we found no way back to )the other pages?\b/i;

describe('the marks of the paper guides', () => {
  it('are taken out for those who hear the words', () => {
    expect(plain('Type `cal 9 1752` and press {Enter}.')).toBe('Type cal 9 1752 and press Enter.');
  });

  it('tell what one types from what one presses', () => {
    expect(runsOf('`a b`, {Esc}')).toEqual([{ kind: 'typed', text: 'a b' }, { kind: 'word', text: ', ' }, { kind: 'pressed', text: 'Esc' }]);
  });

  it('keep a command on one line with its full stop, unless it is longer than a line', () => {
    const lines = (text: string, width: number) => {
      const written: Record<number, string> = {};
      const nothing = () => undefined;
      const pen = {
        beginPath: nothing, roundRect: nothing, fill: nothing, measureText: (words: string) => ({ width: words.length * 10 }),
        fillText: (words: string, _: number, y: number) => { written[y] = `${written[y] ?? ''}${words}|`; },
      } as unknown as CanvasRenderingContext2D;
      writeMarked(pen, text, { x: 0, y: 0, width, weight: 500, size: 10, color: '#000', leading: 1 });
      return Object.values(written);
    };
    expect(lines('Now type `ls -l a`.', 140)).toEqual(['Now|type|', 'ls -l a|.|']);
    expect(lines('Now `aaaaaa bbbbbb`.', 100)).toEqual(['Now|', 'aaaaaa|', 'bbbbbb|.|']);
  });

  it.each(guides)('%s has what one types and presses set apart', (_, manual) => {
    const { marked, bare } = textsOf(manual);
    expect(bare.filter((text) => /[`{}]/.test(text))).toEqual([]);
    const wrong = marked.flatMap((text) => {
      const rest = text.replace(/`[^`]+`|\{[^{}]+\}/g, '@');
      const found = UNMARKED.filter(([, is]) => is.test(rest)).map(([what]) => what);
      if (/[`{}]/.test(rest)) found.push('half a mark');
      return found.map((what) => `${what}: ${text}`);
    });
    expect(wrong).toEqual([]);
  });

  it.each(guides)('%s sends nobody to another page', (_, manual) => {
    expect(textsOf(manual).marked.filter((text) => ELSEWHERE.test(text))).toEqual([]);
  });
});
