import { describe, expect, it } from 'vitest';
import { screenRender } from './deviceScreenScale';

const PANEL = { w: 480, h: 272 };
const box = (width: number, left = 10.3, top = 20.6) => ({ left, top, width, height: (width * 272) / 480 });

describe('screenRender: the panel picture on device pixels', () => {
  it('is an exact integer multiple, on whole device pixels, nearest-neighbour, when one fits', () => {
    // 480x272 CSS at DPR 2 = 2x; 1000 CSS at DPR 1 = 2x with a thin margin
    for (const [w, dpr, k] of [[480, 2, 2], [500, 2, 2], [1000, 1, 2], [960, 1, 2], [490, 1, 1], [720, 2, 3]]) {
      const r = screenRender(box(w), dpr, PANEL);
      expect(r.crisp, `${w}@${dpr}`).toBe(true);
      expect(r.w * dpr).toBeCloseTo(k * 480, 9);
      expect(r.h * dpr).toBeCloseTo(k * 272, 9);
      expect((10.3 + r.x) * dpr).toBeCloseTo(Math.round((10.3 + r.x) * dpr), 9);
      expect((20.6 + r.y) * dpr).toBeCloseTo(Math.round((20.6 + r.y) * dpr), 9);
    }
  });

  it('scales smoothly when no integer multiple fits: below the native size, or between multiples', () => {
    for (const [w, dpr] of [[310, 1], [173, 2], [400, 1], [700, 1], [650, 2]]) {
      const r = screenRender(box(w), dpr, PANEL);
      expect(r.crisp, `${w}@${dpr}`).toBe(false);
      expect(r.w).toBeCloseTo(w, 9);
      expect(r.x).toBeCloseTo(0, 9);
    }
  });

  it('never overflows the drawn screen by more than 2%, and fits a letterboxed box', () => {
    const r = screenRender({ left: 0, top: 0, width: 1000, height: 200 }, 1, PANEL);
    expect(r.h).toBeLessThanOrEqual(200 * 1.02);
    expect(r.w / r.h).toBeCloseTo(480 / 272, 9);
  });
});
