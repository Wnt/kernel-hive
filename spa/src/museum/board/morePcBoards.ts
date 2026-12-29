// More PC keyboards of the hall, measured from their models as those in pcBoards.ts. Two of
// the models are a British and an Italian one, but the systems on those machines are set
// to an American keyboard: here the keys say what they type.
import type { Mark } from './boardTypes';
import { block, F, grey, HELVETICA, INK, NAV, PAD, PAIRED, pcBoard, SYSTEM, type Made } from './pcBoard';
import { pcMarks, LETTER_ROWS, type Row } from './pcKeys';

const CLICKED = { side: 4, back: 2, front: 7 };
const PRINT = { letter: 17, pair: 13.5, word: 10 };
const quarter = (...ids: string[]): Row => ids.map((id) => [id, 1.25]);
/** The bottom row of a keyboard from before the Windows key. */
const PLAIN: Row = [['ControlLeft', 1.5], 1, ['AltLeft', 1.5], ['Space', 7], ['AltRight', 1.5], 1, ['ControlRight', 1.5]];
const WINDOWS: Row = [['ControlLeft', 1.5], ...quarter('MetaLeft', 'AltLeft'), ['Space', 5.75], ...quarter('AltRight', 'MetaRight', 'ContextMenu'), ['ControlRight', 1.5]];
const EVEN: Row = [...quarter('ControlLeft', 'MetaLeft', 'AltLeft'), ['Space', 6.25], ...quarter('AltRight', 'MetaRight', 'ContextMenu', 'ControlRight')];

/** The usual 101 to 105 keys: only the gaps between the blocks differ, the bottom row and the Caps Lock. */
function usual({ f = [2, 6.5, 11], figures, nav, pad, bottom, caps, ...rest }: Omit<Made, 'blocks' | 'tall'> & {
  /** Where the three groups of function keys begin, and the blocks on the right. */
  f?: number[];
  nav: number;
  pad: number;
  bottom: Row;
  caps?: number;
}) {
  return pcBoard({
    ...rest,
    figures,
    blocks: [
      { at: [0, 0], rows: [['Escape']] },
      ...f.map((x, i) => ({ at: [x, 0] as [number, number], rows: [F(4 * i + 1, 4 * i + 4)] })),
      { at: [nav, 0], rows: SYSTEM },
      { at: [0, figures], rows: block(bottom, caps) },
      { at: [nav, figures], rows: NAV },
      { at: [pad, figures], rows: PAD },
    ],
    tall: [{ id: 'NumpadAdd', at: [pad + 3, figures + 1] }, { id: 'NumpadEnter', at: [pad + 3, figures + 3] }],
  });
}

export const HP_KU0316 = usual({
  look: { shell: '#2a2a2d', well: '#0a0a0b', tones: { light: '#2b2b2e' }, ink: '#d6d6d2', font: `"Helvetica Neue", ${HELVETICA}`, weight: 400, slope: { side: 4, back: 2, front: 6 }, round: 4 },
  print: { letter: 16, pair: 13, word: 9.5 },
  figures: 1.57, nav: 15.5, pad: 19.05, bottom: WINDOWS, caps: 1.45,
});

/** Dell's from the nineties: light, with grey keys round the letters. */
export const QUIETKEY_LIGHT = usual({
  look: { shell: '#d6d2c5', well: '#77736a', tones: { light: '#e2dfd6', dark: '#a5a199' }, ink: '#1e2026', font: HELVETICA, weight: 400, slope: CLICKED, round: 5 },
  print: PRINT,
  tone: grey,
  figures: 1.38, nav: 15.35, pad: 18.7, bottom: EVEN, caps: 1.3,
});

export const KB7953 = usual({
  look: { shell: '#c9c6b6', well: '#4a4a48', tones: { light: '#d6d3c6' }, ink: '#2a2a2e', font: HELVETICA, weight: 400, slope: CLICKED, round: 4 },
  print: PRINT,
  f: [2, 6.55, 11], figures: 1.5, nav: 15.5, pad: 19, bottom: WINDOWS, caps: 1.3,
});

export const COMPAQ_386 = usual({
  look: { shell: '#cfc6b1', well: '#3b3934', tones: { light: '#d8d2c1', dark: '#8f8b80' }, ink: '#1e1e21', font: HELVETICA, weight: 400, slope: CLICKED, round: 5 },
  print: PRINT,
  tone: grey,
  f: [2.05, 6.62, 11], figures: 2.13, nav: 15.36, pad: 18.82, bottom: PLAIN, caps: 1.42,
});

