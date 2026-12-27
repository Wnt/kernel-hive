import { describe, expect, it } from 'vitest';
import { inLine } from './turns';

const busy = (ms: number) => { const from = performance.now(); while (performance.now() - from < ms); };

describe('work between the frames', () => {
  it('is shared by all who have some, a little at a time', async () => {
    const did: string[] = [];
    let rests = 0;
    const clock = setInterval(() => { rests += 1; }, 1);
    const work = async (name: string) => { for (let i = 0; i < 4; i += 1) await inLine(() => { did.push(name); busy(3); }); };
    await Promise.all([work('a'), work('b')]);
    clearInterval(clock);
    expect(did.slice(0, 4)).toEqual(['a', 'b', 'a', 'b']);
    expect(rests).toBeGreaterThan(3);
  });

  it('does few heavy steps in a turn, and lets the page go on in between', async () => {
    const at: number[] = [];
    await Promise.all([1, 2, 3, 4].map(() => inLine(() => { at.push(performance.now()); }, true)));
    expect(at[3] - at[2]).toBeGreaterThan(8);
  });

  it('does first what a visitor waits for', async () => {
    const did: string[] = [];
    await Promise.all([
      ...[1, 2, 3].map(() => inLine(() => { did.push('ahead'); }, true)),
      ...[1, 2, 3].map(() => inLine(() => { did.push('asked'); }, true, true)),
    ]);
    expect(did).toEqual(['asked', 'asked', 'asked', 'ahead', 'ahead', 'ahead']);
  });

  it('goes on after a step that failed', async () => {
    await expect(inLine(() => { throw new Error('no'); })).rejects.toThrow('no');
    await expect(inLine(() => {})).resolves.toBeUndefined();
  });
});
