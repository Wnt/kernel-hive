// When the page may leave WebTransport for WebRTC, and that it cannot swing.
import { describe, it, expect } from 'vitest';
import { INPUT_LOST, NO_ANSWER, NO_DECODE } from './streamClient/closeReason';
import { TransportRoute, type Loss } from './transportRoute';

const drop: Loss = { why: 'closed: WebTransportError', restore: false, visible: true, online: true };

/** A page that has had a session. */
const opened = () => { const route = new TransportRoute(); route.opened(); return route; };

describe('a page that never had a session', () => {
  const refused = { ...drop, why: 'not opened: WebTransportError: Opening handshake failed.' };
  it('moves after two attempts that would not open', () => {
    const route = new TransportRoute();
    expect(route.lost(refused, 0)).toBe(false);
    expect(route.lost(refused, 600)).toBe(true);
  });
  it('moves at once when nothing answers', () => {
    expect(new TransportRoute().lost({ ...drop, why: NO_ANSWER }, 0)).toBe(true);
  });
  it('stays when it was the signal that failed, or once a session opened', () => {
    const route = new TransportRoute();
    for (let i = 0; i < 4; i += 1) expect(route.lost({ ...drop, why: 'connect: Error: signal 503' }, i)).toBe(false);
    route.lost(refused, 5);
    route.opened();
    expect(route.untried).toBe(false);
    for (const why of [refused.why, NO_ANSWER, refused.why]) expect(route.lost({ ...drop, why }, 6)).toBe(false);
    expect(route.lost(drop, 7)).toBe(false); // the refusal before does not make this the second
  });
});

describe('TransportRoute', () => {
  it('moves on the second drop within a minute', () => {
    const route = opened();
    expect(route.lost(drop, 0)).toBe(false);
    expect(route.moved).toBe(false);
    expect(route.lost(drop, 59_000)).toBe(true);
    expect(route.moved).toBe(true);
  });
  it('moves at once when keys and clicks do not arrive', () => {
    const route = opened();
    expect(route.canMove).toBe(true);
    expect(route.lost({ ...drop, why: INPUT_LOST }, 0)).toBe(true);
    expect(route.canMove).toBe(false);
  });
  it('moves at once and for good when the decoder refuses the video', () => {
    const route = opened();
    expect(route.lost({ ...drop, why: `${NO_DECODE} (NotSupportedError)` }, 0)).toBe(true);
    expect(route.fallbackFailed()).toBe(false);
    expect([route.moved, route.canMove]).toEqual([true, false]);
  });
  it('forgets a drop after a minute', () => {
    const route = opened();
    for (let i = 0; i < 5; i += 1) expect(route.lost(drop, i * 60_000)).toBe(false);
  });
  it("does not count what a machine's own restart gives after its one drop", () => {
    const route = opened();
    route.lost(drop, 0);
    for (const why of ['not opened: WebTransportError: Opening handshake failed.', 'connect: Error: signal 503',
      'session closed', 'no keyframe within budget', 'ping-timeout', 'stream-stalled']) {
      expect(route.lost({ ...drop, why }, 1000)).toBe(false);
    }
  });
  it('does not count a restore, a hidden page or a device offline', () => {
    const route = opened();
    route.lost(drop, 0);
    expect(route.lost({ ...drop, restore: true }, 1)).toBe(false);
    expect(route.lost({ ...drop, visible: false }, 2)).toBe(false);
    expect(route.lost({ ...drop, online: false }, 3)).toBe(false);
    expect(route.moved).toBe(false);
  });
  it('goes back once, for good', () => {
    const route = opened();
    route.lost(drop, 0); route.lost(drop, 1);
    expect(route.fallbackFailed()).toBe(true);
    expect(route.moved).toBe(false);
    expect(route.fallbackFailed()).toBe(false);
    for (let i = 2; i < 20; i += 1) expect(route.lost(drop, i)).toBe(false);
  });
  it('a fallback nobody moved to cannot send the page anywhere', () => {
    const route = opened();
    expect(route.fallbackFailed()).toBe(false);
    route.lost(drop, 0);
    expect(route.lost(drop, 1)).toBe(true);
  });
});
