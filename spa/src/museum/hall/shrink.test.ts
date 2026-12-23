import { afterEach, describe, expect, it, vi } from 'vitest';

const bitmap = (width: number) => ({ width, height: 1, close: vi.fn() }) as unknown as ImageBitmap;

/** A worker that starts, or not, and then does as `answer` says. */
function standIn(starts: boolean, made = true) {
  return class {
    onmessage: ((event: { data: unknown }) => void) | null = null;
    onerror: (() => void) | null = null;
    constructor() { setTimeout(() => { if (starts) this.onmessage?.({ data: 'ready' }); else this.onerror?.(); }); }
    postMessage({ id, bitmap: given, w }: { id: number; bitmap: ImageBitmap; w: number }) {
      setTimeout(() => this.onmessage?.({ data: { id, bitmap: made ? bitmap(w) : given, made } }));
    }
  };
}

describe('a smaller picture', () => {
  afterEach(() => { vi.unstubAllGlobals(); vi.resetModules(); });
  const onPage = vi.fn((_: unknown, { resizeWidth }: { resizeWidth: number }) => Promise.resolve(bitmap(resizeWidth)));

  it.each([
    ['is made by the worker', standIn(true), 0],
    ['is made on the page where no worker starts', standIn(false), 1],
    ['is made on the page when the worker cannot', standIn(true, false), 1],
    ['is made on the page where there are no workers', undefined, 1],
  ])('%s', async (_, worker, calls) => {
    onPage.mockClear();
    vi.stubGlobal('Worker', worker);
    vi.stubGlobal('createImageBitmap', onPage);
    const { resized } = await import('./lean');
    const [a, b] = await Promise.all([resized(bitmap(40), 10, 1), resized(bitmap(40), 20, 1)]);
    expect([a.width, b.width]).toEqual([10, 20]);
    expect(onPage).toHaveBeenCalledTimes(calls * 2);
  });
});
