// The keyboard of the Apollo DN3500 (blender/hq/machines/set_dn3500/keys.py). The ids are the names of the keys in the model.
import type { Glyph } from '../../ui/device/deviceTypes';
import type { Board, Mark } from './boardTypes';
import { half } from './fullPages';
import { homeBoard } from './homeBoard';
import type { HomeKey, KeyPrint } from './homeKeys';
import { HELVETICA } from './pcBoard';
import type { Row } from './pcKeys';

const letters = (row: string) => [...row];
const [DIGITS, Q, A, Z] = ['1234567890', 'qwertyuiop', 'asdfghjkl', 'zxcvbnm'].map(letters);
const EDIT = ['ins.mark', 'line.del', 'char.del', 'cut.copy', 'undo.paste', 'move.grow'];
const FUNCTIONS = letters('0123456789').map((n) => `f${n}`);
const PAD = [...letters('0123456789').map((n) => `kp${n}`), 'kp.plus', 'kp.minus', 'kp.enter', 'kp.period'];
const DARK = new Set([
  ...EDIT, 'home', 'shell.cmd', 'end', 'box.left', 'up', 'box.right', 'left', 'next.window', 'right', 'roll.up', 'down', 'roll.down',
  ...FUNCTIONS, 'again', 'read', 'save.edit', 'abort.exit', 'help.hold', 'pop', ...PAD,
]);

/** What each key is to the station: a key of a PC by streamhost/stations/domainos/domainos.keymap. The Aux keys are for those that no PC has. */
const CODES: Record<string, string> = {
  'shell.cmd': 'F1', 'cut.copy': 'F2', 'undo.paste': 'F3', 'move.grow': 'F4', 'ins.mark': 'F5', 'line.del': 'F6', 'char.del': 'F7', again: 'F8', read: 'F9', 'save.edit': 'F10', 'abort.exit': 'F11', 'help.hold': 'F12',
  home: 'Home', end: 'End', 'box.left': 'NumpadDivide', 'box.right': 'NumpadMultiply', 'next.window': 'Insert', 'roll.up': 'PageUp', 'roll.down': 'PageDown', up: 'ArrowUp', down: 'ArrowDown', left: 'ArrowLeft', right: 'ArrowRight', pop: 'Delete',
  escape: 'Escape', tab: 'Tab', backspace: 'Backspace', return: 'Enter', 'caps.lock': 'CapsLock', 'control.l': 'ControlLeft', 'shift.l': 'ShiftLeft', 'shift.r': 'ShiftRight', space: 'Space',
  minus: 'Minus', equals: 'Equal', backquote: 'Backquote', 'bracket.open': 'BracketLeft', 'bracket.close': 'BracketRight', semicolon: 'Semicolon', quote: 'Quote', backslash: 'Backslash', delete: 'Aux11', comma: 'Comma', period: 'Period', slash: 'Slash',
  'kp.plus': 'NumpadAdd', 'kp.minus': 'NumpadSubtract', 'kp.period': 'NumpadDecimal', 'kp.enter': 'NumpadEnter',
  ...Object.fromEntries(FUNCTIONS.map((id, i) => [id, `Aux${i + 1}`])), ...Object.fromEntries(DIGITS.map((n) => [`kp${n}`, `Numpad${n}`])),
  ...Object.fromEntries(DIGITS.map((id) => [id, `Digit${id}`])), ...Object.fromEntries([...Q, ...A, ...Z].map((id) => [id, `Key${id.toUpperCase()}`])),
};

/** An arrow with something on either side of it. */
const arrow = (glyph: Glyph, name: string, before: string, after: string): HomeKey => {
  const beside = (text: string, x: number): Mark[] => (text ? [{ text, x, y: 0.5, size: 13, anchor: 'middle' }] : []);
  return { name, print: [...beside(before, 0.24), { glyph, x: 0.5, y: 0.5, size: 7 }, ...beside(after, 0.76)] };
};
const twoLines = (id: string): [string, KeyPrint] => [id, id.toUpperCase().replace('.', '\n')];

