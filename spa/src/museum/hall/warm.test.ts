import { Group, PerspectiveCamera, Scene, type WebGLRenderer } from 'three';
import { describe, expect, it } from 'vitest';
import { warm } from './warm';

const renderer = (isReady: () => boolean) => ({
  getRenderTarget: () => null, setRenderTarget: () => {}, compile: () => new Set(), info: { programs: [{ isReady }] },
}) as unknown as WebGLRenderer;

describe('drawing a thing ahead of time', () => {
  it('ends when the hall is closed before the shaders are done', async () => {
    let closed = false;
    setTimeout(() => { closed = true; }, 30);
    await warm(new Group(), new Scene(), renderer(() => false), new PerspectiveCamera(), false, () => closed);
    expect(closed).toBe(true);
  });

  it('waits for the shaders', async () => {
    let asked = 0;
    await warm(new Group(), new Scene(), renderer(() => { asked += 1; return asked > 2; }), new PerspectiveCamera(), false, () => false);
    expect(asked).toBe(3);
  });
});
