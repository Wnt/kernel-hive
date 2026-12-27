import { afterEach, beforeEach, expect, it, vi } from 'vitest';
import { onMinute } from './minute';

beforeEach(() => { vi.useFakeTimers(); });
afterEach(() => { vi.useRealTimers(); vi.restoreAllMocks(); });

it('asks everything at one moment, whenever each of them started', async () => {
  const at: Array<[string, number]> = [];
  const start = Date.now();
  const ends = [onMinute(() => at.push(['a', Date.now() - start]))];
  await vi.advanceTimersByTimeAsync(20_000);
  ends.push(onMinute(() => at.push(['b', Date.now() - start])));
  await vi.advanceTimersByTimeAsync(120_000);
  expect(at.length).toBeGreaterThanOrEqual(4);
  for (let i = 0; i < at.length; i += 2) {
    expect([at[i][0], at[i + 1][0]]).toEqual(['a', 'b']);
    expect(at[i][1]).toBe(at[i + 1][1]);
  }
  ends.forEach((end) => end());
  expect(vi.getTimerCount()).toBe(0);
});

it('leaves out one that ended, and starts again after the last', async () => {
  vi.spyOn(Math, 'random').mockReturnValue(0.5);
  const kept = vi.fn();
  const ended = vi.fn();
  const end = onMinute(kept);
  onMinute(ended)();
  await vi.advanceTimersByTimeAsync(60_000);
  expect([kept.mock.calls.length, ended.mock.calls.length]).toEqual([1, 0]);
  end();
  const endAgain = onMinute(ended);
  await vi.advanceTimersByTimeAsync(60_000);
  expect([kept.mock.calls.length, ended.mock.calls.length]).toEqual([1, 1]);
  endAgain();
});
