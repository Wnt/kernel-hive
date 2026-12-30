import { afterEach, describe, expect, it, vi } from 'vitest';
import { freshCopy } from './api';

const json = (status: number, body: unknown) =>
  new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });

function server(answers: Record<string, () => Response>) {
  const asked: string[] = [];
  vi.stubGlobal('fetch', vi.fn(async (path: string, init?: RequestInit) => {
    asked.push(`${path} ${String(init?.body)}`);
    return answers[path]();
  }));
  return asked;
}

afterEach(() => { vi.unstubAllGlobals(); });

describe('a fresh copy', () => {
  it('is one reset for an account', async () => {
    const asked = server({ '/walkin/reset': () => json(200, { clone: 'walkin-rhapsody-2' }) });
    expect(await freshCopy('rhapsody', 'walkin-rhapsody-1')).toMatchObject({ clone: 'walkin-rhapsody-2' });
    expect(asked).toHaveLength(1);
  });

  it('is a release and a new claim for a visitor without one', async () => {
    const asked = server({
      '/walkin/reset': () => json(401, { error: 'sign in first' }),
      '/walkin/release': () => json(200, {}),
      '/walkin/claim': () => json(200, { clone: 'walkin-rhapsody-2' }),
    });
    expect(await freshCopy('rhapsody', 'walkin-rhapsody-1')).toMatchObject({ clone: 'walkin-rhapsody-2' });
    expect(asked.slice(1)).toEqual([
      '/walkin/release {"clone":"walkin-rhapsody-1"}',
      '/walkin/claim {"os":"rhapsody"}',
    ]);
  });

  it('passes any other failure on and gives nothing back', async () => {
    const asked = server({ '/walkin/reset': () => json(500, { error: 'something went wrong here' }) });
    await expect(freshCopy('rhapsody', 'walkin-rhapsody-1')).rejects.toThrow('something went wrong');
    expect(asked).toHaveLength(1);
  });
});
