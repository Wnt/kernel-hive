import { describe, expect, it } from 'vitest';
import { NO_ROOM, pictureRect, roomFor } from './roomFor';

const stage = (w: number, h: number, aspect: number, badges = false) =>
  ({ w, h, aspect, badges, left: 10, right: 10, top: 10, bottom: 10, buttons: 2 });

/** Corner buttons as they stand: back, the row or column at the right, the two badges. */
function overlaps(i: ReturnType<typeof stage>): boolean {
  const room = roomFor(i);
  const p = pictureRect(i, room);
  const boxes = [
    [10, 10, 44, 44],
    room.stacked ? [i.w - 54, 10, 44, 94] : [i.w - 104, 10, 94, 44],
    ...(i.badges ? [[10, i.h - 54, 134, 44], [i.w - 144, i.h - 54, 134, 44]] : []),
  ];
  return boxes.some(([x, y, w, h]) => x < p.x + p.w && x + w > p.x && y < p.y + p.h && y + h > p.y);
}

describe('roomFor', () => {
  it('leaves a picture alone whose own bars hold the buttons', () => {
    expect(roomFor(stage(1440, 900, 4 / 3))).toEqual(NO_ROOM);
    expect(roomFor(stage(390, 844, 4 / 3, true))).toEqual(NO_ROOM);
  });

  it('moves the O2 out from under the back button and keeps it large', () => {
    const o2 = stage(1280, 800, 1600 / 1024);
    expect(pictureRect(o2, NO_ROOM).x).toBeLessThan(54);
    const p = pictureRect(o2, roomFor(o2));
    expect(p.x).toBeGreaterThanOrEqual(60);
    expect(p.w).toBeGreaterThan(1280 * 0.89);
  });

  it('keeps every shape clear of the buttons in every window', () => {
    for (const [w, h] of [[1280, 800], [1024, 768], [1920, 1080], [844, 390], [390, 844], [390, 430], [768, 1024], [320, 480]]) {
      for (const aspect of [1, 1.25, 4 / 3, 1.5625, 1.6, 16 / 9, 0.6, 2.4]) {
        for (const badges of [false, true]) expect(overlaps(stage(w, h, aspect, badges)), `${w}x${h} ${aspect} ${badges}`).toBe(false);
      }
    }
  });

  it('puts a column beside a drawing that is scrolled in a low window', () => {
    const room = roomFor({ ...stage(844, 390, 1.5), scrolls: true });
    expect(room).toEqual({ top: 0, bottom: 0, side: 110, stacked: false });
    // Where a column lets the whole drawing in, it goes there and not under a strip.
    expect(roomFor({ ...stage(1280, 800, 1.5), scrolls: true }).side).toBe(60);
  });

  it('asks for nothing before there is a layout', () => {
    expect(roomFor(stage(0, 0, 1))).toEqual(NO_ROOM);
    expect(roomFor(stage(800, 600, Number.NaN))).toEqual(NO_ROOM);
  });
});
