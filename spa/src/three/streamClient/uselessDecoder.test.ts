// When a decoder that gives no picture ends the session, so that the page moves to WebRTC.
import { beforeEach, describe, expect, it, vi } from 'vitest';
import type { StreamClient } from '../streamClient';

vi.mock('../clientDebug', () => ({ logClientEvent: () => {}, isVerboseDebug: () => false }));
vi.mock('./analyticsEvents', () => ({ noteDecodeError: () => {}, noteFrameGap: () => {}, noteQualitySwitch: () => {} }));

const REFUSED = 'NotSupportedError: Operation is not supported';
let fail: (client: StreamClient, msg: string) => void;
let route: (typeof import('../transportRoute'))['transportRoute'];

beforeEach(async () => {
  vi.resetModules(); // the route is page-wide: every test gets its own page
  vi.spyOn(console, 'error').mockImplementation(() => {});
  route = (await import('../transportRoute')).transportRoute;
  const { noteDecodeFailureImpl } = await import('./videoDecode');
  fail = (client, msg) => noteDecodeFailureImpl.call(client, msg);
});

const make = (framesDecoded = 0, accel = 'no-preference') => {
  const dropped: string[] = [];
  const client = {
    decodeErrors: 0, consecutiveDecodeFails: 0, decoderFailed: false, lastDecodeErrorLogAt: 0,
    stats: { framesDecoded }, pickAccel: () => accel,
    dropStaleSession: (reason: string) => { dropped.push(reason); },
  } as unknown as StreamClient;
  return { client, dropped };
};

describe('a decoder that gives no picture', () => {
  it('ends the session at its first refusal, after the callback has returned', async () => {
    const { client, dropped } = make();
    fail(client, REFUSED);
    expect(dropped).toEqual([]);
    await Promise.resolve();
    expect(dropped).toEqual(['no-decode']);
  });

  it('gets a second try without the hardware preference', async () => {
    const { client, dropped } = make(0, 'prefer-hardware');
    fail(client, REFUSED);
    await Promise.resolve();
    expect(dropped).toEqual([]);
  });

  it('may fail twice on something else', async () => {
    const { client, dropped } = make();
    for (const count of [0, 0, 1]) {
      fail(client, 'EncodingError: bad frame');
      await Promise.resolve();
      expect(dropped).toHaveLength(count);
    }
  });

  it('stays once it has shown a frame, or when WebRTC has failed already', async () => {
    const seen = make(1);
    for (let i = 0; i < 4; i += 1) fail(seen.client, REFUSED);
    route.lost({ why: 'keys and clicks do not arrive', restore: false, visible: true, online: true });
    route.fallbackFailed();
    const stuck = make();
    for (let i = 0; i < 4; i += 1) fail(stuck.client, REFUSED);
    await Promise.resolve();
    expect([...seen.dropped, ...stuck.dropped]).toEqual([]);
  });
});
