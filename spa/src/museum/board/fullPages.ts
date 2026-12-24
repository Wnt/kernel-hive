// A keyboard of about a hundred keys closed up for a phone, for the machines that are no PCs: the pages behind the first.
import type { KeyPrint } from './homeKeys';
import type { Row } from './pcKeys';

export const SIGN_ROW: Row = ['Backquote', 'Minus', 'Equal', 'BracketLeft', 'BracketRight', 'Backslash', 'Semicolon', 'Quote', 'Slash'];
export const ARROWS: Record<string, KeyPrint> = { ArrowUp: '^up', ArrowDown: '^down', ArrowLeft: '^left', ArrowRight: '^right' };
export const half = (id: string): [string, number] => [id, 1.5];

/** Function keys, signs and the way about, with `held` at the end of the signs. */
export const more = (held: string): Row[] => [
  ['Escape', 'F1', 'F2', 'F3', 'F4', 'F5', 'F6'].map(half),
  ['Tab', 'F7', 'F8', 'F9', 'F10', 'F11', 'F12'].map(half),
  [...SIGN_ROW, half(held)],
  [...['ShiftLeft', 'Insert', 'Home', 'PageUp'].map(half), 1.5, half('ArrowUp'), 1.5],
  ['ControlLeft', 'Delete', 'End', 'PageDown', 'ArrowLeft', 'ArrowDown', 'ArrowRight'].map(half),
];

/** The number pad, with up to ten keys on its left; '' leaves a place empty. */
export function numbers(top: [string, string, string, string], right: [string, string], others: string[]): Row[] {
  const left = (row: number): Row => [0, 1].map((i) => (others[row * 2 + i] ? [others[row * 2 + i], 1.75] : 1.75));
  const wide = (ids: string[]): Row => ids.map((id) => (id ? [id, 1.625] : 1.625));
  return [
    [...left(0), 0.5, ...wide(top)],
    [...left(1), 0.5, ...wide(['Numpad7', 'Numpad8', 'Numpad9', right[0]])],
    [...left(2), 0.5, ...wide(['Numpad4', 'Numpad5', 'Numpad6', right[1]])],
    [...left(3), 0.5, ...wide(['Numpad1', 'Numpad2', 'Numpad3', ''])],
    [...left(4), 0.5, ['Numpad0', 3.25], ...wide(['NumpadDecimal', 'NumpadEnter'])],
  ];
}
