// The keyboard of the Symbolics XL1200 (blender/hq/machines: set_xl1200_kbd.py). The ids are the names of the keys in the model.
import type { Board } from './boardTypes';
import { half } from './fullPages';
import { homeBoard } from './homeBoard';
import { type KeyPrint } from './homeKeys';
import { HELVETICA } from './pcBoard';
import { type Row } from './pcKeys';

const letters = (row: string) => [...row];
const [DIGITS, Q, A, Z] = ['1234567890', 'qwertyuiop', 'asdfghjkl', 'zxcvbnm'].map(letters);
const RED = '#a8232e';
const red = (print: string): KeyPrint => ({ print, ink: RED });
const sides = <T>(names: string[], make: (name: string) => T) => Object.fromEntries(names.flatMap((name) => ['l', 'r'].map((side) => [`${name}.${side}`, make(name)])));
const said = (word: string) => word[0].toUpperCase() + word.slice(1);

/**
 * What each key is to the station: a key of a PC by streamhost/stations/symbolics/symbolics.keymap. The Aux keys are for
 * those that no PC has: the shapes, and the parentheses, backslash and colon that have other signs behind their Shift.
 */
const CODES: Record<string, string> = {
  select: 'F1', function: 'F2', network: 'F3', local: 'F4', resume: 'F5', abort: 'F6', suspend: 'F7', help: 'F8', complete: 'F9', end: 'F10', 'clear.input': 'F11', refresh: 'F12',
  square: 'Aux1', circle: 'Aux2', triangle: 'Aux3', 'paren.open': 'Aux4', 'paren.close': 'Aux5', backslash: 'Aux6', colon: 'Aux7', bar: 'Insert',
  escape: 'Escape', tab: 'Tab', rubout: 'Backspace', backspace: 'Delete', return: 'Enter', line: 'Home', page: 'PrintScreen', scroll: 'PageDown', repeat: 'Pause',
  'caps.lock': 'CapsLock', 'mode.lock': 'ScrollLock', space: 'Space', minus: 'Minus', equals: 'Equal', backquote: 'Backquote', semicolon: 'Semicolon', quote: 'Quote', comma: 'Comma', period: 'Period', slash: 'Slash',
  'shift.l': 'ShiftLeft', 'shift.r': 'ShiftRight', 'control.l': 'ControlLeft', 'control.r': 'ControlLeft', 'meta.l': 'AltLeft', 'meta.r': 'AltRight', 'super.l': 'MetaLeft', 'super.r': 'MetaRight',
  'hyper.l': 'NumLock', 'hyper.r': 'ControlRight', 'symbol.l': 'ContextMenu', 'symbol.r': 'ContextMenu',
  ...Object.fromEntries(DIGITS.map((id) => [id, `Digit${id}`])), ...Object.fromEntries([...Q, ...A, ...Z].map((id) => [id, `Key${id.toUpperCase()}`])),
};

const MODIFIERS: Row = ['shift.l', 'control.l', 'meta.l', 'super.l', 'hyper.l', 'symbol.l', 'repeat'].map(half);

export const SYMBOLICS: Board = homeBoard({
  look: { shell: '#98948b', well: '#3b3936', tones: { key: '#c6c3b8' }, ink: '#2c242a', font: HELVETICA, weight: 400, slope: { side: 4, back: 2, front: 6 }, round: 4 },
  type: { one: 14, pair: 12, word: 9.5 },
  keys: {
    ...Object.fromEntries([...Q, ...A, ...Z].map((id) => [id, id.toUpperCase()])),
    ...Object.fromEntries(DIGITS.map((id, i) => [id, `${'!@#$%^&*()'[i]}|${id}`])),
    ...Object.fromEntries(['function', 'escape', 'refresh', 'suspend', 'resume', 'abort', 'network', 'help', 'tab', 'page', 'complete', 'select', 'rubout', 'return', 'line', 'end', 'scroll'].map((id) => [id, said(id)])),
    square: { print: '□', name: 'Square' }, circle: { print: '○', name: 'Circle' }, triangle: { print: '△', name: 'Triangle' }, 'clear.input': 'Clear\nInput', backspace: 'Back\nSpace', space: '',
    colon: ':', minus: '—|-', equals: '+|=', backquote: '~|`', backslash: '{|\\', bar: '}||', 'paren.open': '[|(', 'paren.close': ']|)', semicolon: ':|;', quote: '"|\'', comma: '<|,', period: '>|.', slash: '?|/',
    local: red('Local'), repeat: red('Repeat'), 'caps.lock': red('Caps\nLock'), 'mode.lock': red('Mode\nLock'), ...sides(['shift', 'control', 'meta', 'super', 'hyper', 'symbol'], (name) => red(said(name))),
  },
  codes: Object.fromEntries(Object.entries(CODES).map(([id, code]) => [id, [code]])),
  latches: /^(shift|control|meta|super|hyper|symbol)\.[lr]$/,
  blocks: [{ at: [0, 0], rows: [
    ['function', 'escape', 'refresh', 'square', 'circle', 'triangle', 'clear.input', 'suspend', 'resume', 'abort'].map((id): [string, number] => [id, 2]),
    [['network', 2], 'colon', ...DIGITS, 'minus', 'equals', 'backquote', 'backslash', 'bar', ['help', 2]],
    [['local', 2], ['tab', 1.5], ...Q, 'paren.open', 'paren.close', 'backspace', ['page', 1.5], ['complete', 2]],
    [['select', 2], ['rubout', 1.75], ...A, 'semicolon', 'quote', ['return', 2], ['line', 1.25], ['end', 2]],
    ['caps.lock', ['symbol.l', 1.25], ['shift.l', 2], ...Z, 'comma', 'period', 'slash', ['shift.r', 2], ['symbol.r', 1.25], ['repeat', 1.25], ['mode.lock', 1.25]],
    ['hyper.l', 'super.l', 'meta.l', ['control.l', 1.75], ['space', 9], ['control.r', 1.75], 'meta.r', 'super.r', 'hyper.r', ['scroll', 1.5]],
  ] }],
  main: [
    DIGITS, [0.5, ...Q], [0.75, ...A], [['shift.l', 1.25], ...Z, ['rubout', 2.25]],
    [['control.l', 1.5], ['meta.l', 1.25], ['space', 3.25], 'comma', 'period', ['return', 2.5]],
  ],
  more: [
    ['select', 'function', 'network', 'local', 'abort', 'suspend', 'resume'].map(half),
    ['help', 'complete', 'end', 'clear.input', 'refresh', 'escape', 'tab'].map(half),
    ['paren.open', 'paren.close', 'colon', 'semicolon', 'quote', 'minus', 'equals', 'slash', 'backslash', 'bar', 'backquote'],
    ['line', 'page', 'scroll', 'backspace', 'square', 'circle', 'triangle', 'caps.lock', 'mode.lock'],
    MODIFIERS,
  ],
  middle: [2, 18, 1],
});
