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
  let large: ReadonlySet<string> = new Set();
  const made = modelKeys('nokia9300', {
    rayAt: ([x]) => { aimed = x; return new Ray(); },
    keys: { at: () => keys[aimed] ?? null, touches: () => true, press: (wanted, raised) => { shown = wanted; large = raised; } },
  }, () => ({ sendKey: (key: number, down: boolean) => sent.push(`${down ? '+' : '-'}${key.toString(16)}`) }) as unknown as StreamControlHandle)!;
  const point = (pointerId: number, x: number, pointerType = 'touch') => ({ pointerId, clientX: x, clientY: 0, pointerType, button: 0 });
  /** The same point of the keyboard, elsewhere on the page. */
  const lower = (pointerId: number, x: number, clientY: number) => ({ ...point(pointerId, x), clientY });
  return { made, sent, point, lower, shown: () => Object.fromEntries(shown), large: () => [...large] };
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
    // Beside the keys it zooms at once.
    made.down(point(1, 0));
    expect(made.chord(point(2, 2))).toBe(false);
    made.drop();
    vi.advanceTimersByTime(1000);
    expect(sent).toEqual([]);
  });

  it('takes two fingers on keys for a zoom once they move apart, and presses nothing', () => {
    const { made, sent, point, lower, shown } = seat(['a', 'bksp']);
    made.down(point(1, 0));
    vi.advanceTimersByTime(40);
    made.down(point(2, 1));
    vi.advanceTimersByTime(200);
    made.move(lower(2, 1, 15));
    expect(made.zooming).toBe(false);
    made.move(lower(2, 1, 40));
    expect(made.zooming).toBe(true);
    made.drop();
    vi.advanceTimersByTime(1000);
    expect([sent, shown()]).toEqual([[], {}]);
  });

  it('does not take back what was typed before a zoom', () => {
    const { made, sent, point } = seat(['a', 's']);
    for (const x of [0, 1]) {
      made.down(point(1, x));
      made.up({ pointerId: 1 });
    }
    made.down(point(1, 0));
    made.drop();
    vi.advanceTimersByTime(3000);
    expect(sent).toEqual(['+61', '-61', '+73', '-73']);
  });

  it.each([60, 100, 130])('types with two thumbs %i ms apart, the last one still down', (gap) => {
    const text = 'jumpsoverthelazydoggo';
    const { made, sent, point } = seat([...text]);
    const steps = [...text].flatMap((_, i) => [
      { at: i * gap, act: () => { if (i) expect(made.chord(point(i, i))).toBe(true); made.down(point(i, i)); } },
      { at: (i + 1) * gap + 50, act: () => made.up({ pointerId: i }) },
    ]).sort((a, b) => a.at - b.at);
    let now = 0;
    for (const { at, act } of steps) {
      vi.advanceTimersByTime(at - now);
      now = at;
      expect(made.zooming).toBe(false);
      act();
    }
    vi.advanceTimersByTime(20000);
    const typed = sent.filter((edge) => edge.startsWith('+')).map((edge) => String.fromCharCode(parseInt(edge.slice(1), 16))).join('');
    expect(typed).toBe(text);
    expect(sent).toHaveLength(2 * text.length);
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

  it('shows the key under a finger large, and sends the one it has slid to when lifted', () => {
    const { made, sent, point, shown, large } = seat(['a', 's', null, 'shift.l']);
    made.down(point(1, 0));
    expect(large()).toEqual(['a']);
    vi.advanceTimersByTime(200);
    made.move(point(1, 1));
    expect([shown(), large()]).toEqual([{ s: 1 }, ['s']]);
    // Neither a gap nor a modifier takes the finger.
    made.move(point(1, 2));
    made.move(point(1, 3));
    expect(sent).toEqual([]);
    made.up({ pointerId: 1, type: 'pointerup' });
    vi.advanceTimersByTime(1000);
    expect(sent).toEqual(['+73', '-73']);
    expect([shown(), large()]).toEqual([{}, []]);
  });

  it('holds a key down that a finger rests on, and keeps it from then on', () => {
    const { made, sent, point } = seat(['a', 's']);
    made.down(point(1, 0));
    vi.advanceTimersByTime(550);
    expect(sent).toEqual(['+61']);
    made.move(point(1, 1));
    made.up({ pointerId: 1 });
    vi.advanceTimersByTime(1000);
    expect(sent).toEqual(['+61', '-61']);
  });

  it('starts at once with a key that runs on while it is held', () => {
    const { made, sent, point } = seat(['bksp']);
    made.down(point(1, 0));
    vi.advanceTimersByTime(100);
    expect(sent).toEqual(['+ff08']);
  });

  it('keeps the order of two thumbs that overlap', () => {
    const { made, sent, point } = seat(['a', 's']);
    made.down(point(1, 0));
    vi.advanceTimersByTime(100);
    expect(made.chord(point(2, 1))).toBe(true);
    made.down(point(2, 1));
    made.up({ pointerId: 2 });
    made.up({ pointerId: 1 });
    vi.advanceTimersByTime(1000);
    expect(sent.filter((edge) => edge.startsWith('+'))).toEqual(['+61', '+73']);
  });

  it('gives a key its Shift also when that is let go of first', () => {
    const { made, sent, point } = seat(['shift.l', 'a']);
    made.down(point(1, 0));
    vi.advanceTimersByTime(300);
    made.down(point(2, 1));
    made.up({ pointerId: 1 });
    made.up({ pointerId: 2 });
    vi.advanceTimersByTime(1000);
    expect(sent.slice(0, 2)).toEqual(['+ffe1', '+61']);
  });

  it('pushes the stick the way a finger drags it, without pressing it', () => {
    const { made, sent, point } = seat(['joy.c', 'joy.r', 'joy.d']);
    made.down(point(1, 0));
    vi.advanceTimersByTime(150);
    made.move(point(1, 1));
    expect(sent).toEqual(['+ffce']);
    made.move(point(1, 0));
    made.move(point(1, 2));
    made.up({ pointerId: 1 });
    vi.advanceTimersByTime(1000);
    expect(sent).toEqual(['+ffce', '-ffce', '+ffcc', '-ffcc']);
  });

  it('presses nothing when the phone takes the finger for itself', () => {
    const { made, sent, point, shown } = seat(['a']);
    made.down(point(1, 0));
    made.up({ pointerId: 1, type: 'pointercancel' });
    vi.advanceTimersByTime(1000);
    expect([sent, shown()]).toEqual([[], {}]);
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
    expect(modelKeys('sailfishos', {} as never, () => null)).toBeNull();
  });
});
