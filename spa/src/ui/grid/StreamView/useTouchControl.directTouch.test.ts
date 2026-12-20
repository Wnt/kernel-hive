// A finger on a TOUCHSCREEN exhibit (a device drawing with `touch: 'stream'`,
// the hpm477's panel) points DIRECTLY: a tap is a press and release at the
// finger, a swipe is a drag the panel pages by. The 2026-12-20 phone bug: a
// touch device started every abs station in the trackpad, whose tap clicked at
// the virtual cursor (the panel's centre, between the icons) and whose drag only
// glided that cursor — so no tap on Copy and no swipe ever reached the panel.
import { createElement } from 'react';
import { act, create } from 'react-test-renderer';
import { describe, expect, it, vi } from 'vitest';
import type { StreamControlHandle } from '../../../three/useStreamControl';
import { initialTrackpad, useTouchControl, type TouchControl } from './useTouchControl';
import type { GestureState, Vec2 } from './types';

vi.mock('./env', () => ({ isTouchDevice: () => true }));

type Call = { kind: 'button'; b: number; down: boolean; x?: number; y?: number } | { kind: 'move'; x: number; y: number };

/** A window with listeners (the hook's auto rule) and timers (the trackpad's
 *  deferred release), in the node test environment. */
function fakeWindow() {
  const listeners = new Map<string, Set<EventListener>>();
  const w = {
    setTimeout: (fn: () => void, ms: number) => setTimeout(fn, ms),
    clearTimeout: (id: number) => clearTimeout(id),
    addEventListener: (t: string, fn: EventListener) => { (listeners.get(t) ?? listeners.set(t, new Set()).get(t))!.add(fn); },
    removeEventListener: (t: string, fn: EventListener) => { listeners.get(t)?.delete(fn); },
    fire: (t: string, e: Partial<PointerEvent>) => { for (const fn of listeners.get(t) ?? []) fn({ type: t, ...e } as Event); },
  };
  (globalThis as unknown as { window: unknown }).window = w;
  return w;
}

function mount(directTouch: boolean, res = { w: 480, h: 272 }) {
  const win = fakeWindow();
  const calls: Call[] = [];
  const controlRef = {
    current: {
      sendMouseMove: (x: number, y: number) => { calls.push({ kind: 'move', x, y }); },
      sendMouseMoveRel: () => {},
      sendMouseButton: (b: number, down: boolean, x?: number, y?: number) => { calls.push({ kind: 'button', b, down, x, y }); },
      getResolution: () => res,
    } as unknown as StreamControlHandle,
  };
  let tc: TouchControl | null = null;
  function Probe() {
    tc = useTouchControl({
      pointerRel: false, directTouch, controlRef,
      pressedButtonsRef: { current: new Set<number>() },
      lastGuestRef: { current: null as Vec2 | null },
      gestureRef: { current: { x: 0, y: 0, s: 1 } as GestureState },
      stageRef: { current: null },
      presentAspect: null,
    });
    return null;
  }
  act(() => { create(createElement(Probe)); });
  return { tc: () => tc as unknown as TouchControl, calls, win };
}

const buttons = (calls: Call[]) => calls.filter((c) => c.kind === 'button');

describe('initialTrackpad', () => {
  it('a touch device starts on the trackpad, except on a touchscreen exhibit', () => {
    expect(initialTrackpad(false, false, true)).toBe(true);
    expect(initialTrackpad(false, true, true)).toBe(false);
    expect(initialTrackpad(false, true, false)).toBe(false);
    expect(initialTrackpad(false, false, false)).toBe(false);
  });
  it('a rel station is the trackpad whatever else holds', () => {
    expect(initialTrackpad(true, true, true)).toBe(true);
  });
});

describe('useTouchControl — a touchscreen exhibit takes a finger directly', () => {
  it('starts direct on a touch device, and a finger contact does not flip it to the trackpad', () => {
    const h = mount(true);
    expect(h.tc().trackpadMode).toBe(false);
    act(() => { h.win.fire('pointerdown', { pointerType: 'touch' }); });
    expect(h.tc().trackpadRef.current).toBe(false);
  });

  it('a TAP presses and releases at the finger (Copy at panel 95,125)', () => {
    const h = mount(true);
    const ctl = h.tc().controller;
    ctl.begin(1, 95, 125, 0, 100, 400);
    ctl.end(1, 96, 125, 150, 101, 400); // a finger's wobble stays one point
    expect(buttons(h.calls)).toEqual([
      { kind: 'button', b: 0, down: true, x: 95, y: 125 },
      { kind: 'button', b: 0, down: false, x: 95, y: 125 },
    ]);
  });

  it('a SWIPE is a held drag: down at the start, moves, up at the end', () => {
    const h = mount(true);
    const ctl = h.tc().controller;
    ctl.begin(1, 400, 136, 0, 360, 400);
    for (let i = 1; i <= 10; i++) ctl.move(1, 400 - i * 30, 136, i * 15, 360 - i * 25, 400);
    ctl.end(1, 100, 136, 170, 110, 400);
    const b = buttons(h.calls);
    expect(b[0]).toEqual({ kind: 'button', b: 0, down: true, x: 400, y: 136 });
    expect(b[b.length - 1]).toEqual({ kind: 'button', b: 0, down: false, x: 100, y: 136 });
    expect(h.calls.filter((c) => c.kind === 'move').length).toBeGreaterThan(3);
  });

  it('REGRESSION: without it a tap clicks the trackpad cursor (the centre), not the finger', () => {
    const h = mount(false);
    expect(h.tc().trackpadMode).toBe(true);
    const ctl = h.tc().controller;
    ctl.begin(1, 95, 125, 0, 100, 400);
    ctl.end(1, 95, 125, 60, 100, 400);
    expect(buttons(h.calls)[0]).toMatchObject({ down: true, x: 240, y: 136 });
  });
});
