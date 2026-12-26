import { describe, expect, it, vi } from 'vitest';
import type { StreamClient } from '../streamClient';
import { ByteReader } from './byteReader';
import { oneStreamUrl, readOneStream, streamsStopped } from './serverStreams';

const reader = (chunks: number[][]) => {
  const left = chunks.map((c) => new Uint8Array(c));
  return new ByteReader({
    read: () => Promise.resolve(left.length ? { value: left.shift(), done: false } : { value: undefined, done: true }),
  } as unknown as ReadableStreamDefaultReader<Uint8Array>);
};
const stand = () => ({ wt: {}, disposed: false, uniStreamsSeen: 0, totalUniStreamsSeen: 0, lastUniStreamAt: 0, lastServerDataAt: 0, stats: { lastError: '' } });

describe('one stream for all', () => {
  it('is asked for by WebKit only, beside what the path already says', () => {
    expect(oneStreamUrl('https://h/wt/t', false)).toBe('https://h/wt/t');
    expect(oneStreamUrl('https://h/wt/t', true)).toBe('https://h/wt/t?streams=one');
    expect(oneStreamUrl('https://h/wt/t?a=b', true)).toBe('https://h/wt/t?a=b&streams=one');
  });
  it('hands on every record, however the bytes are cut, and outlives a bad one', async () => {
    const bytes = [3, 0, 0, 0, 1, 10, 11, 1, 0, 0, 0, 9, 2, 0, 0, 0, 3, 2, 7, 0];
    for (const cut of [1, 2, 5, 100]) {
      const chunks = Array.from({ length: Math.ceil(bytes.length / cut) }, (_, i) => bytes.slice(i * cut, (i + 1) * cut));
      const client = stand();
      const got: number[][] = [];
      await readOneStream(client as unknown as StreamClient, reader(chunks), async (record, kind) => {
        if (kind === 9) throw new Error('no');
        got.push([kind!, ...await record.readToEnd()]);
      });
      expect(got).toEqual([[1, 10, 11], [3, 2]]);
      expect(client.uniStreamsSeen).toBe(3);
    }
  });
  it('stops at a length that cannot be', async () => {
    await expect(readOneStream(stand() as unknown as StreamClient, reader([[255, 255, 255, 255, 1]]), async () => {})).rejects.toThrow('record of');
  });
});

describe('streamsStopped', () => {
  const at = (lastUniStreamAt: number, lastServerDataAt: number, webkit = true) => {
    const dropStaleSession = vi.fn();
    const client = { wt: {} as WebTransport, wtReady: true, lastUniStreamAt, lastServerDataAt, dropStaleSession };
    return [streamsStopped(client, 10_000, webkit), dropStaleSession.mock.calls.length];
  };
  it('sees streams stop while datagrams come', () => expect(at(6900, 9900)).toEqual([true, 1]));
  it('leaves a session alone that has a record a second', () => expect(at(8900, 9900)).toEqual([false, 0]));
  it('leaves silence on both to the ping watchdog', () => expect(at(2000, 2100)).toEqual([false, 0]));
  it('leaves other browsers alone', () => expect(at(6900, 9900, false)).toEqual([false, 0]));
});
