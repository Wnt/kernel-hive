import { afterEach, describe, expect, it, vi } from 'vitest';
import { fetchPacked, HallMissing, patiently, pictureOf } from './files';

describe('fetching the hall', () => {
  it('tries again when the line drops', async () => {
    const fetchIt = vi.fn().mockRejectedValueOnce(new TypeError('Failed to fetch')).mockResolvedValue('here');
    await expect(patiently(fetchIt, [0, 0])).resolves.toBe('here');
    expect(fetchIt).toHaveBeenCalledTimes(2);
  });

  it('gives up in the end, and at once when there is no such file', async () => {
    const dropped = vi.fn().mockRejectedValue(new TypeError('Failed to fetch'));
    await expect(patiently(dropped, [0, 0])).rejects.toThrow('Failed to fetch');
    expect(dropped).toHaveBeenCalledTimes(3);
    const missing = vi.fn().mockRejectedValue(new HallMissing('no'));
    await expect(patiently(missing, [0, 0])).rejects.toThrow(HallMissing);
    expect(missing).toHaveBeenCalledOnce();
    const stopped = vi.fn().mockRejectedValue(new DOMException('stopped', 'AbortError'));
    await expect(patiently(stopped, [0, 0])).rejects.toThrow('stopped');
    expect(stopped).toHaveBeenCalledOnce();
  });
});

describe('a model several machines have', () => {
  afterEach(() => vi.unstubAllGlobals());

  const serve = () => {
    const fetched = vi.fn(async () => new Response(
      new Response('a model').body!.pipeThrough(new CompressionStream('gzip')), { headers: { 'content-type': 'model/gltf-binary' } },
    ));
    vi.stubGlobal('fetch', fetched);
    return fetched;
  };

  it('is fetched once while it is on its way', async () => {
    const fetched = serve();
    const all = await Promise.all([1, 2, 3].map(() => fetchPacked('hq/terminal.far.glb')));
    expect(all.map((bytes) => new TextDecoder().decode(bytes))).toEqual(['a model', 'a model', 'a model']);
    expect(fetched).toHaveBeenCalledOnce();
    await fetchPacked('hq/terminal.far.glb'); // later the browser's cache has it; the page does not keep it
    expect(fetched).toHaveBeenCalledTimes(2);
  });

  it('is not shared by one who may stop it', async () => {
    const fetched = serve();
    const { signal } = new AbortController();
    await Promise.all([fetchPacked('hq/terminal.near.glb', signal), fetchPacked('hq/terminal.near.glb')]);
    expect(fetched).toHaveBeenCalledTimes(2);
    expect(fetched).toHaveBeenCalledWith(expect.any(String), { signal });
  });
});

describe('the picture on a machine\'s glass', () => {
  it('is what its screen shows, also on the printer, whose first poster is a drawing of itself', () => {
    expect(pictureOf({ id: 'indyr4400' })).toMatch(/\/posters\/indyr4400\/desktop\.webp$/);
    expect(pictureOf({ id: 'hpm477' })).toMatch(/\/posters\/hpm477\/panel\.webp$/);
    expect(pictureOf({ id: 'o2', station: false })).toMatch(/\/posters\/irix\/desktop\.webp$/);
    expect(pictureOf({ id: 'onyx', station: false })).toBeNull();
  });
});
