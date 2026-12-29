import { afterEach, describe, expect, it, vi } from 'vitest';
import { renewPage } from './staleHall';

const remember = (kept = new Map<string, string>()) => vi.stubGlobal('sessionStorage', {
  getItem: (key: string) => kept.get(key) ?? null,
  setItem: (key: string, value: string) => { kept.set(key, value); },
});

describe('a page whose hall is gone', () => {
  afterEach(() => vi.unstubAllGlobals());

  it('is loaded anew once, not for ever', () => {
    remember();
    const reload = vi.fn();
    expect(renewPage(reload)).toBe(true);
    expect(renewPage(reload)).toBe(false);
    expect(reload).toHaveBeenCalledOnce();
  });

  it('stays when the tab cannot remember that it was', () => {
    vi.stubGlobal('sessionStorage', { getItem: () => { throw new Error('blocked'); } });
    const reload = vi.fn();
    expect(renewPage(reload)).toBe(false);
    expect(reload).not.toHaveBeenCalled();
  });
});
