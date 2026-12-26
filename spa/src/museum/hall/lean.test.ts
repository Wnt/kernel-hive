import { describe, expect, it } from 'vitest';
import { CanvasTexture } from 'three';
import { fitted, onceDrawn, pictured, roomsToLeave } from './lean';

describe('what a phone keeps of the hall', () => {
  it('makes a picture fit and keeps its shape', () => {
    expect(fitted(4096, 3136, 2048)).toEqual([2048, 1568]);
    expect(fitted(512, 256, 2048)).toEqual([512, 256]);
    expect(fitted(4096, 1, 1024)).toEqual([1024, 1]);
  });

  it('tells pictures from maps of the surface', () => {
    expect(pictured([
      { pbrMetallicRoughness: { baseColorTexture: { index: 0 } } },
      { pbrMetallicRoughness: {} },
      { emissiveTexture: { index: 3 } },
      {},
    ])).toEqual(new Set([0, 3]));
  });

  const rooms = (needed: number[]) => [0, 30, 4, 12, 7].map((far, part) => ({ part, far, needed: needed.includes(part) }));

  it('lets go of the farthest rooms, never of the entrance hall', () => {
    expect(roomsToLeave(rooms([]), 2).sort()).toEqual([1, 3]);
  });

  it('keeps the room one is in or on the way to, however far', () => {
    expect(roomsToLeave(rooms([1]), 2).sort()).toEqual([3, 4]);
    expect(roomsToLeave(rooms([1, 3, 4]), 2)).toEqual([2]);
  });
});

describe('a picture that is drawn once', () => {
  it('leaves no canvas behind on an iPhone, and stays whole elsewhere', () => {
    const canvas = () => ({ width: 640, height: 1400 }) as HTMLCanvasElement;
    const [here, there] = [onceDrawn(new CanvasTexture(canvas()), true), onceDrawn(new CanvasTexture(canvas()), false)];
    here.onUpdate?.(here);
    expect(here.image).toEqual({ width: 0, height: 0 });
    expect(there.onUpdate).toBeNull();
  });
});