export const APOLLO: Board = homeBoard({
  look: { shell: '#d6cfbd', well: '#6d675c', tones: { light: '#c9c0a8', dark: '#968f84' }, ink: '#262322', font: HELVETICA, weight: 500, slope: { side: 4, back: 2, front: 6 }, round: 4 },
  type: { one: 14, pair: 12, word: 8.5 },
  keys: {
    ...Object.fromEntries([...Q, ...A, ...Z, ...FUNCTIONS, 'again', 'read', 'tab', 'delete', 'repeat', 'pop'].map((id) => [id, id.toUpperCase()])),
    ...Object.fromEntries([...EDIT, 'shell.cmd', 'save.edit', 'abort.exit', 'help.hold', 'caps.lock'].map(twoLines)),
    ...Object.fromEntries(DIGITS.map((id, i) => [id, `${'!@#$%^&*()'[i]}|${id}`])),
    ...Object.fromEntries(letters('0123456789').map((n) => [`kp${n}`, { print: n, name: `${n} on the number pad` }])),
    'kp.plus': { print: '+', name: 'Plus on the number pad' }, 'kp.minus': { print: '-', name: 'Minus on the number pad' }, 'kp.period': { print: '.', name: 'Period on the number pad' }, 'kp.enter': { print: 'ENTER', name: 'Enter on the number pad' },
    'next.window': 'NEXT\nWNDW', up: '^up', down: '^down', left: '^left', right: '^right',
    home: arrow('left', 'To the beginning of the line', '|', ''), end: arrow('right', 'To the end of the line', '', '|'),
    'box.left': arrow('left', 'Window to the left', '[', ']'), 'box.right': arrow('right', 'Window to the right', '[', ']'),
    'roll.up': arrow('up', 'Window up', '[', ']'), 'roll.down': arrow('down', 'Window down', '[', ']'),
    return: { name: 'Return', print: [{ text: 'RETURN', x: 0.5, y: 0.5, size: 8.5, anchor: 'middle', foot: true }] }, escape: 'ESC', backspace: 'BACK\nSPACE', 'control.l': 'CTRL', 'shift.l': 'SHIFT', 'shift.r': 'SHIFT', space: '',
    minus: '_|-', equals: '+|=', backquote: '~|`', 'bracket.open': '{|[', 'bracket.close': '}|]', backslash: '||\\', semicolon: ':|;', quote: '"|\'', comma: '<|,', period: '>|.', slash: '?|/',
  },
  tone: (id) => (DARK.has(id) ? 'dark' : 'light'),
  codes: { ...Object.fromEntries(Object.entries(CODES).map(([id, code]) => [id, [code]])), repeat: [] },
  latches: /^(shift|control)\.[lr]$/,
  blocks: [
    { at: [0, 0], rows: [
      EDIT.slice(0, 3), EDIT.slice(3), ['home', 'shell.cmd', 'end'], ['box.left', 'up', 'box.right'], ['left', 'next.window', 'right'], ['roll.up', 'down', 'roll.down'],
    ] },
    { at: [3.67, 0], rows: [
      [0.2, ...FUNCTIONS.slice(0, 5).map(half), 1, ...FUNCTIONS.slice(5).map(half), 0.5, 'again', 'read', 'save.edit', 'abort.exit', 'help.hold'],
      [0.75, 'escape', ...DIGITS, 'minus', 'equals', 'backquote', ['backspace', 1.25]],
      [0.75, ['tab', 1.5], ...Q, 'bracket.open', 'bracket.close', 0.75, 'delete'],
      ['control.l', ['caps.lock', 1.5], ...A, 'semicolon', 'quote', 1.5, 'backslash'],
      ['repeat', ['shift.l', 2], ...Z, 'comma', 'period', 'slash', ['shift.r', 2], 'pop'],
      [4.25, ['space', 8]],
    ] },
    { at: [21.42, 2], rows: [['kp7', 'kp8', 'kp9', 'kp.plus'], ['kp4', 'kp5', 'kp6', 'kp.minus'], ['kp1', 'kp2', 'kp3'], [['kp0', 2], 'kp.period']] },
  ],
  loose: [
    { id: 'return', x: 17.17, y: 2, w: 1.5, h: 2, notch: { w: 0.75, h: 1 } },
    { id: 'kp.enter', x: 24.42, y: 4, w: 1, h: 2 },
  ],
  main: [
    DIGITS, [0.5, ...Q], [0.75, ...A], [['shift.l', 1.25], ...Z, ['backspace', 2.25]],
    [['control.l', 1.5], ['tab', 1.25], ['space', 3.25], 'comma', 'period', ['return', 2.5]],
  ],
  more: [
    ['shell.cmd', 'read', 'save.edit', 'abort.exit', 'help.hold', 'again', 'pop'].map(half),
    [...EDIT, 'next.window'].map(half),
    ['minus', 'equals', 'backquote', 'bracket.open', 'bracket.close', 'semicolon', 'quote', 'slash', 'backslash'],
    ['escape', 'home', 'up', 'end', 'roll.up', 'box.left', 'box.right'].map(half),
    ['caps.lock', 'left', 'down', 'right', 'roll.down', 'delete'].map(half),
    FUNCTIONS,
  ] satisfies Row[],
  pad: [['kp7', 'kp8', 'kp9', 'kp.plus'], ['kp4', 'kp5', 'kp6', 'kp.minus'], ['kp1', 'kp2', 'kp3', 'kp.enter'], [['kp0', 2], 'kp.period', 1]],
  middle: [3.67, 19.67, 1],
});
