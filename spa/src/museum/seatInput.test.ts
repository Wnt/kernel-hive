// Fingers, pen and mouse at a machine in the hall, with the station page's own
// touch model behind them: what reaches the machine, and what the hall does itself.
import { createElement } from 'react';
import { act, create } from 'react-test-renderer';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { StreamControlHandle } from '../three/useStreamControl';
import type { GestureState, Vec2 } from '../ui/grid/StreamView/types';
import { useTouchControl, type TouchControl } from '../ui/grid/StreamView/useTouchControl';
import { GuideHand, type GuidedHall } from './guideAside';
import type { Hall } from './hall/engine';
import { listenAtSeat } from './seatInput';

vi.mock('../ui/grid/StreamView/env', () => ({ isTouchDevice: () => true }));

/** A page of 400 by 800 with the machine's screen, 640 by 480, on its upper 300 pixels. */
function sit({ rel = false } = {}) {
  const asked = { paused: false };
  const page = Object.assign(new EventTarget(), {
    setTimeout: (fn: () => void, ms: number) => setTimeout(fn, ms), clearTimeout: (id: number) => clearTimeout(id),
  });
  vi.stubGlobal('window', page);
  vi.stubGlobal('document', Object.assign(new EventTarget(), { hidden: false }));
  const canvas = Object.assign(new EventTarget(), { dataset: {}, setPointerCapture: () => {} }) as unknown as HTMLCanvasElement;
  const sent: string[] = [];
  const control = {
    sendMouseMove: (x: number, y: number) => sent.push(`to ${x},${y}`),
    sendMouseMoveRel: (x: number, y: number) => sent.push(`by ${x},${y}`),
    sendMouseButton: (b: number, down: boolean, x?: number, y?: number) => sent.push(`${down ? '+' : '-'}${b}${x === undefined ? '' : ` ${x},${y}`}`),
    getResolution: () => ({ w: 640, h: 480 }), setAudioEnabled: () => {}, releaseAllKeys: () => {},
    sendKeyEvent: ({ code }: KeyboardEvent, down: boolean) => sent.push(`${down ? '+' : '-'}${code}`),
  } as unknown as StreamControlHandle;
  const zoom = vi.fn();
  const onLeave = vi.fn();
  const hall = {
    seat: { settled: true }, zoom, onPanel: () => false, onKeyboard: ([, y]: Vec2 & number[]) => y > 600,
    screenAt: ([x, y]: number[], nearest: boolean) => (y < 300 || nearest ? [x / 400, Math.min(1, y / 300)] : null),
  } as unknown as Hall;
  const onKeyboard = vi.fn();
  /** A drive beside the screen, on the left. */
  const hand = { at: ([x, y]: number[]) => (y > 300 && x < 20 ? 'tray_cd' : null), click: vi.fn(), nearer: vi.fn(() => false) };
  /** A guide beside the machine, at the foot of the page, and one on the desk. */
  const guided = { rayAt: ([x]: number[]) => x, redraw: () => {}, sheetAt: ([, y]: number[]) => (y > 760 ? 0 : null),
    manuals: { open: false, held: { at: 0, step: vi.fn((_by: number) => true), shareOf: (x: unknown) => (x as number) / 400 } } };
  const take = vi.fn();
  const guide = new GuideHand(guided as unknown as GuidedHall, ([x, y]) => x > 380 && y > 700, take, () => {});
  const [pressed, spot] = [new Set<number>(), { current: null as Vec2 | null }];
  let touch!: TouchControl;
  function Probe() {
    touch = useTouchControl({
      pointerRel: rel, controlRef: { current: control }, pressedButtonsRef: { current: pressed }, lastGuestRef: spot,
      gestureRef: { current: { s: 1 } as GestureState }, stageRef: { current: null }, presentAspect: null, track: () => 1.6,
    });
    return null;
  }
  act(() => { create(createElement(Probe)); });
  const stop = listenAtSeat(canvas, hall, { touch, pressed, spot }, () => ({
    control, paused: asked.paused, onInput: () => {}, onHold: () => {}, onLeave, onKeyboard, hand, keys: null, guide,
  }));
  const fire = (type: string, x: number, y: number, more: Partial<PointerEvent> = {}) => act(() => {
    const event = Object.assign(new Event(type, { cancelable: true }), {
      pointerId: 1, pointerType: 'touch', button: type === 'pointermove' ? -1 : 0, buttons: type === 'pointerup' ? 0 : 1, clientX: x, clientY: y, ...more,
    });
    // The page hears of it first, as in the capture phase.
    const first = Object.assign(new Event(type), { pointerType: event.pointerType });
    page.dispatchEvent(first);
    canvas.dispatchEvent(event);
  });
  const tap = (x: number, y: number, more: Partial<PointerEvent> = {}) => {
    fire('pointerdown', x, y, more);
    fire('pointerup', x, y, more);
    fire('click', x, y, more);
  };
  const key = (type: string, code: string) => {
    window.dispatchEvent(Object.assign(new Event(type, { cancelable: true }), { key: code, code }));
  };
  return { asked, guided, take, key, fire, tap, sent, zoom, onLeave, onKeyboard, hand, stop, pressed, touch: () => touch };
}

