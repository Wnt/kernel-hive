// The keys that all PC keyboards here have in common: what stands on them, and how
// they close up for the width of a phone. The keyboards themselves are in pcBoards.ts.
import type { Glyph } from '../../ui/device/deviceTypes';
import type { BoardKey, BoardPage, Mark } from './boardTypes';

/** Sizes of the print, in pixels on a key as wide as a thumb needs. */
export interface Print { letter: number; pair: number; word: number }

export const PAIRS: Record<string, string> = {
  Backquote: '~`', Digit1: '!1', Digit2: '@2', Digit3: '#3', Digit4: '$4', Digit5: '%5', Digit6: '^6', Digit7: '&7', Digit8: '*8', Digit9: '(9',
  Digit0: ')0', Minus: '_-', Equal: '+=', BracketLeft: '{[', BracketRight: '}]', Backslash: '|\\', Semicolon: ':;', Quote: '"\'', Comma: '<,',
  Period: '>.', Slash: '?/',
};
const WORDS: Record<string, string> = {
  Escape: 'Esc', PrintScreen: 'Print\nScreen', ScrollLock: 'Scroll\nLock', Pause: 'Pause', CapsLock: 'Caps\nLock', ControlLeft: 'Ctrl', ControlRight: 'Ctrl',
  AltLeft: 'Alt', AltRight: 'Alt', Insert: 'Insert', Home: 'Home', PageUp: 'Page\nUp', Delete: 'Delete', End: 'End', PageDown: 'Page\nDown', NumLock: 'Num\nLock',
};
const SIGNED: Record<string, [string, Glyph]> = {
  Tab: ['Tab', 'tab'], Backspace: ['Backspace', 'backspace'], Enter: ['Enter', 'enter'], ShiftLeft: ['Shift', 'shift'], ShiftRight: ['Shift', 'shift'],
};
const ARROWS: Record<string, Glyph> = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right' };
const PAD: Record<string, [string, string | null]> = {
  Numpad7: ['7', 'Home'], Numpad8: ['8', 'up'], Numpad9: ['9', 'PgUp'], Numpad4: ['4', 'left'], Numpad5: ['5', null], Numpad6: ['6', 'right'],
  Numpad1: ['1', 'End'], Numpad2: ['2', 'down'], Numpad3: ['3', 'PgDn'], Numpad0: ['0', 'Ins'], NumpadDecimal: ['.', 'Del'],
  NumpadDivide: ['/', null], NumpadMultiply: ['*', null], NumpadSubtract: ['-', null], NumpadAdd: ['+', null],
};
const NAMES: Record<string, string> = {
  Space: 'Space', NumpadEnter: 'Enter on the number pad', MetaLeft: 'Windows', MetaRight: 'Windows', ContextMenu: 'Menu',
  ArrowUp: 'Up', ArrowDown: 'Down', ArrowLeft: 'Left', ArrowRight: 'Right', Backspace: 'Backspace',
};

export const wordMarks = (text: string, size: number): Mark[] => {
  const lines = text.split('\n');
  return lines.map((line, i) => ({ text: line, x: 0.1, y: lines.length > 1 ? 0.3 + i * 0.36 : 0.36, size }));
};

export function pcMarks(id: string, print: Print): Mark[] {
  const letter = /^Key(.)$/.exec(id)?.[1];
  if (letter) return [{ text: letter, x: 0.14, y: 0.38, size: print.letter }];
  if (PAIRS[id]) return [...PAIRS[id]].map((text, i) => ({ text, x: 0.15, y: i ? 0.74 : 0.27, size: print.pair }));
  if (SIGNED[id]) {
    const [text, glyph] = SIGNED[id];
    return [{ text, x: 0.1, y: 0.28, size: print.word }, { glyph, x: 0.26, y: 0.7, size: print.word * 0.62 }];
  }
  if (ARROWS[id]) return [{ glyph: ARROWS[id], x: 0.5, y: 0.46, size: print.letter * 0.5 }];
  if (PAD[id]) {
    const [figure, second] = PAD[id];
    const top: Mark = { text: figure, x: 0.14, y: 0.33, size: print.letter * 0.92 };
    if (!second) return [top];
    return [top, second in { up: 1, down: 1, left: 1, right: 1 } ? { glyph: second as Glyph, x: 0.24, y: 0.78, size: print.word * 0.45 }
      : { text: second, x: 0.12, y: 0.79, size: print.word * 0.9 }];
  }
  if (id.startsWith('Meta')) return [{ sign: 'win', x: 0.44, y: 0.46, size: print.word * 0.85 }];
  if (id === 'ContextMenu') return [{ sign: 'menu', x: 0.44, y: 0.46, size: print.word * 0.8 }];
  if (id === 'NumpadEnter') return wordMarks('Enter', print.word);
  if (/^F\d+/.test(id)) return wordMarks(id.split('.')[0], print.word * 1.1);
  return WORDS[id] ? wordMarks(WORDS[id], print.word) : [];
}

export function pcName(id: string): string {
  if (NAMES[id]) return NAMES[id];
  if (PAIRS[id]) return PAIRS[id][1];
  if (PAD[id]) return `${PAD[id][0]} on the number pad`;
  return id.replace(/^Key/, '').replace(/\..*$/, '').replace(/(Lock|Screen|Up|Down)$/, ' $1').replace(/(Left|Right)$/, '').replace('Control', 'Ctrl');
}

