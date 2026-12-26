import { afterEach, describe, expect, it, vi } from 'vitest';
import { ask, forgetAhead, onArriving, take } from './ahead';

const answer = (text: string, type = 'application/octet-stream') => new Response(text, {
  headers: { 'content-type': type, 'content-length': String(text.length) },
});

describe('files asked for ahead', () => {
  afterEach(() => { forgetAhead(); onArriving(null); vi.unstubAllGlobals(); });

  it('are fetched once, and taken once', async () => {
    const fetched = vi.fn().mockImplementation(() => Promise.resolve(answer('walls')));
    vi.stubGlobal('fetch', fetched);
    const seen = await ask('/a');
    expect(await seen.text()).toBe('walls');
    expect(await ask('/a')).toBe(seen);
    expect(await take('/a')).toBe(seen);
    expect(take('/a')).toBeNull();
    expect(fetched).toHaveBeenCalledOnce();
  });

  it('leave the way free for another try when they fail', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(answer('<!doctype html>', 'text/html')));
    await expect(ask('/b')).rejects.toThrow('/b');
    expect(take('/b')).toBeNull();
  });

  it('stop coming when nobody needs them, but not once taken', () => {
    const signals: AbortSignal[] = [];
    vi.stubGlobal('fetch', (_: string, { signal }: { signal: AbortSignal }) => {
      signals.push(signal);
      return new Promise(() => {});
    });
    void ask('/c');
    void ask('/d');
    void take('/d');
    forgetAhead();
    expect(signals.map(({ aborted }) => aborted)).toEqual([true, false]);
  });

  it('say how far they have come', async () => {
    vi.stubGlobal('fetch', vi.fn().mockResolvedValue(answer('x'.repeat(100))));
    const heard = vi.fn();
    onArriving(heard);
    await ask('/e');
    const share = heard.mock.lastCall![0] as number;
    expect(share).toBeGreaterThan(0);
    expect(share).toBeLessThan(0.01); // one small file is not all there is
  });
});
