import type { Ray } from 'three';
import { describe, expect, it } from 'vitest';
import type { StreamControlHandle } from '../three/useStreamControl';
import { boardFor } from './board';
import { shownBy } from './boardKeys';
import { modelKeys } from './modelKeys';

function seat(station: string, under: { id: string | null }) {
  const sent: string[] = [];
  let shown: Record<string, number> = {};
  const control = {
    sendKey: (keysym: number, down: boolean) => sent.push(`${down ? '+' : '-'}${keysym.toString(16)}`),
    sendKeyEvent: ({ code }: KeyboardEvent, down: boolean) => sent.push(`${down ? '+' : '-'}${code}`),
  } as unknown as StreamControlHandle;
  const made = modelKeys(station, {
    rayAt: () => ({}) as Ray,
    keys: { at: () => under.id, touches: () => true, press: (wanted) => { shown = Object.fromEntries(wanted); } },
  }, () => control)!;
  const event = { pointerId: 1, pointerType: 'mouse', clientX: 0, clientY: 0, button: 0 };
  const click = (id: string) => { under.id = id; made.down(event); made.up(event); };
  return { made, sent, click, event, shown: () => shown };
}
const last = <T,>(all: T[]) => all[all.length - 1];

describe('the keys of an ordinary computer on its model', () => {
  it('send what they are, a Star\'s OPEN and STOP too', () => {
    const { click, sent, made, event, shown } = seat('star', { id: 'F7' });
    made.down(event);
    expect(shown()).toEqual({ F7: 1 });
    made.up(event);
    expect(shown()).toEqual({});
    click('PageDown');
    expect(sent).toEqual(['+F7', '-F7', '+PageDown', '-PageDown']);
  });

  it('hold a clicked Shift for the next key, clicked or typed', () => {
    const { click, sent, made, shown } = seat('win311', { id: null });
    click('ShiftLeft');
    expect(shown()).toEqual({ ShiftLeft: 0.45 });
    click('KeyA');
    expect(sent).toEqual(['+ShiftLeft', '+KeyA', '-KeyA', '-ShiftLeft']);
    click('ShiftLeft');
    made.typed('KeyB', true);
    expect(shown()).toEqual({ ShiftLeft: 0.45, KeyB: 1 });
    made.typed('KeyB', false);
    expect(last(sent)).toBe('-ShiftLeft');
    expect(shown()).toEqual({});
  });

  it('are not for fingers, which have a larger keyboard on the page', () => {
    const { made, event, sent } = seat('win311', { id: 'KeyA' });
    expect(made.down({ ...event, pointerType: 'touch' })).toBe(false);
    expect(made.onCase({ ...event, pointerType: 'touch' })).toBe(false);
    expect(sent).toEqual([]);
  });

  it('go down with those one types, under the names the machine has for them', () => {
    const by = (station: string) => { const board = boardFor(station)!; return shownBy(board, board.sender(() => null)); };
    expect(['KeyA', 'Digit1', 'Enter'].map(by('win311'))).toEqual(['KeyA', 'Digit1', 'Enter']);
    expect(['Escape', 'Backquote'].map(by('daybreak'))).toEqual(['stop', 'Escape']);
    expect(['Enter', 'ShiftLeft', 'Backspace', 'F24'].map(by('c64'))).toEqual(['return', 'shift.l', 'del', null]);
  });
});