export const COMPAQ_RT101 = usual({
  look: { shell: '#cfcabb', well: '#45443f', tones: { light: '#d9d5c9' }, ink: INK, font: HELVETICA, weight: 400, slope: { side: 4, back: 2, front: 6 }, round: 4 },
  print: PRINT,
  figures: 1.5, nav: 15.25, pad: 18.5, bottom: PLAIN,
});

export const BEBOX = usual({
  look: { shell: '#cbc4b1', well: '#5d5950', tones: { light: '#d8d2c1', dark: '#a19c8f' }, ink: '#2d2d30', font: HELVETICA, weight: 500, slope: CLICKED, round: 5 },
  print: PRINT,
  tone: grey,
  figures: 1.5, nav: 15.25, pad: 18.5, bottom: EVEN,
});

/** Hitachi's of the Flora Prius. Its Japanese keys beside a short space bar are part of that here. */
export const PRIUS = usual({
  look: { shell: '#dcdcd7', well: '#8b8b86', tones: { light: '#e3e3de' }, ink: '#3a3c42', font: HELVETICA, weight: 400, slope: { side: 4, back: 2, front: 6 }, round: 5 },
  print: PRINT,
  f: [1.9, 6.4, 10.9], figures: 1.45, nav: 15.4, pad: 18.8, bottom: [['ControlLeft', 1.5], 'MetaLeft', ['AltLeft', 1.25], ['Space', 6.5], 'AltRight', 'MetaRight', 'ContextMenu', ['ControlRight', 1.75]],
});

/** ICL's own, a British one. Its UNIX has the American layout here, so that is what stands on the keys; the one beside the left Shift is a second backslash. */
export const ICL = pcBoard({
  look: { shell: '#cfc9ba', well: '#4b4a4c', tones: { light: '#d6d1c6', dark: '#a39d95' }, ink: '#26272b', font: HELVETICA, weight: 400, slope: CLICKED, round: 5 },
  print: PRINT,
  tone: (id) => (id === 'IntlBackslash' ? 'light' : /^F\d/.test(id) ? 'dark' : grey(id)),
  marks: { IntlBackslash: pcMarks('Backslash', PRINT) },
  codes: { IntlBackslash: ['Backslash'] },
  figures: 2.13,
  blocks: [
    { at: [0, 0], rows: [['Escape']] }, ...[2.1, 6.63, 11.08].map((x, i) => ({ at: [x, 0] as [number, number], rows: [F(4 * i + 1, 4 * i + 4)] })), { at: [15.45, 0], rows: SYSTEM },
    { at: [0, 2.13], rows: [
      [...PAIRED, ['Backspace', 2]], [['Tab', 1.5], ...LETTER_ROWS[0], 'BracketLeft', 'BracketRight'], [['CapsLock', 1.25], 0.5, ...LETTER_ROWS[1], 'Semicolon', 'Quote', 'Backslash'],
      [['ShiftLeft', 1.25], 'IntlBackslash', ...LETTER_ROWS[2], 'Comma', 'Period', 'Slash', ['ShiftRight', 2.75]], PLAIN,
    ] },
    { at: [15.45, 2.13], rows: NAV }, { at: [18.76, 2.13], rows: PAD },
  ],
  tall: [{ id: 'NumpadAdd', at: [21.76, 3.13] }, { id: 'NumpadEnter', at: [21.76, 5.13] }],
  enter: { x: 13.75, y: 3.13, w: 1.25, h: 2 },
});

/** Its function keys are low, and Esc is a little wider than the others. */
export const COMPAQ_INTERNET = pcBoard({
  look: { shell: '#c8c2b3', well: '#57534b', tones: { light: '#dcd8cd' }, ink: '#33343a', font: HELVETICA, weight: 400, slope: { side: 4, back: 3, front: 6 }, round: 5 },
  print: PRINT,
  figures: 1.13,
  blocks: [
    { at: [0, 0], h: 0.77, rows: [[['Escape', 1.19], 0.7, ...F(1, 4), 0.5, ...F(5, 8), 0.51, ...F(9, 12)]] },
    { at: [15.25, 0], h: 0.77, rows: SYSTEM },
    { at: [0, 1.13], rows: block([['ControlLeft', 1.5], ...quarter('MetaLeft', 'AltLeft'), ['Space', 5.5], ...quarter('AltRight', 'MetaRight', 'ContextMenu'), ['ControlRight', 1.75]], 1.38) },
    { at: [15.25, 1.13], rows: NAV },
    { at: [18.62, 1.13], rows: PAD },
  ],
  tall: [{ id: 'NumpadAdd', at: [21.62, 2.13] }, { id: 'NumpadEnter', at: [21.62, 4.13] }],
});

