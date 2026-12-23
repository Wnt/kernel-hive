import { Ray } from 'three';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { StreamControlHandle } from '../three/useStreamControl';
import { LATCHED } from './hall/keybed';
import { modelKeys } from './modelKeys';

/** A hall where the key under a point is written into it: x picks it. */
function seat(keys: (string | null)[]) {
  const sent: string[] = [];
  let shown: ReadonlyMap<string, number> = new Map();
  let aimed = 0;
  const made = modelKeys('nokia9300', {
    rayAt: ([x]) => { aimed = x; return new Ray(); },
    keys: { at: () => keys[aimed] ?? null, touches: () => true, press: (wanted) => { shown = wanted; } },
  }, () => ({ sendKey: (key: number, down: boolean) => sent.push(`${down ? '+' : '-'}${key.toString(16)}`) }) as unknown as StreamControlHandle)!;
  const point = (pointerId: number, x: number, pointerType = 'touch') => ({ pointerId, clientX: x, clientY: 0, pointerType, button: 0 });
  return { made, sent, point, shown: () => Object.fromEntries(shown) };
}

describe('pressing the keys on a model', () => {
  beforeEach(() => { vi.useFakeTimers(); });
  afterEach(() => { vi.useRealTimers(); });

  it('holds a key as long as the mouse does', () => {
    const { made, sent, point, shown } = seat(['a']);
    expect(made.down(point(1, 0, 'mouse'))).toBe(true);
    expect(sent).toEqual(['+61']);
    expect(shown()).toEqual({ a: 1 });
    vi.advanceTimersByTime(1000);
    made.up({ pointerId: 1 });
    expect(sent).toEqual(['+61', '-61']);
    expect(shown()).toEqual({});
  });

  it('leaves a click beside the keys to others', () => {
    const { made, point } = seat([null]);
    expect(made.down(point(1, 0, 'mouse'))).toBe(false);
    expect(made.up({ pointerId: 1 })).toBe(false);
  });

  it('presses nothing when a second finger comes to zoom', () => {
    const { made, sent, point } = seat(['a', 'b']);
    made.down(point(1, 0));
    expect(made.chord(point(2, 1))).toBe(false);
    made.letGo();
    vi.advanceTimersByTime(1000);
    expect(sent).toEqual([]);
  });

  it('sends a tap shorter than that wait', () => {
    const { made, sent, point } = seat(['a']);
    made.down(point(1, 0));
    made.up({ pointerId: 1 });
    vi.advanceTimersByTime(1000);
    expect(sent).toEqual(['+61', '-61']);
  });

  it('plays a chord with a finger that holds Shift', () => {
    const { made, sent, point } = seat(['shift.l', 'a']);
    made.down(point(1, 0));
    vi.advanceTimersByTime(300);
    expect(made.chord(point(2, 1))).toBe(true);
    made.down(point(2, 1));
    vi.advanceTimersByTime(1000);
    expect(sent).toEqual(['+ffe1', '+61']);
  });

  it('keeps a tapped Shift half down until the next key', () => {
    const { made, point, shown } = seat(['shift.l', 'a']);
    made.down(point(1, 0, 'mouse'));
    made.up({ pointerId: 1 });
    expect(shown()).toEqual({ 'shift.l': LATCHED });
    made.down(point(1, 1, 'mouse'));
    expect(shown()).toEqual({ a: 1 });
  });

  it('shows what is typed on the visitor\'s own keyboard, and sends none of it twice', () => {
    const { made, sent, shown } = seat([]);
    made.typed('KeyQ', true);
    made.typed('F1', true);
    expect(shown()).toEqual({ q: 1, cba1: 1 });
    made.typed('KeyQ', false);
    expect(shown()).toEqual({ cba1: 1 });
    made.letGo();
    expect(shown()).toEqual({});
    expect(sent).toEqual([]);
  });

  it('a Mac does not leave a key down that came up under Command', () => {
    vi.stubGlobal('navigator', { platform: 'MacIntel' });
    const { made, shown } = seat([]);
    made.typed('MetaLeft', true);
    made.typed('KeyQ', true);
    expect(shown()).toEqual({ q: 1 });
    made.typed('MetaLeft', false);
    expect(shown()).toEqual({});
    vi.unstubAllGlobals();
  });

  it('is only for machines that are all keys, and tells that this one has no pointer', () => {
    expect(seat([]).made.pointer).toBe(false);
    expect(modelKeys('hpm477', {} as never, () => null)).toBeNull();
    expect(modelKeys('c64', {} as never, () => null)).toBeNull();
  });
});