describe('at a machine in the hall', () => {
  beforeEach(() => { vi.useFakeTimers(); });
  afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });

  it('a click on a drive opens it, and one beside it gets up', () => {
    const { tap, hand, onLeave } = sit();
    tap(10, 400, { pointerType: 'mouse' });
    tap(10, 700);
    expect(hand.click.mock.calls).toEqual([['tray_cd'], ['tray_cd']]);
    // A finger gets a lever that is too small for it closer first; the mouse hits it.
    hand.nearer.mockReturnValue(true);
    tap(10, 700);
    expect(hand.click).toHaveBeenCalledTimes(2);
    tap(10, 400, { pointerType: 'mouse' });
    expect(hand.click).toHaveBeenCalledTimes(3);
    expect(onLeave).not.toHaveBeenCalled();
    tap(100, 400);
    expect(onLeave).toHaveBeenCalledTimes(1);
  });

  it('a finger moves the pointer by as much as it moves itself, and a tap clicks there', () => {
    const { fire, tap, sent } = sit();
    fire('pointerdown', 50, 50);
    fire('pointermove', 100, 50);
    fire('pointerup', 100, 50);
    expect(sent).toEqual(['to 400,240']);
    tap(10, 10);
    vi.advanceTimersByTime(300);
    expect(sent.slice(1)).toEqual(['+0', '-0']);
  });

  it('a tap and then a drag holds the button down', () => {
    const { fire, tap, sent } = sit();
    tap(50, 50);
    fire('pointerdown', 50, 50);
    fire('pointermove', 50, 100);
    fire('pointerup', 50, 100);
    vi.advanceTimersByTime(300);
    expect(sent).toEqual(['+0 320,240', 'to 320,320', '-0']);
  });

  it('a machine that draws its own pointer only hears how far', () => {
    const { fire, tap, sent } = sit({ rel: true });
    fire('pointerdown', 50, 50);
    fire('pointermove', 100, 50);
    fire('pointerup', 100, 50);
    tap(10, 10);
    vi.advanceTimersByTime(300);
    expect(sent).toEqual(['by 80,0', '+0', '-0']);
  });

  it('beside the screen a drag moves the pointer too, and a tap gets up or brings the keyboard', () => {
    const { fire, tap, sent, onLeave, onKeyboard } = sit();
    fire('pointerdown', 50, 500);
    fire('pointermove', 100, 500);
    fire('pointerup', 100, 500);
    fire('click', 100, 500);
    expect(sent).toEqual(['to 400,240']);
    expect(onLeave).not.toHaveBeenCalled();
    tap(50, 700);
    expect(onKeyboard).toHaveBeenCalledOnce();
    tap(50, 500);
    expect(onLeave).toHaveBeenCalledOnce();
    expect(sent).toHaveLength(1);
  });

  it('a long press beside the screen, which has no click, does not get up with the next tap on it', () => {
    const { fire, tap, onLeave } = sit();
    fire('pointerdown', 50, 400);
    fire('pointerup', 50, 400);
    tap(50, 50);
    expect(onLeave).not.toHaveBeenCalled();
  });

  it('two fingers only zoom, and let go of a drag', () => {
    const { fire, tap, sent, zoom, pressed } = sit();
    tap(50, 50);
    fire('pointerdown', 50, 50);
    fire('pointerdown', 150, 50, { pointerId: 2 });
    expect(sent).toEqual(['+0 320,240', '-0']);
    fire('pointermove', 250, 50, { pointerId: 2 });
    expect(zoom.mock.calls[0][0]).toBeCloseTo(2);
    fire('pointerup', 250, 50, { pointerId: 2 });
    fire('pointermove', 90, 90);
    fire('pointerup', 90, 90);
    expect(sent).toHaveLength(2);
    expect(pressed.size).toBe(0);
  });

  it('nothing stays pressed when one gets up', () => {
    const { tap, sent, stop } = sit();
    tap(50, 50);
    stop();
    vi.advanceTimersByTime(300);
    expect(sent).toEqual(['+0 320,240', '-0']);
  });

  it('nothing is still pressed by the time the page hears that one leaves', () => {
    const { fire, sent, onLeave } = sit();
    const mouse = { pointerType: 'mouse' };
    fire('pointerdown', 50, 50, mouse);
    onLeave.mockImplementation(() => sent.push('left'));
    window.dispatchEvent(Object.assign(new Event('keydown', { cancelable: true }), { key: 'Escape', code: 'Escape' }));
    vi.advanceTimersByTime(5000);
    expect(sent).toEqual(['+0 80,80', '-0 80,80', 'left']);
  });

  it('a key held as a page comes over the machine still comes up, and a tapped Escape does not get up', () => {
    const { asked, key, sent, onLeave } = sit();
    vi.stubGlobal('document', Object.assign(document, { fullscreenElement: null }));
    key('keydown', 'KeyA');
    key('keydown', 'Escape');
    asked.paused = true;
    key('keyup', 'KeyA');
    key('keyup', 'Escape');
    vi.advanceTimersByTime(5000);
    expect(sent).toEqual(['+KeyA', '-KeyA']);
    expect(onLeave).not.toHaveBeenCalled();
  });

  it('the next tap after the button is a right click, with a finger and with a pen', () => {
    const { tap, sent, touch } = sit();
    act(() => touch().setArm('right-click'));
    tap(50, 50);
    vi.advanceTimersByTime(300);
    expect(sent).toEqual(['+2 320,240', '-2']);
    act(() => touch().setArm('right-click'));
    tap(200, 150, { pointerType: 'pen' });
    tap(200, 150, { pointerType: 'pen' });
    expect(sent.slice(2)).toEqual(['+2 320,240', '-2 320,240', '+0 320,240', '-0 320,240']);
  });

  it('a mouse still points where it is', () => {
    const { fire, sent } = sit();
    const mouse = { pointerType: 'mouse' };
    fire('pointermove', 100, 75, { ...mouse, buttons: 0 });
    fire('pointerdown', 100, 75, mouse);
    fire('pointerup', 100, 75, mouse);
    expect(sent).toEqual(['to 160,120', '+0 160,120', '-0 160,120']);
  });

  it('the guide on the desk is taken with a click, and leafed through beside the machine without getting up', () => {
    const { fire, tap, guided, take, sent, onLeave, onKeyboard } = sit();
    const mouse = { pointerType: 'mouse' };
    tap(390, 780, mouse);
    expect(take).toHaveBeenCalledTimes(1);
    guided.manuals.open = true;
    const { step } = guided.manuals.held;
    tap(200, 780, mouse);
    tap(200, 780);
    tap(20, 780, mouse);
    expect(step.mock.calls).toEqual([[1], [1], [-1]]);
    fire('pointerdown', 200, 780, mouse);
    fire('pointermove', 200, 100, mouse);
    fire('pointerup', 200, 100, mouse);
    fire('click', 200, 100, mouse);
    expect(step).toHaveBeenCalledTimes(3);
    expect([sent, onLeave.mock.calls, onKeyboard.mock.calls]).toEqual([[], [], []]);
  });

  it('after the last page of a guide comes the first', () => {
    const { tap, guided } = sit();
    guided.manuals.open = true;
    const { held } = guided.manuals;
    held.at = 2;
    held.step.mockReturnValueOnce(false);
    tap(200, 780, { pointerType: 'mouse' });
    expect(held.step.mock.calls).toEqual([[1], [-2]]);
  });

  it('under a guide that has the page to itself a machine hears nothing, and nobody gets up', () => {
    const { asked, fire, tap, sent, onLeave, onKeyboard } = sit();
    asked.paused = true;
    tap(50, 50);
    tap(100, 500);
    tap(100, 700);
    fire('pointermove', 100, 75, { pointerType: 'mouse', buttons: 0 });
    vi.advanceTimersByTime(300);
    expect([sent, onLeave.mock.calls, onKeyboard.mock.calls]).toEqual([[], [], []]);
  });
});
