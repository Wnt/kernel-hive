import { Texture } from 'three';
import { describe, expect, it } from 'vitest';
import { partOn, sizeOf } from './fit';

const picture = (width: number, height: number) => new Texture({ width, height } as HTMLCanvasElement);

describe('the part of a picture that fills the glass', () => {
  it('leaves bars above and below a wide desktop on a tube', () => {
    const [left, top, width, height] = partOn('macosx', picture(1680, 1050));
    expect([left, width]).toEqual([0, 1]);
    expect(height).toBeCloseTo(1.2);
    expect(top).toBeCloseTo(-0.1);
  });

  it('leaves bars beside an old desktop on a wide screen', () => {
    const [left, top, width, height] = partOn('sculpt', picture(1024, 768));
    expect([top, height]).toEqual([0, 1]);
    expect(width).toBeCloseTo(4 / 3);
    expect(left).toBeCloseTo(-1 / 6);
  });

  it('knows a video by the size of its picture, not of its element', () => {
    const video = new Texture({ width: 0, height: 0, videoWidth: 1024, videoHeight: 768 } as HTMLVideoElement);
    expect(sizeOf(video)).toEqual([1024, 768]);
  });

  it('spreads every other picture over the whole glass', () => {
    expect(partOn('freedos', picture(720, 400))).toEqual([0, 0, 1, 1]);
    expect(partOn('macosx', picture(1024, 768))).toEqual([0, 0, 1, 1]);
    expect(partOn('macosx', null)).toEqual([0, 0, 1, 1]);
  });
});
