// The two keyboards of the later Macintosh (blender/hq/machines: g5_art.py, xserve_input.py). They have more
// function keys than a PC, whose keys the emulator takes them for: those beyond the fifteenth are not heard.
import type { Mark } from './boardTypes';
import { ARROWS, more, numbers } from './fullPages';
import { homeBoard, typing } from './homeBoard';
import type { HomeKey } from './homeKeys';
import { both, command, COMMON, extended, LATCHES, SLANTED } from './macBoards';
import { F } from './pcBoard';
import { DIGITS, LETTER_ROWS } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
const OPTION = { AltLeft: both('option', 'alt', 10.5), AltRight: both('option', 'alt', 10.5), MetaLeft: command('appleOpen', 0.6), MetaRight: command('appleOpen', 0.6) };

/** The white one of 2003, with all its function keys in one row. */
export const APPLE_WHITE = extended({
  look: { shell: '#d9dcdd', well: '#a9acae', tones: { key: '#eeefed' }, ink: '#6d7076', slanted: true, font: SLANTED, weight: 500, slope: { side: 3, back: 2, front: 5 }, round: 5 },
  type: { one: 15.5, pair: 13, word: 10.5, low: true },
  keys: {
    ...OPTION, NumLock: both('clear', 'num\nlock', 10.5), F16: 'F16',
    'vol.down': { print: 'vol\n-', name: 'Volume down' }, 'vol.up': { print: 'vol\n+', name: 'Volume up' }, mute: 'mute', eject: 'eject',
  },
  gaps: [0, 0], figures: 1, nav: 15.565, pad: 19.13, caps: 1.75, above: ['vol.down', 'vol.up', 'mute', 'eject'],
  top: [[['Escape', 1.5], ...F(1, 12), ['PrintScreen', 1.5]], ['ScrollLock', 'Pause', 'F16']],
});

/** What a function key does by itself on a Mac stands large on it, and its number small below. */
const top = (n: number, sign?: string): HomeKey => {
  const number: Mark = { text: `F${n}`, x: 0.86, y: 0.76, size: 7, anchor: 'end' };
  return { name: `F${n}`, print: sign ? [{ text: sign, x: 0.42, y: 0.42, size: 12, anchor: 'middle' }, number] : [number] };
};
const SIGNS = ['☼', '☀\uFE0E', '⧉', '◔', undefined, undefined, '«', '▷', '»', '◁', '◁)', '◁))'];
const ABOVE = ['F16', 'F17', 'F18', 'F19'];
const [NAV, PAD, LOW] = [14.85, 18.2, 0.6];
/** The flat aluminium one of 2007. */
export const APPLE_ALUMINIUM = homeBoard({
  look: {
    shell: '#c3c6c9', well: '#b2b5b8', tones: { key: '#f1f2f1' }, ink: '#64676c', font: '"M PLUS Rounded 1c", "VAG Rounded", "Arial Rounded MT Bold", "Helvetica Neue", Helvetica, Arial, sans-serif', weight: 500,
    slope: { side: 0.5, back: 0.5, front: 2 }, round: 4, foot: 5, gap: 5,
  },
  type: { one: 15, pair: 12.5, word: 9.5 },
  keys: {
    ...COMMON, ...ARROWS, ...OPTION, Minus: '_|-', NumLock: 'clear', Insert: 'fn', Delete: { print: 'delete\n⌦', name: 'Forward delete' }, eject: { print: '⏏\uFE0E', name: 'Eject' }, Enter: { print: 'enter\nreturn', name: 'Return' },
    ...Object.fromEntries(SIGNS.map((sign, i) => [`F${i + 1}`, top(i + 1, sign)])), PrintScreen: top(13), ScrollLock: top(14), Pause: top(15), ...Object.fromEntries(ABOVE.map((id, i) => [id, top(16 + i)])),
  },
  latches: LATCHES, codes: Object.fromEntries(['eject', 'Insert', 'pad.equals', ...ABOVE].map((id) => [id, []])),
  blocks: [
    { at: [0, 0], h: LOW, rows: [['Escape', ...F(1, 12), 'eject'].map((id): [string, number] => [id, 14.5 / 14])] }, { at: [NAV, 0], h: LOW, rows: [['PrintScreen', 'ScrollLock', 'Pause']] }, { at: [PAD, 0], h: LOW, rows: [ABOVE] },
    { at: [0, LOW], rows: [
      ['Backquote', ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.5]], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight', 'Backslash'], [['CapsLock', 1.75], ...A, 'Semicolon', 'Quote', ['Enter', 1.75]],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.25]], [['ControlLeft', 1.5], ['AltLeft', 1.25], ['MetaLeft', 1.5], ['Space', 6], ['MetaRight', 1.5], ['AltRight', 1.25], ['ControlRight', 1.5]],
    ] },
    { at: [NAV, LOW], rows: [['Insert', 'Home', 'PageUp'], ['Delete', 'End', 'PageDown'], [], [1, 'ArrowUp'], ['ArrowLeft', 'ArrowDown', 'ArrowRight']] },
    { at: [PAD, LOW], rows: [
      ['NumLock', 'pad.equals', 'NumpadDivide', 'NumpadMultiply'], ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadAdd'], ['Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'NumpadDecimal'],
    ] },
  ],
  loose: [{ id: 'NumpadEnter', x: PAD + 3, y: LOW + 3, w: 1, h: 2 }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['MetaLeft', 1.5], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.5]]),
  more: more('AltLeft').map((row) => row.map((one) => (Array.isArray(one) && one[0] === 'Insert' ? one[1] : one))),
  pad: numbers(['NumLock', '', 'NumpadDivide', 'NumpadMultiply'], ['NumpadSubtract', 'NumpadAdd'], ['PrintScreen', 'ScrollLock', 'Pause', 'CapsLock', '', '', 'ShiftLeft', 'ControlLeft', 'AltLeft', 'MetaLeft']),
  middle: [0, 14.5, LOW],
});
