// HP's 46021A on the HP 9000/370 (keys() in blender/hq/machines/hp370/layout.py). Codes: hil_keys in the emulator.
import { homeBoard, typing } from './homeBoard';
import { US, type KeyPrint } from './homeKeys';
import { ARROWS, half, more, numbers } from './fullPages';
import { DIGITS, LETTER_ROWS, type Row } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
/** Keys that its emulator has no code for. */
const DEAF = ['stop', 'menu', 'user', 'clear.line', 'clear.display', 'insert.line', 'delete.line', 'blank.l', 'blank.r'];
const functions = (from: number): Row => [0, 1, 2, 3].map((i) => [`F${from + i}`, 1.25]);
const blank = (name: string): KeyPrint => ({ print: '', name });
const DARK_RED = '#6d3a45';

export const HP_ITF = homeBoard({
  look: {
    shell: '#cfcabd', well: '#5a564d', tones: { light: '#d8d3c5', grey: '#b9b5aa', white: '#e6e3da' }, ink: DARK_RED, font: 'Helvetica, Arial, "Liberation Sans", sans-serif', weight: 400,
    slope: { side: 4, back: 2, front: 7 }, round: 4,
  },
  type: { one: 15, pair: 12, word: 8.5, corner: true },
  keys: {
    ...US, ...ARROWS, Pause: 'Reset\nBreak', stop: 'Stop', menu: 'Menu', user: 'User\nSystem', 'clear.line': 'Clear\nline', 'clear.display': 'Clear\ndisplay', ...Object.fromEntries([1, 2, 3, 4, 5, 6, 7, 8].map((n) => [`F${n}`, `f${n}`])),
    ...Object.fromEntries([9, 10, 11, 12].map((n) => [`F${n}`, blank(`Blank, F${n}`)])), Backspace: 'Back\nspace', 'insert.line': 'Insert\nline', 'delete.line': 'Delete\nline',
    Tab: 'Tab', Insert: 'Insert\nchar', Delete: 'Delete\nchar', CapsLock: 'Caps', ControlLeft: 'CTRL', Enter: 'Return', Home: { print: '^upLeft', name: 'Home' }, PageUp: 'Prev', PageDown: 'Next',
    Escape: 'DEL\nESC', ShiftLeft: 'Shift', ShiftRight: 'Shift', End: 'Select', PrintScreen: 'Print\nEnter', AltLeft: 'Extend\nchar', AltRight: 'Extend\nchar', Space: '', 'blank.l': blank('Blank'), 'blank.r': blank('Blank'),
    NumpadMultiply: '*', NumpadDivide: '/', NumpadAdd: '+', NumpadSubtract: '-', NumpadEnter: 'Enter', 'pad.comma': ',', 'pad.tab': 'Tab', NumpadDecimal: '.',
  },
  tone: (id) => (/^F[1-8]$/.test(id) ? 'grey' : /^(Pause|stop|menu|user|clear|insert|delete|F1[0-2]|Insert|Delete|Home|Page|Escape|End|Print|Arrow|Numpad(Mul|Div|Add|Sub|Ent|Dec)|pad)/.test(id) || id === 'F9' ? 'white' : 'light'),
  codes: { ...Object.fromEntries(DEAF.map((id) => [id, []])), 'pad.comma': ['NumpadDecimal'], NumpadDecimal: ['Period'], 'pad.tab': ['Tab'] },
  blocks: [
    { at: [0, 0], rows: [['Pause', 'stop', 0.5, ...functions(1), 'menu', 'user', ...functions(5), 0.5, 'clear.line', 'clear.display', 0.75, 'F9', 'F10', 'F11', 'F12']] },
    { at: [0, 1.6], rows: [
      [['Backquote', 1.25], ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.75], 'insert.line', 'delete.line'], [['Tab', 1.75], ...Q, 'BracketLeft', 'BracketRight', ['Backslash', 1.25], 'Insert', 'Delete'],
      ['CapsLock', 'ControlLeft', ...A, 'Semicolon', 'Quote', ['Enter', 2], 'Home', 'PageUp'], ['Escape', ['ShiftLeft', 1.5], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5], 'End', 'ArrowUp', 'PageDown'],
      ['PrintScreen', ['blank.l', 1.5], 'AltLeft', ['Space', 8], 'AltRight', ['blank.r', 1.5], 'ArrowLeft', 'ArrowDown', 'ArrowRight'],
    ] },
    { at: [17.75, 1.6], rows: [
      ['NumpadMultiply', 'NumpadDivide', 'NumpadAdd', 'NumpadSubtract'], ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadEnter'], ['Numpad4', 'Numpad5', 'Numpad6', 'pad.comma'], ['Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'NumpadDecimal'],
    ] },
  ],
  loose: [{ id: 'pad.tab', x: 20.75, y: 4.6, w: 1, h: 2 }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['AltLeft', 1.25], ['Space', 3.5], 'Comma', 'Period', ['Enter', 2.5]]),
  more: more('AltLeft').map((row, i) => (i === 3 ? [...row.slice(0, -1), half('CapsLock')] : row)),
  pad: numbers(['NumpadMultiply', 'NumpadDivide', 'NumpadAdd', 'NumpadSubtract'], ['NumpadEnter', 'pad.comma'], ['Pause', 'PrintScreen', 'F9', 'F10', 'F11', 'F12', 'pad.tab']).map((row) => row.map((one) => (Array.isArray(one) && one[0] === 'NumpadEnter' && one[1] === 1.625 && row.some((other) => Array.isArray(other) && other[0] === 'Numpad0') ? 1.625 : one))),
  middle: [0, 15, 1.6],
});
