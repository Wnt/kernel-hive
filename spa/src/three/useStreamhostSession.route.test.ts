// The live session changing path: both clients are stand-ins, the hook is real.
import { createElement } from 'react';
import { act, create, type ReactTestRenderer } from 'react-test-renderer';
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { NO_DECODE } from './streamClient/closeReason';

interface Primary { onState(up: boolean, why: string): void; onVideoFrame(frame: unknown): void; gone: boolean }
interface Fallback { onState(state: string, error: string, snap: unknown): void; onTrack(stream: unknown): void; gone: boolean }
const made = vi.hoisted(() => ({ primary: [] as unknown[], fallback: [] as unknown[], configured: true, taken: false, log: [] as string[] }));
const primary = made.primary as Primary[];
const fallback = made.fallback as Fallback[];

vi.mock('./streamClient', () => ({
  StreamClient: class {
    gone = false;
    constructor(cb: object) { Object.assign(this, cb); made.primary.push(this); }
    connect() { return Promise.resolve(); }
    dispose() { this.gone = true; }
    markWarm() {}
    getMetrics() { return {}; }
    getBannerState() { return 'ok'; }
    getDecoderUnsupportedReason() { return null; }
  },
}));
vi.mock('./webRtcFallbackClient', () => ({
  WebRtcFallbackClient: class {
    gone = false;
    constructor(cb: object) { Object.assign(this, cb); made.fallback.push(this); }
    connect() { return made.taken ? Promise.reject(new Error('signal 423')) : Promise.resolve(made.configured); }
    dispose() { this.gone = true; }
    getSnapshot() { return {}; }
  },
}));
vi.mock('./clientDebug', () => ({
  setDebugTile: () => 0, clearDebugTile: () => {}, flushNow: () => {},
  logClientEvent: (kind: string, text: string) => { made.log.push(`${kind} ${text}`); },
}));
vi.mock('./streamClient/sessionResume', () => ({ attachSessionResume: () => () => {} }));
vi.mock('./sessionTelemetry', () => ({ sessionTelemetry: () => new Proxy({}, { get: () => () => {} }) }));

type Session = ReturnType<typeof import('./useStreamhostSession')['useStreamhostSession']>;
let session: Session;
let page: ReactTestRenderer;
const last = <T,>(list: T[]) => list[list.length - 1];
const pass = (ms: number) => act(async () => { await vi.advanceTimersByTimeAsync(ms); });
const switches = () => made.log.filter((line) => line.startsWith('transport-switch'));

const paint = () => act(async () => {
  (await import('./transportRoute')).transportRoute.opened(); // the real client does it
  last(primary).onState(true, '-');
  last(primary).onVideoFrame({ displayWidth: 640, displayHeight: 480, close() {} });
});
/** An open session that shows a picture and is then closed with an error. */
async function drop(why = 'closed: WebTransportError') {
  await paint();
  await act(async () => { last(primary).onState(false, why); });
}

beforeEach(async () => {
  vi.useFakeTimers();
  vi.resetModules(); // the route is page-wide: every test gets its own page
  vi.spyOn(console, 'warn').mockImplementation(() => {});
  primary.length = 0; fallback.length = 0; made.log.length = 0; made.configured = true; made.taken = false;
  const target = { addEventListener: () => {}, removeEventListener: () => {}, setTimeout, clearTimeout };
  vi.stubGlobal('window', target);
  vi.stubGlobal('navigator', { onLine: true });
  vi.stubGlobal('WebTransport', class {});
  vi.stubGlobal('VideoDecoder', class {});
  vi.stubGlobal('document', {
    ...target, visibilityState: 'visible',
    createElement: () => ({
      width: 0, height: 0, getContext: () => ({ drawImage() {} }),
      captureStream: () => { const made = { own: true, getVideoTracks: () => [{ stop() {} }] }; return made; },
    }),
  });
  const { useStreamhostSession } = await import('./useStreamhostSession');
  const Probe = () => { session = useStreamhostSession('/signal/win311.json', true); return null; };
  await act(async () => { page = create(createElement(Probe)); });
});
afterEach(() => {
  act(() => page.unmount());
  vi.unstubAllGlobals();
  vi.restoreAllMocks();
  vi.useRealTimers();
});