/** The 83 keys of the PC and the XT: function keys on the left, and the cursor on the number pad only. */
export const MODEL_F = pcBoard({
  look: { shell: '#cdc9b8', well: '#26282d', tones: { light: '#d4d0c1', dark: '#a39e92' }, ink: '#18191c', font: HELVETICA, weight: 400, slope: { side: 4, back: 2, front: 9 }, round: 5 },
  print: { letter: 17, pair: 13, word: 10 },
  tone: (id) => (id === 'NumpadSubtract' || id === 'NumpadAdd' || id === 'NumpadMultiply' || /^F\d/.test(id) ? 'dark' : grey(id)),
  words: { PrintScreen: 'PrtSc' },
  marks: { NumpadMultiply: [{ text: 'PrtSc', x: 0.1, y: 0.3, size: 10 }, { text: '*', x: 0.15, y: 0.78, size: 15 }] },
  lacks: /^Meta|^ContextMenu$|^F1[12]$|^NumpadDivide$|^NumpadEnter$|^Pause$|^PrintScreen$/,
  figures: 0,
  left: 2.42,
  blocks: [
    { at: [0, 0], rows: [1, 3, 5, 7, 9].map((from) => F(from, from + 1)) },
    {
      at: [2.42, 0],
      rows: [
        ['Escape', ...PAIRED.slice(1), ['Backspace', 1.75], ['NumLock', 2], ['ScrollLock', 2]],
        [['Tab', 1.5], ...LETTER_ROWS[0], 'BracketLeft', ['BracketRight', 1.25], 1, 'Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'],
        [['ControlLeft', 1.75], ...LETTER_ROWS[1], 'Semicolon', 'Quote', 'Backquote', 1, 'Numpad4', 'Numpad5', 'Numpad6'],
        [['ShiftLeft', 1.25], 'Backslash', ...LETTER_ROWS[2], 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5], 'NumpadMultiply', 'Numpad1', 'Numpad2', 'Numpad3'],
        [['AltLeft', 2], ['Space', 9.75], ['CapsLock', 2], ['Numpad0', 2], ['NumpadDecimal', 2]],
      ],
    },
  ],
  tall: [{ id: 'Enter', at: [16.17, 1] }, { id: 'NumpadAdd', at: [20.17, 2], h: 3 }],
});

const FN: Record<string, Mark[]> = Object.fromEntries(['Fn', 'Fn.right'].map((id) => [id, [{ text: 'Fn', x: 0.1, y: 0.36, size: 10, ink: '#5c8ad6' }]]));
const SHORT = { PrintScreen: 'PrtSc', ScrollLock: 'ScrLk', PageUp: 'PgUp', PageDown: 'PgDn' };

/** Flat keys, and those for the cursor half as high. */
export const THINKPAD = pcBoard({
  look: { shell: '#26272a', well: '#111113', tones: { light: '#2c2d31', blue: '#2f3b54' }, ink: '#e2e3e0', font: HELVETICA, weight: 500, slope: { side: 2.5, back: 1.5, front: 4 }, round: 4 },
  print: { letter: 16, pair: 13, word: 9.5 },
  tone: (id) => (id === 'Enter' ? 'blue' : 'light'),
  words: { ...SHORT, CapsLock: 'CapsLk' },
  marks: { ...FN, 'page.back': [{ glyph: 'left', x: 0.35, y: 0.46, size: 5 }], 'page.next': [{ glyph: 'right', x: 0.35, y: 0.46, size: 5 }] },
  codes: { Fn: [], 'page.back': [], 'page.next': [] },
  figures: 1.52,
  blocks: [
    { at: [0, 0], h: 0.75, rows: [[['Escape', 0.94]]] },
    { at: [9.34, 0.12], h: 0.63, rows: [['PrintScreen', 'ScrollLock', 'Pause'].map((id): [string, number] => [id, 0.94])] },
    { at: [12.49, 0.12], h: 0.63, rows: [['Insert', 'Home', 'PageUp'].map((id): [string, number] => [id, 0.83])] },
    { at: [12.49, 0.77], h: 0.7, rows: [['Delete', 'End', 'PageDown'].map((id): [string, number] => [id, 0.83])] },
    ...[0, 4.15, 8.4].map((x, i) => ({ at: [x, 0.77] as [number, number], h: 0.7, rows: [F(4 * i + 1, 4 * i + 4).map((id): [string, number] => [id, 0.94])] })),
    {
      at: [0, 1.52],
      rows: block([['Fn', 0.97], ['ControlLeft', 1.18], ['MetaLeft', 0.84], 'AltLeft', ['Space', 5.22], 'AltRight', ['ContextMenu', 0.97], ['ControlRight', 0.94]]),
    },
    { at: [12.18, 5.52], h: 0.6, rows: [['page.back', 'ArrowUp', 'page.next'], ['ArrowLeft', 'ArrowDown', 'ArrowRight']].map((row) => row.map((id): [string, number] => [id, 0.94])) },
  ],
});

