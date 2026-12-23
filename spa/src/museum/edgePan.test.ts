import { afterEach, describe, expect, it, vi } from 'vitest';
import { EdgePan, pushOf } from './edgePan';
import type { Hall } from './hall/engine';

describe('a mouse at the edge of an enlarged picture', () => {
  it('moves it only towards what is out of sight', () => {
    const page: [number, number] = [0, 1000];
    expect(pushOf(500, page, [-500, 1500])).toBe(0);
    expect(pushOf(10, page, [-500, 1500])).toBeGreaterThan(0);
    expect(pushOf(990, page, [-500, 1500])).toBeLessThan(0);
    expect(pushOf(10, page, [100, 1500])).toBe(0);
    expect(pushOf(990, page, [-500, 900])).toBe(0);
  });

  afterEach(() => { vi.unstubAllGlobals(); });

  it('brings the whole screen into sight, a little air round it, and then rests', () => {
    let frames: ((now: number) => void)[] = [];
    vi.stubGlobal('requestAnimationFrame', (fn: (now: number) => void) => frames.push(fn));
    vi.stubGlobal('cancelAnimationFrame', () => { frames = []; });
    vi.spyOn(performance, 'now').mockReturnValue(0);
    const shown = { left: -400, right: 1200, top: 100, bottom: 700 };
    const hall = {
      enlarged: true, seat: { settled: true, covered: 0 }, screenBox: () => shown,
      zoom: (_: number, from: number[], to: number[]) => { shown.left += to[0] - from[0]; shown.right += to[0] - from[0]; },
    } as unknown as Hall;
    const moved = vi.fn();
    const canvas = { getBoundingClientRect: () => ({ left: 0, right: 1000, top: 0, bottom: 800 }) } as HTMLCanvasElement;
    const pan = new EdgePan(hall, canvas, moved);
    pan.follow([2, 400]);
    let now = 0;
    for (; frames.length && now < 5000; now += 16) frames.splice(0).forEach((frame) => frame(now));
    expect(now).toBeLessThan(1500);
    expect(shown.left).toBeGreaterThanOrEqual(28);
    expect(shown.left).toBeLessThan(60);
    expect(moved).toHaveBeenCalledWith([2, 400]);
    // Until the mouse moves again it is still, also when the picture is enlarged further.
    pan.stop();
    expect(frames).toEqual([]);
  });
});
