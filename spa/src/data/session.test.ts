import { describe, expect, it, vi } from 'vitest';
import { loadSession, watchGuestAccess } from './session';
import { walkinShape } from '../walkin/route';

// The regression this file exists for: a signed-up walk-in browsing the ROOT
// url got a page that loaded and then sat on "Loading the collection…" for
// ever. The gate allows them `/` but refuses `/gallery-manifest.json`, and the
// app chose which half to boot from the PATH, so `/` booted the gallery and its
// first fetch was refused. The role is the question; these tests pin that it is
// the one being asked.

function jsonResponse(body: unknown, ok = true): typeof fetch {
  return (async () => ({
    ok,
    json: async () => body,
  })) as unknown as typeof fetch;
}

describe('loadSession', () => {
  it('reads the role off /auth/state', async () => {
    const session = await loadSession(jsonResponse({ authenticated: true, user: { id: 'w1', name: 'bold-turing', role: 'walkin' } }));
    expect(session).toEqual({ role: 'walkin', name: 'bold-turing', id: 'w1' });
  });

  it('knows the machines this visitor cannot use, and reads nothing else into them', async () => {
    const closed = async (closedMachines: unknown) => (await loadSession(jsonResponse({ collection: { open: true }, closedMachines }))).closed;
    expect(await closed({ win11: 'invited', irix: 'nobody', lisa: 'x' })).toEqual({ win11: 'invited', irix: 'nobody' });
    for (const none of [undefined, {}, null, 'win11', { lisa: 1 }]) expect(await closed(none)).toBeUndefined();
  });

  it('carries the invited roles through unchanged', async () => {
    for (const role of ['admin', 'viewer'] as const) {
      const session = await loadSession(jsonResponse({ authenticated: true, user: { name: 'someone', role } }));
      expect(session.role).toBe(role);
    }
  });

  it('is anon when the listener does not gate — a LAN or staging load', async () => {
    // No /auth plane at all: the request 404s. The gallery must still render,
    // exactly as it does for every lab script and the Playwright suite.
    expect((await loadSession(jsonResponse({}, false))).role).toBe('anon');
    const boom = (async () => { throw new Error('no network'); }) as unknown as typeof fetch;
    expect((await loadSession(boom)).role).toBe('anon');
  });

  it('is anon for an unauthenticated answer, and for a role it does not know', async () => {
    expect((await loadSession(jsonResponse({ authenticated: false }))).role).toBe('anon');
    expect((await loadSession(jsonResponse({ authenticated: true, user: { role: 'root' } }))).role).toBe('anon');
    expect((await loadSession(jsonResponse(null))).role).toBe('anon');
  });
});

describe('a collection that needs no account', () => {
  const open = { collection: { open: true } };

  it('makes a guest of everybody without an invited account', async () => {
    const guest = { role: 'guest', name: '', id: '' };
    expect(await loadSession(jsonResponse({ authenticated: false, ...open }))).toEqual(guest);
    expect(await loadSession(jsonResponse({ authenticated: true, user: { id: 'w1', name: 'bold-turing', role: 'walkin' }, ...open }))).toEqual(guest);
  });

  it('leaves the invited roles alone, and is off unless the server says so', async () => {
    expect((await loadSession(jsonResponse({ authenticated: true, user: { id: 'a', name: 'x', role: 'admin' }, ...open }))).role).toBe('admin');
    for (const collection of [undefined, {}, { open: false }, { open: 'true' }]) {
      expect((await loadSession(jsonResponse({ authenticated: false, collection }))).role).toBe('anon');
    }
  });

  it('gives a guest the gallery lineup at a walk-in address too', () => {
    expect(walkinShape('guest', '/walkin/os2warp')).toBe(false);
  });

  it('tells an open tab once when an account is needed again, and only on a clear answer', async () => {
    vi.useFakeTimers();
    vi.spyOn(Math, 'random').mockReturnValue(0.5);
    try {
      const answers = [
        jsonResponse({ authenticated: false, ...open }),
        jsonResponse({}, false),
        jsonResponse('<html>'),
        (async () => { throw new Error('no network'); }) as unknown as typeof fetch,
        jsonResponse({ authenticated: false, collection: { open: false } }),
      ];
      const closed = vi.fn();
      const seen: number[] = [];
      watchGuestAccess(closed, ((...args: Parameters<typeof fetch>) => answers.shift()!(...args)) as typeof fetch);
      for (let i = 0; i < 6; i += 1) {
        await vi.advanceTimersByTimeAsync(60_000);
        seen.push(closed.mock.calls.length);
      }
      expect(seen).toEqual([0, 0, 0, 0, 1, 1]);
    } finally {
      vi.useRealTimers();
      vi.restoreAllMocks();
    }
  });
});

describe('walkinShape', () => {
  it('is true for a walk-in ACCOUNT on the root url — the bug this fixes', () => {
    expect(walkinShape('walkin', '/')).toBe(true);
    expect(walkinShape('walkin', '/index.html')).toBe(true);
  });

  it('is true for the signed-out stranger standing at the signup door', () => {
    // They have no role yet, and the gallery's gated fetches must not fire
    // behind the page that hands them an account.
    expect(walkinShape('anon', '/walkin')).toBe(true);
    expect(walkinShape('anon', '/walkin/exhibits')).toBe(true);
  });

  it('leaves the invited plane alone', () => {
    expect(walkinShape('admin', '/')).toBe(false);
    expect(walkinShape('viewer', '/')).toBe(false);
    expect(walkinShape('anon', '/')).toBe(false);
    expect(walkinShape('viewer', '/fleet')).toBe(false);
  });

  it('honours a staged bundle base', () => {
    expect(walkinShape('anon', '/staging/slot/walkin', '/staging/slot/')).toBe(true);
    expect(walkinShape('anon', '/staging/slot/', '/staging/slot/')).toBe(false);
  });
});
