// A track arrives before its first frame, so its size has to come from the decoder's
// statistics: without it every pointer position was the top left corner.
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { WebRtcFallbackClient } from './webRtcFallbackClient';

vi.mock('./clientDebug', () => ({ flushNow: () => {}, logClientEvent: () => {} }));

let video: Record<string, unknown> = {};
let settings: MediaTrackSettings = {};

class Peer {
  connectionState = 'connected';
  iceConnectionState = 'connected';
  signalingState = 'stable';
  iceGatheringState = 'complete';
  localDescription = { type: 'offer', sdp: '' };
  ontrack: ((event: unknown) => void) | null = null;
  addTransceiver() { return {}; }
  createDataChannel() { return { close() {} }; }
  createOffer() { return Promise.resolve({ type: 'offer', sdp: '' }); }
  setLocalDescription() { return Promise.resolve(); }
  setRemoteDescription() {
    const track = { kind: 'video', id: 'v', muted: false, getSettings: () => settings };
    this.ontrack?.({ track, streams: [{}], receiver: { track } });
    return Promise.resolve();
  }
  getStats() { return Promise.resolve(new Map([['v', { type: 'inbound-rtp', kind: 'video', ...video }]])); }
  close() {}
}

async function connect() {
  const seen: string[] = [];
  const client = new WebRtcFallbackClient({
    onTrack: () => seen.push('track'),
    onSize: (w, h) => seen.push(`${w}x${h}`),
    onState: (state) => { if (seen[seen.length - 1] !== state) seen.push(state); },
  });
  await client.connect('/signal');
  return { client, seen };
}

describe('WebRtcFallbackClient picture size', () => {
  beforeEach(() => {
    video = {};
    settings = {};
    vi.useFakeTimers();
    vi.stubGlobal('window', globalThis);
    vi.stubGlobal('RTCPeerConnection', Peer);
    vi.stubGlobal('document', { createElement: () => ({ play: () => Promise.resolve(), pause() {} }) });
    vi.stubGlobal('fetch', (url: string) => Promise.resolve({
      ok: true, json: () => Promise.resolve(url === '/signal' ? { webrtc: { offerUrl: '/offer' } } : { type: 'answer', sdp: '' }),
    }));
  });
  afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });

  it('comes with the first decoded frame, before the state turns live', async () => {
    const { client, seen } = await connect();
    await vi.advanceTimersByTimeAsync(1000);
    expect(seen).toEqual(['connecting', 'track']);
    video = { framesDecoded: 1, frameWidth: 1280, frameHeight: 800 };
    await vi.advanceTimersByTimeAsync(1000);
    expect(seen).toEqual(['connecting', 'track', '1280x800', 'live']);
    client.dispose();
  });

  it('follows a guest that changes its screen', async () => {
    const { client, seen } = await connect();
    video = { framesDecoded: 1, frameWidth: 640, frameHeight: 480 };
    await vi.advanceTimersByTimeAsync(3000);
    video = { framesDecoded: 2, frameWidth: 1024, frameHeight: 768 };
    await vi.advanceTimersByTimeAsync(1000);
    expect(seen.filter((one) => one.includes('x'))).toEqual(['640x480', '1024x768']);
    client.dispose();
  });

  it('is asked of the track where the statistics have none', async () => {
    const { client, seen } = await connect();
    settings = { width: 720, height: 400 };
    video = { framesDecoded: 1 };
    await vi.advanceTimersByTimeAsync(1000);
    expect(seen).toContain('720x400');
    client.dispose();
  });
});

// A reset that restarts the machine's daemon: the picture returns on the same peer,
// and the bridge closes the input channels.
describe('WebRtcFallbackClient input that the server closed', () => {
  type Channel = { label: string; sent: unknown[]; readyState: string; onopen?: (() => void) | null; onclose?: (() => void) | null };
  let channels: Channel[] = [];
  let signals: (() => { ok: boolean; status?: number; json?: () => Promise<unknown> })[] = [];
  let signalled = 0;
  class InputPeer extends Peer {
    createDataChannel(label = '') {
      const ch = { label, sent: [] as unknown[], readyState: 'open', send(b: unknown) { this.sent.push(b); }, close() {} };
      channels.push(ch);
      return ch;
    }
  }
  const signal = (path: string) => () => ({ ok: true, json: () => Promise.resolve({ webrtc: { offerUrl: '/offer' }, path }) });
  const inputs = () => channels.filter((ch) => ch.label === 'input');
  const last = () => inputs()[inputs().length - 1];

  beforeEach(() => {
    channels = []; signalled = 0; video = {}; settings = {};
    vi.useFakeTimers();
    vi.stubGlobal('window', globalThis);
    vi.stubGlobal('RTCPeerConnection', InputPeer);
    vi.stubGlobal('document', { createElement: () => ({ play: () => Promise.resolve(), pause() {} }) });
    vi.stubGlobal('fetch', (url: string) => {
      if (url !== '/signal') return Promise.resolve({ ok: true, json: () => Promise.resolve({ type: 'answer', sdp: '' }) });
      return Promise.resolve(signals[Math.min(signalled++, signals.length - 1)]());
    });
  });
  afterEach(() => { vi.useRealTimers(); vi.unstubAllGlobals(); });

  it('connects anew with a fresh ticket', async () => {
    signals = [signal('/wt/old'), signal('/wt/new')];
    const { client, seen } = await connect();
    last().onopen?.();
    expect(last().sent).toEqual(['/wt/old']);
    await vi.advanceTimersByTimeAsync(60_000);
    last().onclose?.();
    await vi.advanceTimersByTimeAsync(100);
    expect(seen).toContain('reconnecting');
    expect(inputs()).toHaveLength(2);
    last().onopen?.();
    expect(last().sent).toEqual(['/wt/new']);
    client.dispose();
  });

  it('waits for no answer from a machine that is restarting', async () => {
    signals = [signal('/wt/old'), () => ({ ok: false, status: 503 }), signal('/wt/new')];
    const { client } = await connect();
    last().onopen?.();
    last().onclose?.();
    await vi.advanceTimersByTimeAsync(100);
    last().onopen?.();
    expect(last().sent).toEqual(['/wt/new']);
    client.dispose();
  });

  it('leaves the picture to a visitor whose turn is over', async () => {
    signals = [signal('/wt/old'), () => ({ ok: false, status: 423 })];
    const { client, seen } = await connect();
    last().onopen?.();
    last().onclose?.();
    await vi.advanceTimersByTimeAsync(20_000);
    expect(inputs()).toHaveLength(1);
    expect(seen).not.toContain('reconnecting');
    client.dispose();
  });

  it('stops when every input is closed at once', async () => {
    signals = [signal('/wt/one')];
    const { client } = await connect();
    for (let i = 0; i < 8; i += 1) {
      last().onopen?.();
      last().onclose?.();
      await vi.advanceTimersByTimeAsync(9_000);
    }
    expect(inputs()).toHaveLength(4);
    client.dispose();
  });
});
