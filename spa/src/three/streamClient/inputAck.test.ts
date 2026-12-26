// When a page may conclude that its keys and clicks do not arrive.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import type { StreamClient } from '../streamClient';

vi.mock('../clientDebug', () => ({ logClientEvent: () => {} }));
const ALL = 0b1110;
let ack: typeof import('./inputAck');
let route: typeof import('../transportRoute');
let page: { visibilityState: string };

const stand = () => ({
  wt: {}, disposed: false, transportDown: false, inputWriters: new Map([[1, 0], [2, 0], [3, 0]]),
  dropStaleSession: vi.fn(),
});
const as = (client: ReturnType<typeof stand>) => client as unknown as StreamClient;

beforeEach(async () => {
  vi.useFakeTimers();
  vi.resetModules();
  vi.stubGlobal('window', { setTimeout, clearTimeout });
  page = { visibilityState: 'visible' };
  vi.stubGlobal('document', page);
  ack = await import('./inputAck');
  route = await import('../transportRoute');
});
afterEach(() => { vi.unstubAllGlobals(); vi.useRealTimers(); });

describe('inputAck', () => {
  it('never judges a daemon that does not acknowledge', () => {
    const client = stand();
    ack.inputOpened(as(client));
    vi.advanceTimersByTime(60_000);
    expect(client.dropStaleSession).not.toHaveBeenCalled();
    expect(ack.inputContext(as(client))).toBe('inputOpened=3 inputAcked=-');
  });
  it('drops the session when nothing arrives, once', () => {
    const client = stand();
    ack.inputAcked(as(client), 0);
    ack.inputOpened(as(client));
    vi.advanceTimersByTime(ack.INPUT_ACK_MS - 1);
    expect(client.dropStaleSession).not.toHaveBeenCalled();
    vi.advanceTimersByTime(60_000);
    expect(client.dropStaleSession).toHaveBeenCalledTimes(1);
  });
  it('is content when every stream arrives, in any order', () => {
    const client = stand();
    ack.inputOpened(as(client));
    for (const bits of [ALL, 0b0010, 0, 0b0110]) ack.inputAcked(as(client), bits);
    vi.advanceTimersByTime(60_000);
    expect(client.dropStaleSession).not.toHaveBeenCalled();
    expect(ack.inputContext(as(client))).toBe('inputOpened=3 inputAcked=3');
  });
  it('one missing stream is enough: the clicks may be the ones', () => {
    const client = stand();
    ack.inputOpened(as(client));
    ack.inputAcked(as(client), 0);
    ack.inputAcked(as(client), 0b1010);
    vi.advanceTimersByTime(ack.INPUT_ACK_MS);
    expect(client.dropStaleSession).toHaveBeenCalledTimes(1);
  });
  it('waits while the page is hidden, and leaves an ended or replaced session alone', () => {
    const [hidden, gone, replaced] = [stand(), stand(), stand()];
    page.visibilityState = 'hidden';
    for (const client of [hidden, gone, replaced]) { ack.inputOpened(as(client)); ack.inputAcked(as(client), 0); }
    vi.advanceTimersByTime(10_000);
    expect(hidden.dropStaleSession).not.toHaveBeenCalled();
    gone.disposed = true;
    replaced.wt = {};
    page.visibilityState = 'visible';
    vi.advanceTimersByTime(ack.INPUT_ACK_MS);
    expect(hidden.dropStaleSession).toHaveBeenCalledTimes(1);
    expect(gone.dropStaleSession).not.toHaveBeenCalled();
    expect(replaced.dropStaleSession).not.toHaveBeenCalled();
  });
  it('does not break a session that has no other path left', () => {
    const drop = { why: 'closed: x', restore: false, visible: true, online: true };
    route.transportRoute.opened(); route.transportRoute.lost(drop, 0); route.transportRoute.lost(drop, 1); route.transportRoute.fallbackFailed();
    const client = stand();
    ack.inputOpened(as(client));
    ack.inputAcked(as(client), 0);
    vi.advanceTimersByTime(60_000);
    expect(client.dropStaleSession).not.toHaveBeenCalled();
  });
});