describe('a session that keeps dropping', () => {
  it('retries once, then moves to the fallback and stays there', async () => {
    await drop();
    expect(fallback).toHaveLength(0);
    await pass(700);
    expect(primary).toHaveLength(2);
    await drop();
    expect(fallback).toHaveLength(1);
    expect(primary.every((client) => client.gone)).toBe(true);
    const picture = { fallback: true };
    await act(async () => { last(fallback).onTrack(picture); last(fallback).onState('live', '', {}); });
    expect(session.phase).toBe('live');
    expect(session.stream).toBe(picture);
    await pass(120_000);
    expect([primary.length, fallback.length, session.phase]).toEqual([2, 1, 'live']);
    expect(switches()).toHaveLength(1);
  });

  it('goes back for good when the fallback gives no picture, with a new stream of its own', async () => {
    await drop(); await pass(700); await drop();
    await pass(15_000);
    expect(last(fallback).gone).toBe(true);
    expect(primary).toHaveLength(3);
    await paint();
    expect(session.phase).toBe('live');
    expect(session.stream).toMatchObject({ own: true });
    for (let i = 0; i < 4; i += 1) { await drop(); await pass(7000); }
    expect(fallback).toHaveLength(1);
    expect(switches()).toHaveLength(2);
  });

  it('goes back at once when the station has no fallback', async () => {
    made.configured = false;
    await drop(); await pass(700); await drop();
    expect(primary).toHaveLength(3);
    expect(last(primary).gone).toBe(false);
    expect(switches()).toHaveLength(2);
  });

  it('a station restart — one drop, then refused connects — does not move it', async () => {
    await drop();
    for (const ms of [700, 1600, 3100]) {
      await pass(ms);
      await act(async () => { last(primary).onState(false, 'not opened: WebTransportError'); });
    }
    await pass(6100);
    await paint();
    expect(session.phase).toBe('live');
    expect([fallback.length, switches().length]).toEqual([0, 0]);
  });

  it('a page whose first two attempts do not open tries the fallback within a second', async () => {
    const refuse = () => act(async () => { last(primary).onState(false, 'not opened: WebTransportError'); });
    await refuse();
    await pass(700);
    await refuse();
    expect([primary.length, fallback.length]).toEqual([2, 1]);
    await act(async () => { last(fallback).onTrack({}); last(fallback).onState('live', '', {}); });
    expect(session.phase).toBe('live');
  });

  it('a decoder that refuses the video moves it at once', async () => {
    await act(async () => { last(primary).onState(true, '-'); });
    await act(async () => { last(primary).onState(false, NO_DECODE); });
    expect([primary.length, fallback.length, switches().length]).toEqual([1, 1, 1]);
  });

  it('a decoder that refuses the video is not gone back to when the machine is taken', async () => {
    made.taken = true;
    await act(async () => { last(primary).onState(false, NO_DECODE); });
    await pass(20_000);
    expect([primary.length, fallback.length, session.phase]).toEqual([1, 1, 'error']);
    made.taken = false;
    await act(async () => { session.reconnectNow(); }); // the turn has come
    await act(async () => { last(fallback).onTrack({}); last(fallback).onState('live', '', {}); });
    expect([primary.length, fallback.length, session.phase]).toEqual([1, 2, 'live']);
  });

  it('a restore does not move it', async () => {
    await drop(); await pass(700); await paint();
    await act(async () => { session.beginRestoreReconnect?.(); session.finishRestoreReconnect?.(); });
    await act(async () => { last(primary).onState(false, 'closed: WebTransportError'); });
    expect([fallback.length, switches().length]).toEqual([0, 0]);
  });
});
