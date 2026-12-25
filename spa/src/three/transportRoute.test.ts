// When the page may leave WebTransport for WebRTC, and that it cannot swing.
import { describe, it, expect } from 'vitest';
import { INPUT_LOST } from './streamClient/closeReason';
import { TransportRoute, type Loss } from './transportRoute';

const drop: Loss = { why: 'closed: WebTransportError', restore: false, visible: true, online: true };

describe('TransportRoute', () => {
  it('moves on the second drop within a minute', () => {
    const route = new TransportRoute();
    expect(route.lost(drop, 0)).toBe(false);
    expect(route.moved).toBe(false);
    expect(route.lost(drop, 59_000)).toBe(true);
    expect(route.moved).toBe(true);
  });
  it('moves at once when keys and clicks do not arrive', () => {
    const route = new TransportRoute();
    expect(route.canMove).toBe(true);
    expect(route.lost({ ...drop, why: INPUT_LOST }, 0)).toBe(true);
    expect(route.canMove).toBe(false);
  });
  it('forgets a drop after a minute', () => {
    const route = new TransportRoute();
    for (let i = 0; i < 5; i += 1) expect(route.lost(drop, i * 60_000)).toBe(false);
  });
  it("does not count what a machine's own restart gives after its one drop", () => {
    const route = new TransportRoute();
    route.lost(drop, 0);
    for (const why of ['connect: WebTransportError: Opening handshake failed.', 'connect: Error: signal 503',
      'session closed', 'no keyframe within budget', 'ping-timeout', 'stream-stalled']) {
      expect(route.lost({ ...drop, why }, 1000)).toBe(false);
    }
  });
  it('does not count a restore, a hidden page or a device offline', () => {
    const route = new TransportRoute();
    route.lost(drop, 0);
    expect(route.lost({ ...drop, restore: true }, 1)).toBe(false);
    expect(route.lost({ ...drop, visible: false }, 2)).toBe(false);
    expect(route.lost({ ...drop, online: false }, 3)).toBe(false);
    expect(route.moved).toBe(false);
  });
  it('goes back once, for good', () => {
    const route = new TransportRoute();
    route.lost(drop, 0); route.lost(drop, 1);
    expect(route.fallbackFailed()).toBe(true);
    expect(route.moved).toBe(false);
    expect(route.fallbackFailed()).toBe(false);
    for (let i = 2; i < 20; i += 1) expect(route.lost(drop, i)).toBe(false);
  });
  it('a fallback nobody moved to cannot send the page anywhere', () => {
    const route = new TransportRoute();
    expect(route.fallbackFailed()).toBe(false);
    route.lost(drop, 0);
    expect(route.lost(drop, 1)).toBe(true);
  });
});
