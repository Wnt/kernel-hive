import { describe, expect, it, vi } from 'vitest';
import page from '../../index.html?raw';

/** The page's own error reporter, run without a page. */
function reporter() {
  const script = [...page.matchAll(/<script>([\s\S]*?)<\/script>/g)].map(([, text]) => text)
    .find((text) => text.includes('__kernelHiveReportError'))!;
  const heard: Record<string, (event: unknown) => void> = {};
  const fetch = vi.fn((_: string, __: { body: string }) => Promise.resolve());
  const window = { addEventListener: (name: string, listener: (event: unknown) => void) => { heard[name] = listener; } };
  new Function('window', 'fetch', 'location', 'navigator', script)(window, fetch, { href: 'https://museum/' }, { userAgent: 'test' });
  return { fail: heard.error, sent: () => fetch.mock.calls.map(([, { body }]) => JSON.parse(body)) };
}

describe('the error reporter in index.html', () => {
  it('names the file that did not load, without its query', () => {
    const { fail, sent } = reporter();
    fail({ target: { tagName: 'IMG', currentSrc: 'https://museum/posters/a.webp?ticket=secret#x' } });
    fail({ target: { tagName: 'LINK', href: 'https://museum/assets/b.css' } });
    fail({ target: { tagName: 'IMG', currentSrc: 'data:image/png;base64,AAAA' } });
    expect(sent().map(({ message, source }) => [message, source])).toEqual([
      ['Did not load: img', 'https://museum/posters/a.webp'],
      ['Did not load: link', 'https://museum/assets/b.css'],
      ['Did not load: img', 'data:'],
    ]);
  });

  it('tells of an exception as before', () => {
    const { fail, sent } = reporter();
    fail({ target: {}, message: 'broke', filename: 'https://museum/a.js', lineno: 3, colno: 4, error: { stack: 'at a' } });
    expect(sent()).toMatchObject([{ message: 'broke', source: 'https://museum/a.js', lineno: 3, colno: 4, stack: 'at a' }]);
  });
});
