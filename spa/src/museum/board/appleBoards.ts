// The keyboards of the Apple II line (keys() in blender/hq/machines/apple2e/art.py, key_list in shared/apple_adb_input.py).
import { homeBoard, typing } from './homeBoard';
import { US, type KeyPrint } from './homeKeys';
import { DIGITS, LETTER_ROWS } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
const ARROWS: Record<string, KeyPrint> = { ArrowUp: '^up', ArrowDown: '^down', ArrowLeft: '^left', ArrowRight: '^right' };

/** The Apple IIe. Control and Reset start it over, and Reset by itself does nothing, as on the real one. */
const iie = (reset: string) => homeBoard({
  look: {
    shell: '#c2b792', well: '#4a463c', tones: { brown: '#8d8470' }, ink: '#2e2924', font: '"Univers", "Noto Sans", Helvetica, Arial, sans-serif', weight: 500,
    slope: { side: 4, back: 2, front: 9 }, round: 5,
  },
  type: { one: 14.5, pair: 12, word: 9.5, corner: true },
  keys: {
    ...US, ...ARROWS, Minus: '—|-', Escape: 'Esc', Backspace: 'Delete', Tab: 'Tab', ControlLeft: 'Control', Enter: 'Return', ShiftLeft: 'Shift', ShiftRight: 'Shift', CapsLock: 'Caps\nLock',
    AltLeft: { print: '^appleOpen', name: 'Open Apple' }, AltRight: { print: '^apple', name: 'Solid Apple' }, Space: '', Reset: 'Reset',
  },
  codes: { Reset: [reset] },
  blocks: [
    { at: [0, 0], rows: [
      ['Escape', ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.5]], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight', 'Backslash'], [['ControlLeft', 1.75], ...A, 'Semicolon', 'Quote', ['Enter', 1.75]],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.25]],
      ['CapsLock', 'Backquote', 1, 'AltLeft', ['Space', 5.5], 'AltRight', 'ArrowLeft', 'ArrowRight', 'ArrowDown', 'ArrowUp'],
    ] },
    { at: [14.9, 0], rows: [[['Reset', 1.1]]] },
  ],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['AltLeft', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['Escape', 'Tab', 'CapsLock', 'Backspace', 'Reset'], ['Backquote', 'Minus', 'Equal', 'BracketLeft', 'BracketRight', 'Backslash', 'Semicolon', 'Quote', 'Slash'],
    ['ShiftLeft', 'ControlLeft', 'AltLeft', 'AltRight', ['Enter', 1.5]], ['ArrowLeft', 'ArrowRight', 'ArrowDown', 'ArrowUp'],
  ],
});
export const APPLE_IIE = iie('F12');
/** The same keyboard on a machine whose emulator hears Reset under F2. */
export const APPLE_IIE_F2 = iie('F2');

/** The IIGS: slanted print, and the pad that the IIe lacks. */
export const APPLE_IIGS = homeBoard({
  look: {
    shell: '#cfc9bb', well: '#55524b', tones: { light: '#d6d1c4' }, ink: '#58565a', slanted: true, font: '"Univers Condensed", "Barlow Semi Condensed", "Arial Narrow", "Roboto Condensed", Arial, sans-serif', weight: 500,
    slope: { side: 3, back: 2, front: 6 }, round: 4,
  },
  type: { one: 15, pair: 12.5, word: 10, corner: true },
  keys: {
    ...US, ...ARROWS, Minus: '—|-', Escape: 'esc', Backspace: 'delete', Tab: 'tab', ControlLeft: 'control', Enter: 'return', ShiftLeft: 'shift', ShiftRight: 'shift', CapsLock: 'caps\nlock', AltRight: 'option',
    AltLeft: { print: [{ sign: 'appleOpen', x: 0.24, y: 0.36, size: 6 }, { sign: 'command', x: 0.72, y: 0.36, size: 6 }], name: 'Command' }, Space: '', F12: 'reset',
    Clear: 'clear', 'pad.equals': '=', NumpadDivide: '/', NumpadMultiply: '*', NumpadAdd: '+', NumpadSubtract: '-', NumpadDecimal: '.', NumpadEnter: 'enter',
  },
  codes: { Clear: [], 'pad.equals': [] },
  blocks: [
    { at: [0, 0], rows: [
      ['Escape', ...DIGITS, 'Minus', 'Equal', ['Backspace', 1.5]], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight'], [['ControlLeft', 1.75], ...A, 'Semicolon', 'Quote'],
      [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 2.25]],
      ['CapsLock', 'AltRight', ['AltLeft', 1.75], 'Backquote', ['Space', 4.75], 'Backslash', 'ArrowLeft', 'ArrowRight', 'ArrowDown', 'ArrowUp'],
    ] },
    { at: [15.5, 0], rows: [
      ['Clear', 'pad.equals', 'NumpadDivide', 'NumpadMultiply'], ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadAdd'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadSubtract'], ['Numpad1', 'Numpad2', 'Numpad3'],
      [['Numpad0', 2], 'NumpadDecimal'],
    ] },
  ],
  loose: [{ id: 'Enter', x: 12.75, y: 1, w: 1.75, h: 2, notch: { w: 0.75, h: 1 } }, { id: 'NumpadEnter', x: 18.5, y: 3, w: 1, h: 2 }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['AltLeft', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['Escape', 'Tab', 'CapsLock', 'Backspace', 'F12'], ['Backquote', 'Minus', 'Equal', 'BracketLeft', 'BracketRight', 'Backslash', 'Semicolon', 'Quote', 'Slash'],
    ['ShiftLeft', 'ControlLeft', 'AltRight', 'AltLeft', ['Enter', 1.5]], ['ArrowLeft', 'ArrowRight', 'ArrowDown', 'ArrowUp'],
  ],
  pad: [
    ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadAdd'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadSubtract'], ['Numpad1', 'Numpad2', 'Numpad3', 'NumpadMultiply'],
    ['Numpad0', 'NumpadDecimal', 'NumpadDivide', 'NumpadEnter'],
  ],
  middle: [0, 14.5],
});
