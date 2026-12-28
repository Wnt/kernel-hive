// How large the words of a paper guide come out, without a browser: for the tests.
// The page's own drawing code runs on a canvas that only counts the widths of letters.
import { drawManual, type Manual } from './hall/manualPage';

/** The widths of Arial's letters in thousandths of their size, as the hall's fonts are about as wide. */
const PLAIN: [number, string][] = [
  [205, "'|ijl"], [278, ' !,./:;I[\\]ft'], [338, '()-`r{}"'], [389, '*'], [500, '^Jcksvxyz'], [584, '+<=>~'], [611, 'FTZ'],
  [667, '&ABEKPSVXY'], [722, 'CDHNRUw'], [778, 'GOQ'], [833, 'Mm'], [889, '%'], [944, 'W'], [1015, '@'],
];
const BOLD: [number, string][] = [
  [278, " ',./I\\ijl|"], [333, '!()-:;[]`ft'], [389, '*r{}'], [500, 'z"'], [611, '?FLTZbdghnopqu'], [667, 'EPSVXY'],
  [722, '&ABCDHKNRU'], [778, 'GOQw'], [833, 'M'], [889, '%m'], [944, 'W'], [975, '@'],
];

function width(font: string, text: string): number {
  const [, weight, size] = /^(\d+) ([\d.]+)px/.exec(font)!;
  const wide = (letter: string) => (font.includes('monospace') ? 602
    : (weight === '700' ? BOLD : PLAIN).find(([, letters]) => letters.includes(letter))?.[0] ?? 556);
  return [...text].reduce((sum, letter) => sum + wide(letter), 0) * Number(size) / 1000;
}

/** The size of page `at`'s words, of 42 where there is room enough. */
export function lettersOf(manual: Manual, at: number): number {
  let [measured, letters] = [false, 0];
  const nothing = () => undefined;
  const pen = {
    font: '', globalAlpha: 1, canvas: {},
    ...Object.fromEntries(['fillRect', 'beginPath', 'roundRect', 'fill', 'moveTo', 'lineTo', 'stroke', 'scale'].map((name) => [name, nothing])),
    measureText: (text: string) => ({ width: width(pen.font, text) }),
    fillText: () => {
      if (!pen.globalAlpha) measured = true;
      else if (measured) letters ||= Number(/^500 (\d+)px/.exec(pen.font)?.[1] ?? 0);
    },
  };
  const { document } = globalThis;
  globalThis.document = { createElement: () => ({ getContext: () => pen }) } as unknown as Document;
  try { drawManual(manual, at, '#000', 700); } finally { globalThis.document = document; }
  return letters;
}
