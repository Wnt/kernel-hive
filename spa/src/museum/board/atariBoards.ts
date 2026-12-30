// The keyboards of the Ataris (key_list in blender/hq/machines/atarist/keys.py, keys() in atari800xl/art.py).
import { homeBoard, typing } from './homeBoard';
import { figures, US } from './homeKeys';
import { DIGITS, LETTER_ROWS } from './pcKeys';

const [Q, A, Z] = LETTER_ROWS;
const F = Array.from({ length: 10 }, (_, i) => `F${i + 1}`);

/** The keys that the 1040ST and the TT have in common, and what is their own. */
const atari = (shell: string, well: string, f: string, wide: number, codes?: Record<string, string[]>) => homeBoard({
  codes,
  look: {
    shell, well, tones: { light: '#d3cdbc', f }, ink: '#686058', font: 'Helvetica, Arial, "Liberation Sans", sans-serif', weight: 700,
    slope: { side: 3, back: 2, front: 6 }, round: 4,
  },
  type: { one: 14.5, pair: 11, word: 7.5, corner: true },
  keys: {
    ...US, Minus: '—|-', Escape: 'Esc', Backspace: 'Backspace', Tab: 'Tab', Delete: 'Delete', ControlLeft: 'Control', Enter: 'Return', ShiftLeft: 'Shift', ShiftRight: 'Shift',
    AltLeft: 'Alternate', Space: '', CapsLock: 'CapsLock', PrintScreen: 'Help', ScrollLock: 'Undo', Insert: 'Insert', Home: 'Clr\nHome',
    ArrowUp: '^up', ArrowDown: '^down', ArrowLeft: '^left', ArrowRight: '^right', PageUp: '(', PageDown: ')', NumpadDivide: '/', NumpadMultiply: '*', NumpadSubtract: '-', NumpadAdd: '+',
    NumpadDecimal: '.', NumpadEnter: 'Enter',
  },
  tone: (id) => (/^F\d/.test(id) ? 'f' : undefined),
  blocks: [
    { at: [0, 0], rows: [F.map((id) => [id, wide])], h: 0.62 },
    { at: [0, 1], rows: [
      ['Escape', ...DIGITS, 'Minus', 'Equal', 'Backquote', ['Backspace', 1.5]], [['Tab', 1.5], ...Q, 'BracketLeft', 'BracketRight', 1, 'Delete'],
      [['ControlLeft', 1.75], ...A, 'Semicolon', 'Quote', 1.75, 'Backslash'], [['ShiftLeft', 2.25], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.5]],
      [1.25, ['AltLeft', 1.5], ['Space', 9], ['CapsLock', 1.5]],
    ] },
    { at: [15.9, 1], rows: [[['PrintScreen', 1.5], ['ScrollLock', 1.5]], ['Insert', 'ArrowUp', 'Home'], ['ArrowLeft', 'ArrowDown', 'ArrowRight']] },
    { at: [19.3, 1], rows: [
      ['PageUp', 'PageDown', 'NumpadDivide', 'NumpadMultiply'], ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadAdd'],
      ['Numpad1', 'Numpad2', 'Numpad3'], [['Numpad0', 2], 'NumpadDecimal'],
    ] },
  ],
  loose: [{ id: 'Enter', x: 12.75, y: 2, w: 1.75, h: 2, notch: { w: 0.75, h: 1 } }, { id: 'NumpadEnter', x: 22.3, y: 4, w: 1, h: 2 }],
  main: typing('ShiftLeft', 'Backspace', [['ControlLeft', 1.25], ['AltLeft', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    F, ['Escape', 'Backquote', 'Minus', 'Equal', 'Backslash', 'BracketLeft', 'BracketRight', 'Semicolon', 'Quote', 'Slash'],
    ['Tab', 'CapsLock', 'PrintScreen', 'ScrollLock', 'Insert', 'ArrowUp', 'Home'], ['ShiftLeft', 'ControlLeft', 'AltLeft', 'Delete', 'ArrowLeft', 'ArrowDown', 'ArrowRight'],
  ],
  pad: [
    ['PageUp', 'PageDown', 'NumpadDivide', 'NumpadMultiply'], ['Numpad7', 'Numpad8', 'Numpad9', 'NumpadSubtract'], ['Numpad4', 'Numpad5', 'Numpad6', 'NumpadAdd'],
    ['Numpad1', 'Numpad2', 'Numpad3', 'NumpadDecimal'], ['Numpad0', 'NumpadEnter'],
  ],
  middle: [0, 15, 1],
});
/** Its emulator hears Help and Undo under Print Screen and Scroll Lock. */
export const ATARI_ST = atari('#b9b4a3', '#4c4940', '#aeb0ae', 1.52);
/** The TT's function keys are straight, and its emulator has Help and Undo under F11 and F12. */
export const ATARI_TT = atari('#c3bdac', '#4c4940', '#c9c4b4', 1.55, { PrintScreen: ['F11'], ScrollLock: ['F12'] });

const arrow = (way: 'up' | 'down' | 'left' | 'right', upper: string, lower: string) => ({
  name: lower, print: [{ glyph: way, x: 0.3, y: 0.25, size: 5 }, { text: upper, x: 0.66, y: 0.25, size: 11, anchor: 'middle' as const }, { text: lower, x: 0.5, y: 0.73, size: 13, anchor: 'middle' as const }],
});
/** The 800XL, its console keys at the right, and beside them the joystick that its menus ask for. */
export const ATARI_800XL = homeBoard({
  look: {
    shell: '#d5cdb3', well: '#232224', tones: { dark: '#2f2e30', console: '#a9a59b', stick: '#4a3a30' }, ink: '#d6d2c0', font: '"Barlow Semi Condensed", "Arial Narrow", "Roboto Condensed", Arial, sans-serif', weight: 500,
    slope: { side: 4, back: 2, front: 10 }, round: 6,
  },
  type: { one: 17, pair: 13, word: 9 },
  keys: {
    ...figures(['!', '"', '#', '$', '%', '&', "'", '@', '(', ')']), Escape: 'ESC', Minus: 'CLEAR|<', Equal: 'INSERT|>', Backspace: 'DELETE\nBACK\nSPACE', Break: 'BREAK', Tab: 'TAB',
    BracketLeft: arrow('up', '_', '-'), BracketRight: arrow('down', '|', '='), Quote: arrow('left', '\\', '+'), Backslash: arrow('right', '^', '*'), Enter: 'RETURN', ControlLeft: 'CONTROL',
    Semicolon: ':|;', CapsLock: 'CAPS', ShiftLeft: 'SHIFT', ShiftRight: 'SHIFT', Comma: '[|,', Period: ']|.', Slash: '?|/', Inverse: { print: '◪', name: 'Inverse' }, Space: '',
    F1: { print: 'START', ink: '#26241f' }, F2: { print: 'SELECT', ink: '#26241f' }, F3: { print: 'OPTION', ink: '#26241f' }, F5: { print: 'RESET', ink: '#26241f' },
    ArrowUp: { print: '^up', name: 'Joystick up' }, ArrowDown: { print: '^down', name: 'Joystick down' }, ArrowLeft: { print: '^left', name: 'Joystick left' }, ArrowRight: { print: '^right', name: 'Joystick right' },
    AltLeft: { print: 'FIRE', name: 'Joystick button' },
  },
  latches: /^(Shift|Control)(Left|Right)$/, codes: { Break: [], Inverse: [] },
  tone: (id) => (/^F\d/.test(id) ? 'console' : /^(Arrow|Alt)/.test(id) ? 'stick' : undefined),
  blocks: [
    { at: [0, 0], rows: [
      [['Escape', 1.25], ...DIGITS, 'Minus', 'Equal', 'Backspace', 'Break'], [['Tab', 1.75], ...Q, 'BracketLeft', 'BracketRight', ['Enter', 1.5]],
      [['ControlLeft', 2], ...A, 'Semicolon', 'Quote', 'Backslash', ['CapsLock', 1.25]], [['ShiftLeft', 2.5], ...Z, 'Comma', 'Period', 'Slash', ['ShiftRight', 1.75], 'Inverse'], [2.9, ['Space', 9.1]],
    ] },
    { at: [15.7, 0], rows: [[['F5', 1.4]], [['F3', 1.4]], [['F2', 1.4]], [['F1', 1.4]]] },
    { at: [17.5, 1], rows: [[1, 'ArrowUp'], ['ArrowLeft', 'AltLeft', 'ArrowRight'], [1, 'ArrowDown']] },
  ],
  main: typing('ShiftLeft', 'Backspace', [['Escape', 1.25], ['ControlLeft', 1.25], ['Space', 3.25], 'Comma', 'Period', ['Enter', 2.75]]),
  more: [
    ['Escape', 'F5', 'F3', 'F2', 'F1', 'ArrowUp', 'AltLeft'], ['Tab', 'CapsLock', 'ControlLeft', 'ArrowLeft', 'ArrowDown', 'ArrowRight'],
    ['Minus', 'Equal', 'BracketLeft', 'BracketRight', 'Quote', 'Backslash', 'Semicolon', 'Slash'], ['ShiftLeft', ['Backspace', 1.5], ['Enter', 1.5]],
  ],
  middle: [0, 15.25],
});
