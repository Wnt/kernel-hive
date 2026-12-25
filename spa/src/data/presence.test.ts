import { afterEach, describe, expect, it, vi } from 'vitest';
import { cameBy, cameFrom, hallOpened, reportPresence } from './presence';

afterEach(() => { vi.unstubAllGlobals(); vi.useRealTimers(); });

describe('presence', () => {
  it('names the site and nothing else of the address', () => {
    expect(cameFrom('https://www.youtube.com/watch?v=secret', '')).toBe('www.youtube.com');
    expect(cameFrom('https://t.co/x', '?utm_source=newsletter')).toBe('newsletter');
    expect(cameFrom('', '')).toBe('');
  });

  it('knows the front page by its other addresses', () => {
    expect(['/begin', '/Begin/', '/', '/os/win95', '/a.b', '/signal/x.json'].map(cameBy)).toEqual(['begin', 'begin', '', '', '', '']);
  });

  it('says once by which address one came, and at once when the hall opens', async () => {
    const sent: Array<Record<string, unknown>> = [];
    vi.stubGlobal('document', { visibilityState: 'visible', referrer: '', addEventListener: () => {}, removeEventListener: () => {} });
    vi.stubGlobal('window', { location: { search: '', pathname: '/begin' }, setInterval, clearInterval });
    vi.stubGlobal('fetch', (_: string, init: { body: string }) => { sent.push(JSON.parse(init.body)); return Promise.resolve({}); });
    const stop = reportPresence();
    await Promise.resolve();
    hallOpened();
    hallOpened();
    await Promise.resolve();
    stop();
    expect(sent.map(({ via, hall }) => [via, hall])).toEqual([['begin', false], ['', true]]);
  });

  it('beats while the page is looked at, and names the site once', async () => {
    vi.useFakeTimers();
    const sent: Array<Record<string, string>> = [];
    let look = () => {};
    const page = {
      visibilityState: 'visible', referrer: 'https://youtube.com/x',
      addEventListener: (_: string, run: () => void) => { look = run; }, removeEventListener: () => {},
    };
    vi.stubGlobal('document', page);
    vi.stubGlobal('window', { location: { search: '', pathname: '/' }, setInterval, clearInterval });
    vi.stubGlobal('fetch', (_: string, init: { body: string }) => { sent.push(JSON.parse(init.body)); return Promise.resolve({}); });
    const stop = reportPresence();
    await vi.advanceTimersByTimeAsync(60_000);
    expect(sent.map((s) => s.from)).toEqual(['youtube.com', '']);
    page.visibilityState = 'hidden';
    await vi.advanceTimersByTimeAsync(120_000);
    expect(sent).toHaveLength(2);
    page.visibilityState = 'visible';
    look();
    look();
    expect(sent).toHaveLength(3);
    stop();
    await vi.advanceTimersByTimeAsync(120_000);
    expect(sent).toHaveLength(3);
  });
});
