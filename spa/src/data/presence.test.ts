import { afterEach, describe, expect, it, vi } from 'vitest';
import { cameBy, cameFrom, did, hallOpened, reportPresence } from './presence';

afterEach(() => { vi.unstubAllGlobals(); vi.useRealTimers(); vi.restoreAllMocks(); });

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
    vi.stubGlobal('window', { location: { search: '', pathname: '/begin' }, setInterval, clearInterval, setTimeout, clearTimeout });
    vi.stubGlobal('fetch', (_: string, init: { body: string }) => { sent.push(JSON.parse(init.body)); return Promise.resolve({}); });
    const stop = reportPresence();
    await Promise.resolve();
    hallOpened();
    hallOpened();
    await Promise.resolve();
    stop();
    expect(sent.map(({ via, hall }) => [via, hall])).toEqual([['begin', false], ['', true]]);
  });

  it('names the address that sent the visitor on, once, and leaves the rest of the query', async () => {
    const sent: Array<Record<string, unknown>> = [];
    const bar: string[] = [];
    vi.stubGlobal('document', { visibilityState: 'visible', referrer: 'https://github.com/x', addEventListener: () => {}, removeEventListener: () => {} });
    vi.stubGlobal('window', {
      location: { search: '?exact=1&came=kernelhive.net', pathname: '/go', hash: '#x' },
      history: { state: null, replaceState: (_: unknown, __: string, to: string) => { bar.push(to); } },
      setInterval, clearInterval, setTimeout, clearTimeout,
    });
    vi.stubGlobal('fetch', (_: string, init: { body: string }) => { sent.push(JSON.parse(init.body)); return Promise.resolve({}); });
    const stop = reportPresence();
    await Promise.resolve();
    did('page', '/museum');
    stop();
    expect(sent.map(({ from, via, came }) => [from, via, came])).toEqual([['github.com', 'go', 'kernelhive.net']]);
    expect(bar).toEqual(['/go?exact=1#x']);
  });

  it('beats while the page is looked at, and names the site once', async () => {
    vi.useFakeTimers();
    vi.spyOn(Math, 'random').mockReturnValue(0.5);
    const sent: Array<Record<string, string>> = [];
    let look = () => {};
    const page = {
      visibilityState: 'visible', referrer: 'https://youtube.com/x',
      addEventListener: (_: string, run: () => void) => { look = run; }, removeEventListener: () => {},
    };
    vi.stubGlobal('document', page);
    vi.stubGlobal('window', { location: { search: '', pathname: '/' }, setInterval, clearInterval, setTimeout, clearTimeout });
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

  it('tells what was done in one message, adds up steps, and says it again if it got lost', async () => {
    vi.useFakeTimers();
    const sent: Array<{ did: unknown[] }> = [];
    let look = () => {};
    const page = { visibilityState: 'visible', referrer: '', addEventListener: (_: string, run: () => void) => { look = run; }, removeEventListener: () => {} };
    let reaches = true;
    vi.stubGlobal('document', page);
    vi.stubGlobal('window', { location: { search: '', pathname: '/' }, setInterval, clearInterval, setTimeout, clearTimeout });
    vi.stubGlobal('fetch', (_: string, init: { body: string }) => {
      sent.push(JSON.parse(init.body));
      return reaches ? Promise.resolve({}) : Promise.reject(new Error('offline'));
    });
    did('page', '/museum');
    const stop = reportPresence();
    did('metres', '', 5);
    await vi.advanceTimersByTimeAsync(5000);
    did('metres', '', 6);
    did('card', 'win95');
    reaches = false;
    await vi.advanceTimersByTimeAsync(10_000);
    reaches = true;
    page.visibilityState = 'hidden';
    look();
    await vi.advanceTimersByTimeAsync(0);
    stop();
    const told = [[15, 'metres', '', 11], [10, 'card', 'win95', 1]];
    expect(sent.map((one) => one.did)).toEqual([[[0, 'page', '/museum', 1]], told, told]);
  });
});
