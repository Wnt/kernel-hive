// A gamepad in the hall: what its sticks and buttons do, and what they leave alone.
import { afterEach, describe, expect, it, vi } from 'vitest';
import { listenToGamepad, pull, STEP_BACK } from './gamepad';
import type { Hall } from './hall/engine';
import type { Asked } from './input';

function enter({ mapping = 'standard' } = {}) {
  const pad = { connected: true, mapping, axes: [0, 0, 0, 0], buttons: Array.from({ length: 17 }, () => ({ pressed: false })) };
  const page = new EventTarget();
  const document = { body: new EventTarget(), hidden: false, hasFocus: () => true, pointerLockElement: null as unknown };
  let next: ((now: number) => void) | null = null;
  let now = performance.now();
  vi.stubGlobal('window', page);
  vi.stubGlobal('document', document);
  vi.stubGlobal('navigator', { getGamepads: () => [null, pad] });
  vi.stubGlobal('KeyboardEvent', class extends Event {
    key: string;
    constructor(type: string, init: EventInit & { key: string }) { super(type, init); this.key = init.key; }
  });
  vi.stubGlobal('requestAnimationFrame', (call: (now: number) => void) => { next = call; return 1; });
  vi.stubGlobal('cancelAnimationFrame', () => { next = null; });
  const machine = { kind: 'machine', part: 1, station: 'its' };
  const hall = {
    pointer: [5, 5] as [number, number] | null, away: false, aim: vi.fn(), push: vi.fn(), aimed: vi.fn(() => machine), bench: { orbit: vi.fn() },
  };
  const asked = { reading: false, apart: false, seated: false, open: vi.fn() };
  const escaped = vi.fn();
  document.body.addEventListener('keydown', (event) => escaped((event as KeyboardEvent).key));
  const stop = listenToGamepad(hall as unknown as Hall, () => asked as unknown as Asked);
  const frame = (axes = [0, 0, 0, 0], ...down: number[]) => {
    pad.axes = axes;
    pad.buttons = pad.buttons.map((_, i) => ({ pressed: down.includes(i) }));
    now += 16;
    const call = next;
    next = null;
    call?.(now);
  };
  return { asked, document, escaped, frame, hall, machine, pad, page, running: () => next !== null, stop };
}

describe('a gamepad in the hall', () => {
  afterEach(() => { vi.unstubAllGlobals(); });

  it('a stick at rest does nothing, and one at its rim no more than all', () => {
    expect(pull(0.1, -0.1)).toEqual([0, 0]);
    expect(pull(0, -1)).toEqual([0, -1]);
    expect(Math.hypot(...pull(1, 1))).toBeCloseTo(1);
    expect(Math.hypot(...pull(0.2, 0))).toBeLessThan(0.1);
  });

  it('the left stick walks, a trigger runs, and letting go stands still once', () => {
    const { frame, hall } = enter();
    frame();
    expect(hall.push).not.toHaveBeenCalled(); // the keys may be walking
    frame([0, -1, 0, 0]);
    expect(hall.push).toHaveBeenLastCalledWith({ ahead: 1, right: 0, run: false });
    frame([1, 0, 0, 0], 7);
    expect(hall.push).toHaveBeenLastCalledWith({ ahead: -0, right: 1, run: true });
    frame();
    frame();
    expect(hall.push).toHaveBeenCalledTimes(3);
    expect(hall.push).toHaveBeenLastCalledWith({ ahead: 0, right: 0, run: false });
  });

  it('the right stick looks round, and aims with the middle of the picture', () => {
    const { frame, hall } = enter();
    frame([0, 0, 1, 0]);
    expect(hall.aim.mock.lastCall![0]).toBeGreaterThan(0);
    expect(hall.pointer).toBeNull();
  });

  it('uses what one aims at once for each press', () => {
    const { asked, frame, hall, machine } = enter();
    frame([0, 0, 0, 0], 0);
    frame([0, 0, 0, 0], 0);
    expect(asked.open).toHaveBeenCalledOnce();
    expect(asked.open).toHaveBeenCalledWith(machine);
    expect(hall.pointer).toBeNull();
  });

  it('at a machine it only gets up', () => {
    const { asked, escaped, frame, hall, page } = enter();
    asked.seated = true;
    frame([1, 1, 1, 1], 0);
    expect([hall.push, hall.aim, asked.open].some((one) => one.mock.calls.length)).toBe(false);
    const up = vi.fn((event: Event) => event.preventDefault());
    page.addEventListener(STEP_BACK, up);
    frame([0, 0, 0, 0], 1);
    expect(up).toHaveBeenCalledOnce();
    expect(escaped).not.toHaveBeenCalled(); // which the machine would get
    page.removeEventListener(STEP_BACK, up);
    frame();
    frame([0, 0, 0, 0], 1); // the printer, or a guide in hand
    expect(escaped).toHaveBeenCalledWith('Escape');
  });

  it('turns a machine in parts, and puts it together', () => {
    const { asked, escaped, frame, hall } = enter();
    asked.apart = true;
    frame([0, -1, 1, 0]);
    expect(hall.bench.orbit).toHaveBeenCalledOnce();
    expect(hall.push).not.toHaveBeenCalled();
    frame([0, 0, 0, 0], 1);
    expect(escaped).toHaveBeenCalledOnce();
  });

  it('leaves a captured mouse alone', () => {
    const { document, escaped, frame } = enter();
    document.pointerLockElement = {};
    frame([0, 0, 0, 0], 1);
    expect(escaped).not.toHaveBeenCalled();
  });

  it('is for the window one uses only', () => {
    const { asked, document, frame, hall } = enter();
    frame([0, -1, 0, 0]);
    document.hasFocus = () => false;
    frame([0, -1, 0, 0], 0);
    expect(hall.push).toHaveBeenLastCalledWith({ ahead: 0, right: 0, run: false });
    document.hasFocus = () => true;
    frame([0, 0, 0, 0], 0); // held down since before
    expect(asked.open).not.toHaveBeenCalled();
  });

  it('stands still when it is unplugged, and starts again', () => {
    const { frame, hall, pad, page, running } = enter();
    frame([0, -1, 0, 0]);
    pad.connected = false;
    frame([0, -1, 0, 0]);
    expect(hall.push).toHaveBeenLastCalledWith({ ahead: 0, right: 0, run: false });
    expect(running()).toBe(false);
    pad.connected = true;
    page.dispatchEvent(new Event('gamepadconnected'));
    expect(running()).toBe(true);
  });

  it('one with another layout does nothing', () => {
    expect(enter({ mapping: '' }).running()).toBe(false);
  });
});
