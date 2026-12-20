import { describe, expect, it, vi } from 'vitest';
import { fetchActivity } from './activity';
import { DEFAULT_PREFS, loadPrefs } from './soundStore';

const store = (v: string | null) => ({ getItem: () => v });

describe('sound prefs', () => {
  it('defaults to on, and keeps a valid choice', () => {
    expect(loadPrefs(null)).toEqual(DEFAULT_PREFS);
    expect(DEFAULT_PREFS.on).toBe(true);
    expect(loadPrefs(store('{"on":false,"volume":0.3}'))).toEqual({ on: false, volume: 0.3 });
    expect(loadPrefs(store('{"on":"yes","volume":7}'))).toEqual(DEFAULT_PREFS);
    expect(loadPrefs(store('not json'))).toEqual(DEFAULT_PREFS);
  });
});

describe('fetchActivity', () => {
  it('asks for the cursor first, then for what came after it', async () => {
    const answer = { seq: 3, now: 10, events: [{ seq: 3, t: 9.5, kind: 'pick' }, { seq: 4, kind: 'bad' }] };
    const f = vi.fn(async (_url: string) => new Response(JSON.stringify(answer)));
    const a = await fetchActivity('/mfp/hpm477', null, f as unknown as typeof fetch);
    expect(f.mock.calls[0][0]).toBe('/mfp/hpm477/api/activity');
    expect(a?.events.map((e) => e.seq)).toEqual([3]);
    await fetchActivity('/mfp/hpm477', 3, f as unknown as typeof fetch);
    expect(f.mock.calls[1][0]).toBe('/mfp/hpm477/api/activity?since=3');
  });

  it('a refusal or a body of another shape is no answer', async () => {
    const no = vi.fn(async () => new Response('{}', { status: 429 }));
    expect(await fetchActivity('/b', 1, no as unknown as typeof fetch)).toBeNull();
    const odd = vi.fn(async () => new Response('{"seq":"x"}'));
    expect(await fetchActivity('/b', 1, odd as unknown as typeof fetch)).toBeNull();
  });
});