/** Round keys, and no number pad. */
export const K380 = pcBoard({
  look: { shell: '#424952', well: '#3a4048', tones: { light: '#525a65' }, ink: '#e2e5e8', font: '"Century Gothic", "Avenir Next", Futura, Helvetica, Arial, sans-serif', weight: 400, slope: { side: 0.5, back: 0.5, front: 2 }, round: 15, foot: 16, gap: 4 },
  print: { letter: 15, pair: 12, word: 9 },
  words: {
    ...SHORT, Escape: 'esc', Delete: 'del', Insert: 'ins', Home: 'home', End: 'end', CapsLock: 'caps lock', ControlLeft: 'ctrl', ControlRight: 'ctrl', MetaLeft: 'start', AltLeft: 'alt', AltRight: 'alt',
    Tab: 'tab', Backspace: 'back', Enter: 'enter', ShiftLeft: 'shift', ShiftRight: 'shift', Fn: 'fn', Pause: 'pause',
  },
  codes: { Fn: [] },
  figures: 0.67,
  blocks: [
    { at: [0, 0], h: 0.62, rows: [['Escape', ...F(1, 12), 'Insert', 'Delete'].map((id): [string, number] => [id, 0.975])] },
    {
      at: [0, 0.67],
      rows: [
        [...PAIRED, ['Backspace', 1.64]],
        [['Tab', 1.5], ...LETTER_ROWS[0], 'BracketLeft', 'BracketRight', ['Backslash', 1.14]],
        [['CapsLock', 1.7], ...LETTER_ROWS[1], 'Semicolon', 'Quote', ['Enter', 1.94]],
        [['ShiftLeft', 2.35], ...LETTER_ROWS[2], 'Comma', 'Period', 'Slash', ['ShiftRight', 2.29]],
        ['ControlLeft', 'Fn', 'MetaLeft', 'AltLeft', ['Space', 5.68], 'AltRight', 'ControlRight', 0.02, ['ArrowLeft', 0.98], 0.98, ['ArrowRight', 0.96]],
      ],
    },
    { at: [12.68, 4.67], h: 0.5, rows: [[['ArrowUp', 0.98]], [['ArrowDown', 0.98]]] },
  ],
});

/** Dell's of the 2010s: flat keys, the top row half as high. */
export const KB216 = pcBoard({
  look: { shell: '#1f1f21', well: '#0f0f10', tones: { light: '#323234' }, ink: '#ced1d4', font: 'Inter, "Helvetica Neue", Helvetica, Arial, sans-serif', weight: 400, slope: { side: 1.5, back: 1, front: 3 }, round: 3, gap: 4 },
  print: { letter: 15, pair: 12.5, word: 9 },
  words: SHORT,
  marks: FN,
  codes: { Fn: [], 'Fn.right': [] },
  figures: 0.98,
  blocks: [
    { at: [0, 0], h: 0.66, rows: [['Escape']] },
    ...[1.46, 6.1, 10.76].map((x, i) => ({ at: [x, 0] as [number, number], h: 0.66, rows: [F(4 * i + 1, 4 * i + 4).map((id): [string, number] => [id, 1.05])] })),
    {
      at: [0, 0.98],
      rows: block([['ControlLeft', 1.27], 'Fn', 'MetaLeft', 'AltLeft', ['Space', 6], 'AltRight', 'Fn.right', 'ContextMenu', ['ControlRight', 1.73]]),
    },
    { at: [15.23, 0.98], rows: NAV },
    { at: [18.53, 0.98], rows: PAD },
  ],
  tall: [{ id: 'NumpadAdd', at: [21.53, 1.98] }, { id: 'NumpadEnter', at: [21.53, 3.98] }],
});
