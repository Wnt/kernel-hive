import { RepeatWrapping, Texture, type WebGLRenderer } from 'three';
import { describe, expect, it, vi } from 'vitest';
import { piecesOf, Uploads } from './upload';

describe('a picture sent in pieces', () => {
  it('is covered whole, each point once', () => {
    for (const [width, height] of [[2048, 2048], [4096, 6144], [3000, 700]]) {
      const pieces = piecesOf(width, height);
      expect(pieces.reduce((sum, [left, top, right, bottom]) => sum + (right - left) * (bottom - top), 0)).toBe(width * height);
      expect(pieces[pieces.length - 1].slice(2)).toEqual([width, height]);
      for (const [left, top, right, bottom] of pieces) expect(right > left && bottom > top).toBe(true);
    }
  });
});

describe('an image that several textures share', () => {
  class Bitmap { width = 2048; height = 1024; }
  vi.stubGlobal('ImageBitmap', Bitmap);
  const whole = piecesOf(2048, 1024).length;
  const card = () => {
    const known = new WeakMap<object, object>();
    const pieces = vi.fn();
    const initTexture = vi.fn();
    const gl = new Proxy({ texSubImage2D: pieces }, { get: (own, name) => (name in own ? own[name as keyof typeof own] : () => {}) });
    const renderer = {
      initTexture, getContext: () => gl, state: { activeTexture() {}, bindTexture() {}, pixelStorei() {} },
      properties: { get: (one: object) => known.get(one) ?? known.set(one, {}).get(one) },
    };
    return { pieces, initTexture, uploads: new Uploads(renderer as unknown as WebGLRenderer) };
  };
  const never = () => false;

  const picture = () => Object.assign(new Texture(new Bitmap() as unknown as ImageBitmap), { flipY: false });

  it('goes to the card once, however many there are', async () => {
    const { pieces, initTexture, uploads } = card();
    const first = picture();
    const others = [first.clone(), first.clone()];
    await Promise.all([first, ...others].map((one) => uploads.send(one, never)));
    expect(pieces).toHaveBeenCalledTimes(whole);
    for (const one of [first, ...others]) expect(initTexture).toHaveBeenCalledWith(one);
  });

  it('goes again for one that is drawn in another way', async () => {
    const { pieces, uploads } = card();
    const first = picture();
    const other = first.clone();
    other.wrapS = RepeatWrapping;
    await uploads.send(first, never);
    await uploads.send(other, never);
    expect(pieces).toHaveBeenCalledTimes(2 * whole);
  });

  it('goes whole for the next when the first was given up halfway', async () => {
    const { pieces, uploads } = card();
    const first = picture();
    const other = first.clone();
    const given = uploads.send(first, () => pieces.mock.calls.length > 0);
    await Promise.all([given, uploads.send(other, never)]);
    expect(pieces).toHaveBeenCalledTimes(1 + whole);
  });
});