/**
 * A figure on the number pad is a figure, whatever the machine's Num Lock says: many start with it off, and the page
 * cannot see it. For a keyboard that has the ways about on keys of their own.
 */
export const PAD_FIGURES: Record<string, string[]> = { ...Object.fromEntries([...'0123456789'].map((n) => [`Numpad${n}`, [`Digit${n}`]])), NumpadDecimal: ['Period'] };

/** One row of keys: an id and its width, or a width alone for a gap. */
export type Row = (string | [string, number] | number)[];

export const LETTER_ROWS = ['QWERTYUIOP', 'ASDFGHJKL', 'ZXCVBNM'].map((row) => [...row].map((letter) => `Key${letter}`));
export const DIGITS = [...'1234567890'].map((digit) => `Digit${digit}`);

/** Lays rows of keys out from a corner, a pitch apart. */
export function rows(all: Row[], place: (id: string) => Pick<BoardKey, 'name' | 'tone' | 'marks'>, x0 = 0, y0 = 0, h = 1): BoardKey[] {
  return all.flatMap((row, r) => {
    let x = x0;
    return row.flatMap((entry) => {
      if (typeof entry === 'number') { x += entry; return []; }
      const [id, w] = typeof entry === 'string' ? [entry, 1] : entry;
      const key = { ...place(id), id, x, y: y0 + r * h, w, h };
      x += w;
      return [key];
    });
  });
}

/** The width of a phone in keys: the ten figures, and the half key the letters stand out to the right. */
export const NARROW = 10.5;

type Placed = Pick<BoardKey, 'name' | 'tone' | 'marks'>;

/**
 * The keys of a PC keyboard closed up for a phone, each as it is on the real one. What a
 * small keyboard has only with Fn is made in its way (`make`), or left out with null.
 */
export function narrowPc(full: BoardPage, make: (id: string) => Placed | null): BoardPage[] {
  const has = new Map<string, Placed>(full.keys.map(({ id, name, tone, marks }) => [id, { name, tone, marks }]));
  const find = (id: string) => has.get(id) ?? make(id);
  const place = (id: string) => find(id)!;
  // An old keyboard has no Windows keys: their places stay empty.
  const known = (row: Row): Row => row.map((entry) => {
    if (typeof entry === 'number') return entry;
    const [id, w] = typeof entry === 'string' ? [entry, 1] : entry;
    return find(id) ? entry : w;
  });
  const page = (id: BoardPage['id'], all: Row[], more: BoardKey[] = []): BoardPage => ({
    id, w: NARROW, h: all.length, keys: [...rows(all.map(known), place), ...more],
  });
  const half = (id: string): [string, number] => [id, 1.5];
  const wide = 1.625;
  const tall = (id: string, y: number): BoardKey[] => (find(id) ? [{ ...place(id), id, x: 4 + 3 * wide, y, w: wide, h: 2 }] : []);
  const padded = has.has('Numpad7');
  const pad = (...ids: string[]): Row => ids.map((id) => [id, wide]);
  const pages = [
    page('main', [
      DIGITS,
      [0.5, ...LETTER_ROWS[0]],
      [0.75, ...LETTER_ROWS[1]],
      [['ShiftLeft', 1.25], ...LETTER_ROWS[2], ['Backspace', 2.25]],
      [['ControlLeft', 1.25], ['AltLeft', 1.25], ['Space', 4], 'Comma', 'Period', ['Enter', 2]],
    ]),
    page('more', [
      ['Escape', 'F1', 'F2', 'F3', 'F4', 'F5', 'F6'].map(half),
      ['Tab', 'F7', 'F8', 'F9', 'F10', 'F11', 'F12'].map(half),
      ['Backquote', 'Minus', 'Equal', 'BracketLeft', 'BracketRight', 'Backslash', 'Semicolon', 'Quote', 'Slash', half('AltLeft')],
      [...['ShiftLeft', 'Insert', 'Home', 'PageUp'].map(half), 1.5, half('ArrowUp')],
      ['ControlLeft', 'Delete', 'End', 'PageDown', 'ArrowLeft', 'ArrowDown', 'ArrowRight'].map(half),
      ...(padded ? [] : [['CapsLock', 'MetaLeft', 'ContextMenu', 'AltRight', 'PrintScreen', 'ScrollLock', 'Pause'].map(half)]),
    ]),
  ];
  return padded ? [
    ...pages,
    page('pad', [
      [['PrintScreen', 1.75], ['ScrollLock', 1.75], 0.5, ...pad('NumLock', 'NumpadDivide', 'NumpadMultiply', 'NumpadSubtract')],
      [['Pause', 1.75], ['CapsLock', 1.75], 0.5, ...pad('Numpad7', 'Numpad8', 'Numpad9')],
      [['MetaLeft', 1.75], ['ContextMenu', 1.75], 0.5, ...pad('Numpad4', 'Numpad5', 'Numpad6')],
      [['ShiftLeft', 1.75], ['ControlLeft', 1.75], 0.5, ...pad('Numpad1', 'Numpad2', 'Numpad3')],
      [['AltLeft', 1.75], ['Delete', 1.75], 0.5, ['Numpad0', 2 * wide], ['NumpadDecimal', wide]],
    ], [...tall('NumpadAdd', 1), ...tall('NumpadEnter', 3)]),
  ] : pages;
}
