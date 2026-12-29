import { createElement } from 'react';
import { act, create, type ReactTestRenderer } from 'react-test-renderer';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { SessionProvider } from '../data/SessionContext';
import type { Session } from '../data/session';
import { useTurn, type Turn } from './useTurn';

let turn: Turn;
let page: ReactTestRenderer;
let sent: Array<Record<string, string | boolean>>;
let answers: Array<() => Promise<unknown>>;
const say = (doc: unknown, status = 200) => () => Promise.resolve({ ok: status === 200, status, json: () => Promise.resolve(doc) });

function Probe({ signal }: { signal: string }) {
  turn = useTurn(signal, true);
  return null;
}
async function open(role: Session['role'], signal = '/signal/lisa.json') {
  await act(async () => {
    page = create(createElement(SessionProvider, { value: { role, name: '', id: '' } }, createElement(Probe, { signal })));
  });
}
const pass = (ms: number) => act(async () => { await vi.advanceTimersByTimeAsync(ms); });

beforeEach(() => {
  vi.useFakeTimers();
  sent = [];
  answers = [];
  const target = { addEventListener: () => {}, removeEventListener: () => {}, setTimeout, clearTimeout };
  vi.stubGlobal('window', target);
  vi.stubGlobal('document', { ...target, visibilityState: 'visible' });
  vi.stubGlobal('navigator', { sendBeacon: () => { sent.push({ do: 'leave' }); return true; } });
  vi.stubGlobal('fetch', (_: string, init: { body: string }) => {
    sent.push(JSON.parse(init.body));
    return (answers.shift() ?? say({ state: 'free' }))();
  });
});
afterEach(() => {
  act(() => page.unmount());
  vi.unstubAllGlobals();
  vi.useRealTimers();
});

describe('useTurn', () => {
  it('waits for the turn, starts it on a press, and is out when it ends', async () => {
    answers = [
      say({ state: 'waiting', place: 1, waiting: 1, atMostSeconds: 60 }), say({ state: 'ready', secondsLeft: 60 }),
      say({ state: 'playing', secondsLeft: 4, waiting: 0 }), say({ state: 'over', reason: 'ended', waiting: 0, inUse: false }),
    ];
    await open('guest');
    expect(turn.blocked).toBe(true);
    await pass(15000);
    expect(turn.now.state).toBe('ready');
    await act(async () => { turn.join(); });
    expect(sent[sent.length - 1]).toEqual({ station: 'lisa', do: 'join', hidden: false, picture: false });
    expect(turn.blocked).toBe(false);
    await pass(5000);
    expect(turn.now.state).toBe('over');
    expect(turn.blocked).toBe(true);
  });

  it('says once and at once that the picture came', async () => {
    await open('guest');
    expect(sent.map((s) => s.picture)).toEqual([false]);
    await act(async () => { turn.pictured(); turn.pictured(); });
    await pass(15000);
    expect(sent.map((s) => s.picture)).toEqual([false, true, true]);
  });

  it('holds on to the last answer while the connection is away', async () => {
    answers = [say({ state: 'resting' }), () => Promise.reject(new Error('away')), say({}, 502)];
    await open('viewer');
    await pass(15000);
    await pass(15000);
    expect(sent).toHaveLength(3);
    expect(turn.now.state).toBe('resting');
    await pass(15000);
    expect(turn.blocked).toBe(false);
  });

  it('asks nothing on the home network, or at one’s own copy', async () => {
    await open('anon');
    await act(async () => page.unmount());
    await open('guest', '/walkin/signal/abc.json');
    expect(sent).toEqual([]);
    expect(turn.blocked).toBe(false);
  });

  it('says goodbye', async () => {
    await open('guest');
    await act(async () => page.unmount());
    expect(sent[sent.length - 1]).toEqual({ do: 'leave' });
  });
});
