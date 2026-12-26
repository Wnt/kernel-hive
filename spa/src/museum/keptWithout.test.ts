import { afterEach, describe, expect, it, vi } from 'vitest';
import { keptWithout } from './keptWithout';

describe('a page the browser keeps', () => {
  const page = new EventTarget();
  vi.stubGlobal('window', page);
  afterEach(() => vi.clearAllMocks());
  const [letGo, anew] = [vi.fn(), vi.fn()];

  it('lets go of the hall once when it is left, and opens it anew on the way back', () => {
    const release = keptWithout(letGo, anew);
    page.dispatchEvent(new Event('pageshow')); // the first time the page is shown
    expect(anew).not.toHaveBeenCalled();
    page.dispatchEvent(new Event('pagehide'));
    page.dispatchEvent(new Event('pagehide'));
    expect(letGo).toHaveBeenCalledOnce();
    page.dispatchEvent(new Event('pageshow'));
    expect(anew).toHaveBeenCalledOnce();
    expect(release()).toBe(false);
  });

  it('leaves alone a hall that was closed before', () => {
    expect(keptWithout(letGo, anew)()).toBe(true);
    page.dispatchEvent(new Event('pagehide'));
    expect(letGo).not.toHaveBeenCalled();
  });
});
