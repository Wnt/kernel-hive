// The keyboards of the other British home computers (blender/hq/machines: bbc_art.py, arc310_keys.py,
// cpc_art.py, oric_art.py, dragon32_art.py).
import { homeBoard, typing } from './homeBoard';
import { figures, US, type KeyPrint } from './homeKeys';
import { DIGITS, LETTER_ROWS } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
const ARROWS: Record<string, KeyPrint> = { ArrowUp: '^up', ArrowDown: '^down', ArrowLeft: '^left', ArrowRight: '^right' };
const DOTTED = '"Barlow", "DIN Alternate", "Bahnschrift", "Noto Sans", Helvetica, Arial, sans-serif';
/** The signs above the figures on a teletype: the BBC, the Dragon and the Amstrad keep them. */
const TELETYPE = ['!', '"', '#', '$', '%', '&', "'", '(', ')', ''];
const F = Array.from({ length: 12 }, (_, i) => `F${i + 1}`);

/** The BBC Micro. Its red keys start at f0, and the emulator does not hear Break. */
export const BBC = homeBoard({
  look: {
    shell: '#cfc5ab', well: '#1c1a17', tones: { black: '#242427', red: '#c4261e', brown: '#4a3d30' }, ink: '#eeece2', font: DOTTED, weight: 500,
    slope: { side: 4, back: 2, front: 9 }, round: 5,
  },
  type: { one: 17, pair: 13, word: 9 },
  keys: {
    ...figures(TELETYPE), ...ARROWS, ...Object.fromEntries(F.slice(0, 10).map((id, i) => [id, { print: `f${i}`, tone: 'red' }])), Break: 'BREAK', Escape: 'ESCAPE', Minus: '=|-', Equal: '~|^', Pipe: '¦|\\',
    Tab: 'TAB', Backslash: '@', BracketLeft: '{|[', Backquote: '£|_', CapsLock: 'CAPS\nLOCK', ControlLeft: 'CTRL', Semicolon: '+|;', Quote: '*|:', BracketRight: '}|]', Enter: 'RETURN',
    AltLeft: 'SHIFT\nLOCK', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', Comma: '<|,', Period: '>|.', Slash: '?|/', Backspace: 'DELETE', End: 'COPY', Space: '',
  },
  tone: (id) => (/^Arrow|^End$/.test(id) ? 'brown' : undefined),
  latches: /^(Shift|Control)(Left|Right)$/, codes: { Break: [], Pipe: [] },
  blocks: [
    { at: [0, 0], rows: [
      [2.5, ...F.slice(0, 10), 'Break'], [0.25, 'Escape', ...DIGITS, 'Minus', 'Equal', 'Pipe', 'ArrowLeft', 'ArrowRight'],
      [0.25, ['Tab', 1.5], ...Q, 'Backslash', 'BracketLeft', 'Backquote', 'ArrowUp', 'ArrowDown'], ['CapsLock', 'ControlLeft', ...A, 'Semicolon', 'Quote', 'BracketRight', ['Enter', 2]],
      ['AltLeft', ['ShiftLeft', 1.5], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5], 'Backspace', 'End'], [3.5, ['Space', 8]],
    ] },
  ],
  main: typing('ShiftLeft', 'Backspace', [['Escape', 1.25], ['ControlLeft', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    F.slice(0, 10), ['Minus', 'Equal', 'Pipe', 'Backslash', 'BracketLeft', 'BracketRight', 'Backquote', 'Semicolon', 'Quote', 'Slash'],
    ['Escape', 'Break', 'CapsLock', 'AltLeft', 'End', 'ArrowUp', 1], [['Tab', 1.5], ['ShiftLeft', 1.5], 'ControlLeft', 'ArrowLeft', 'ArrowDown', 'ArrowRight'],
  ],
});

const ARC_INERT = ['PrintScreen', 'ScrollLock', 'Break', 'NumLock', 'Pound', 'pad.hash', 'NumpadDivide'];
/** The Archimedes 310, a PC's keyboard with Copy in the place of End. */
export const ARCHIMEDES = homeBoard({
  look: {
    shell: '#dbd7c8', well: '#5d5a53', tones: { light: '#d8d2c2', dark: '#a7a199', red: '#bd3a2c' }, ink: '#222122', font: '"Helvetica Neue", Helvetica, Arial, "Liberation Sans", sans-serif', weight: 400,
    slope: { side: 4, back: 2, front: 8 }, round: 4,
  },
  type: { one: 14.5, pair: 11.5, word: 8, corner: true },
  keys: {
    ...US, ...ARROWS, ...Object.fromEntries(F.map((id) => [id, { print: id, ink: '#f4ece4' }])), Escape: 'Esc', PrintScreen: 'Print', ScrollLock: 'Scroll\nLock', Break: 'Break', Pound: '¤|£', Backspace: '^backspace', Tab: '^tab', ControlLeft: 'Ctrl', ControlRight: 'Ctrl',
    Enter: 'Return', ShiftLeft: 'Shift', ShiftRight: 'Shift', CapsLock: 'Caps\nLock', AltLeft: 'Alt', AltRight: 'Alt', Space: '', Insert: 'Insert', Home: 'Home', PageUp: 'Page\nUp', Delete: 'Delete', End: 'Copy',
    PageDown: 'Page\nDown', NumLock: 'Num\nLock', NumpadDivide: '/', NumpadMultiply: '*', 'pad.hash': '#', NumpadSubtract: '-', NumpadAdd: '+', NumpadDecimal: '.', NumpadEnter: 'Enter',
  },
  tone: (id) => (/^F\d/.test(id) ? 'red' : /^(Escape|Print|Scroll|Break|Back|Tab|Control|Enter|Shift|Caps|Alt|Insert|Home|Page|Delete|End|Arrow|NumLock|Numpad[DMSAE]|pad)/.test(id) && !/^(Backquote|Backslash|NumpadDecimal)$/.test(id) ? 'dark' : undefined),
  codes: Object.fromEntries(ARC_INERT.map((id) => [id, []])),
  blocks: [
    { at: [0, 0], rows: [['Escape', 0.5, ...F.slice(0, 4), 0.5, ...F.slice(4, 8), 0.5, ...F.slice(8), 0.75, 'PrintScreen', 'ScrollLock', 'Break']] },
    { at: [0, 1.25], rows: [
      ['Backquote', ...DIGITS, 'Minus', 'Equal', 'Pound', 'Backspace'], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight', ['Backslash', 1.5]], [['ControlLeft', 1.75], ...A, 'Semicolon', 'Quote', ['Enter', 2.25]],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.75]], [['CapsLock', 1.5], 1, ['AltLeft', 1.5], ['Space', 7], ['AltRight', 1.5], 1, ['ControlRight', 1.5]],
    ] },
    { at: [15.25, 1.25], rows: [['Insert', 'Home', 'PageUp'], ['Delete', 'End', 'PageDown'], [], [1, 'ArrowUp'], ['ArrowLeft', 'ArrowDown', 'ArrowRight']] },
    { at: [18.5, 1.25], rows: [
      ['NumLock', 'NumpadDivide', 'NumpadMultiply', 'pad.hash'], ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadAdd'], ['Numpad1', 'Numpad2', 'Numpad3'],
      [['Numpad0', 2], 'NumpadDecimal'],
    ] },
  ],
  loose: [{ id: 'NumpadEnter', x: 21.5, y: 4.25, w: 1, h: 2 }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['AltLeft', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['Escape', ...F.slice(0, 6), 'PrintScreen'], ['Tab', ...F.slice(6), 'Break'], ['Backquote', 'Minus', 'Equal', 'Pound', 'BracketLeft', 'BracketRight', 'Backslash', 'Semicolon', 'Quote', 'Slash'],
    ['ShiftLeft', 'Insert', 'Home', 'PageUp', 'CapsLock', 'ArrowUp', 'ScrollLock'], ['ControlLeft', 'Delete', 'End', 'PageDown', 'ArrowLeft', 'ArrowDown', 'ArrowRight'],
  ],
  pad: [
    ['NumLock', 'NumpadDivide', 'NumpadMultiply', 'pad.hash'], ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadAdd'], ['Numpad1', 'Numpad2', 'Numpad3', 'NumpadDecimal'],
    [['Numpad0', 2], ['NumpadEnter', 2]],
  ],
  middle: [0, 15, 1.25],
});

const CPC_F = Object.fromEntries(Array.from({ length: 10 }, (_, i) => [`Numpad${i}`, { print: `f${i}`, name: `f${i}` }]));
/** The Amstrad CPC 6128. Its f keys are a number pad as well. */
export const CPC = homeBoard({
  look: {
    shell: '#3d4147', well: '#24272b', tones: { light: '#cfcdc2' }, ink: '#262830', font: '"Noto Sans", "Open Sans", Verdana, "DejaVu Sans", sans-serif', weight: 500,
    slope: { side: 3, back: 2, front: 7 }, round: 3,
  },
  type: { one: 16, pair: 12.5, word: 8.5 },
  keys: {
    ...figures([...TELETYPE.slice(0, 9), '_']), ...ARROWS, ...CPC_F, Escape: 'ESC', Minus: '=|-', Equal: '£|↑', Delete: 'CLR', Backspace: 'DEL', Tab: 'TAB', BracketLeft: '¦|@', BracketRight: '{|[', Enter: 'RETURN',
    CapsLock: 'CAPS\nLOCK', Semicolon: '*|:', Quote: '+|;', Backslash: '}|]', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', Comma: '<|,', Period: '>|.', Slash: '?|/', Backquote: '`|\\',
    ControlLeft: 'CONTROL', AltLeft: 'COPY', Space: '', NumpadEnter: 'ENTER', NumpadDecimal: { print: '.', name: '. beside f0' },
  },
  latches: /^(Shift|Control)(Left|Right)$/,
  blocks: [{ at: [0, 0], rows: [
    ['Escape', ...DIGITS, 'Minus', 'Equal', 'Delete', 'Backspace', 'Numpad7', 'Numpad8', 'Numpad9'], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight', 1.5, 'Numpad4', 'Numpad5', 'Numpad6'],
    [['CapsLock', 1.75], ...A, 'Semicolon', 'Quote', 'Backslash', 1.25, 'Numpad1', 'Numpad2', 'Numpad3'],
    [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', 'Backquote', ['ShiftRight', 1.75], 'Numpad0', 'ArrowUp', 'NumpadDecimal'],
    [['ControlLeft', 2.25], ['AltLeft', 1.75], ['Space', 8], ['NumpadEnter', 3], 'ArrowLeft', 'ArrowDown', 'ArrowRight'],
  ] }],
  loose: [{ id: 'Enter', x: 13.75, y: 1, w: 1.25, h: 2 }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['Escape', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['Minus', 'Equal', 'BracketLeft', 'BracketRight', 'Semicolon', 'Quote', 'Backslash', 'Backquote', 'Slash'], ['Escape', 'Delete', 'Numpad7', 'Numpad8', 'Numpad9', 'NumpadEnter'], ['Tab', 'CapsLock', 'Numpad4', 'Numpad5', 'Numpad6', 'AltLeft'],
    ['ShiftLeft', 'Numpad0', 'Numpad1', 'Numpad2', 'Numpad3', 'ArrowUp', 'NumpadDecimal'], ['ControlLeft', 'Backspace', 'ArrowLeft', 'ArrowDown', 'ArrowRight'],
  ],
  middle: [0, 15],
});

/** The Oric Atmos, black and red. */
export const ORIC = homeBoard({
  look: {
    shell: '#242427', well: '#0f0f10', tones: { black: '#2a2a2d', red: '#d02c1c' }, ink: '#eee8ce', font: DOTTED, weight: 600,
    slope: { side: 3, back: 2, front: 8 }, round: 4,
  },
  type: { one: 17, pair: 12.5, word: 9 },
  keys: {
    ...US, ...ARROWS, Minus: '£|-', Backslash: '¦|\\', Escape: 'ESC', Backspace: 'DEL', ControlLeft: 'CTRL', Enter: 'RETURN', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', AltLeft: 'FUNCT', Space: '',
  },
  tone: (id) => (/^(Escape|Backspace|Control|Enter|Shift|Arrow|Alt)/.test(id) ? 'red' : undefined),
  blocks: [{ at: [0, 0], rows: [
    [0.5, ...DIGITS, 'Minus', 'Equal', 'Backslash'], ['Escape', ...Q, 'BracketLeft', 'BracketRight', 'Backspace'], [0.25, 'ControlLeft', ...A, 'Semicolon', 'Quote', ['Enter', 1.5]],
    [0.25, ['ShiftLeft', 1.5], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5]], [0.75, 'ArrowLeft', 'ArrowDown', ['Space', 8], 'ArrowUp', 'ArrowRight', 'AltLeft'],
  ] }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['Escape', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['Minus', 'Equal', 'Backslash', 'BracketLeft', 'BracketRight', 'Semicolon', 'Quote', 'Slash'], ['Escape', 'Backspace', 1, 'ArrowUp', 1], ['ShiftLeft', 'ControlLeft', 'AltLeft', 'ArrowLeft', 'ArrowDown', 'ArrowRight'],
  ],
});

/** The Dragon 32: its arrows stand round the letters, and the one to the left deletes. */
export const DRAGON = homeBoard({
  look: {
    shell: '#d0c8b2', well: '#17191a', tones: { grey: '#2d3135' }, ink: '#eaeae6', font: DOTTED, weight: 500,
    slope: { side: 4, back: 2, front: 9 }, round: 5,
  },
  type: { one: 18, pair: 13, word: 9 },
  keys: {
    ...figures(TELETYPE), ...ARROWS, Minus: '*|:', Equal: '=|-', End: 'BREAK', BracketLeft: '@', Semicolon: '+|;', Enter: 'ENTER', Home: 'CLEAR', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', Comma: '<|,', Period: '>|.', Slash: '?|/', Space: '',
  },
  blocks: [{ at: [0, 0], rows: [
    [0.5, ...DIGITS, 'Minus', 'Equal', 'End'], ['ArrowUp', ...Q, 'BracketLeft', 'ArrowLeft', 'ArrowRight'], [0.25, 'ArrowDown', ...A, 'Semicolon', ['Enter', 2], 'Home'],
    [0.25, ['ShiftLeft', 1.5], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5]], [2.75, ['Space', 8.5]],
  ] }],
  main: typing('ShiftLeft', 'ArrowLeft', [['End', 1.25], ['Home', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [['Minus', 'Equal', 'BracketLeft', 'Semicolon', 'Slash'], ['End', 1, 'ArrowUp', 1, 'Home'], ['ShiftLeft', 'ArrowLeft', 'ArrowDown', 'ArrowRight', 'Enter']],
});
