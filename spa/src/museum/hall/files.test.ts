import { afterEach, describe, expect, it, vi } from 'vitest';
import { addressOf, fetchPacked, fetchTexture, HallGone, HallMissing, haveSmaller, modelFile, patiently, pictureOf, secondOf, TextureShelf } from './files';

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

describe('a picture that is not on the server', () => {
  afterEach(() => { vi.unstubAllGlobals(); vi.useRealTimers(); });

  it('means that the hall is gone, if it is one of its own', async () => {
    const fetched = vi.fn(async () => new Response('', { status: 404 }));
    vi.stubGlobal('fetch', fetched);
    await expect(fetchTexture('aula-light.webp')).rejects.toThrow(HallGone);
    expect(fetched.mock.calls).toEqual([[addressOf('aula-light.webp')]]);
  });

  it('is only a missing picture, if it is the museum\'s', async () => {
    vi.useFakeTimers();
    vi.stubGlobal('fetch', vi.fn(async () => new Response('', { status: 404 })));
    const coming = fetchTexture('/posters/vt100/desktop.webp').catch((error: unknown) => error);
    await vi.runAllTimersAsync();
    expect(await coming).not.toBeInstanceOf(HallGone);
  });
});

describe('the file of a model', () => {
  it('is the smaller one on a phone, where its release has one', () => {
    haveSmaller(['hq/vt100.near.glb'], true);
    expect(modelFile('hq/vt100.near.glb')).toBe('phone/hq/vt100.near.glb');
    expect(modelFile('hq/vt100.far.glb')).toBe('hq/vt100.far.glb');
    haveSmaller(['hq/vt100.near.glb'], false);
    expect(modelFile('hq/vt100.near.glb')).toBe('hq/vt100.near.glb');
    haveSmaller(undefined, true);
    expect(modelFile('hq/vt100.near.glb')).toBe('hq/vt100.near.glb');
  });
});

describe('the picture on a machine\'s glass', () => {
  it('is one for each screen of the console with two', () => {
    expect([pictureOf({ id: 'desk_ibm3036', station: false }), secondOf({ id: 'desk_ibm3036' }), secondOf({ id: 'c64' })])
      .toEqual([expect.stringMatching(/screen\.webp$/), expect.stringMatching(/second\.webp$/), null]);
  });

  it('is what its screen shows, also on the printer, whose first poster is a drawing of itself', () => {
    expect(pictureOf({ id: 'indyr4400' })).toMatch(/\/posters\/indyr4400\/desktop\.webp$/);
    expect(pictureOf({ id: 'hpm477' })).toMatch(/\/posters\/hpm477\/panel\.webp$/);
    expect(pictureOf({ id: 'cm5', station: false })).toBeNull();
  });

  it('are there for every station', () => {
    const ids = Object.keys(import.meta.glob('../../../../registry/stations/*.json')).map((path) => path.replace(/^.*\/|\.json$/g, ''));
    const pictures = Object.keys(import.meta.glob('../../../public/posters/*/*.webp')).map((path) => path.slice(path.indexOf('/posters/')));
    expect(ids.length).toBeGreaterThan(100);
    const missing = ids.filter((id) => !pictures.some((path) => pictureOf({ id })?.endsWith(path)));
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

describe('a picture that is not on the server', () => {
  afterEach(() => { vi.unstubAllGlobals(); vi.useRealTimers(); });

  it('means that the hall is gone, if it is one of its own', async () => {
    const fetched = vi.fn(async () => new Response('', { status: 404 }));
    vi.stubGlobal('fetch', fetched);
    await expect(fetchTexture('aula-light.webp')).rejects.toThrow(HallGone);
    expect(fetched.mock.calls).toEqual([[addressOf('aula-light.webp')]]);
  });

  it('is only a missing picture, if it is the museum\'s', async () => {
    vi.useFakeTimers();
    vi.stubGlobal('fetch', vi.fn(async () => new Response('', { status: 404 })));
    const coming = fetchTexture('/posters/vt100/desktop.webp').catch((error: unknown) => error);
    await vi.runAllTimersAsync();
    expect(await coming).not.toBeInstanceOf(HallGone);
  });
});

describe('the file of a model', () => {
  it('is the smaller one on a phone, where its release has one', () => {
    haveSmaller(['hq/vt100.near.glb'], true);
    expect(modelFile('hq/vt100.near.glb')).toBe('phone/hq/vt100.near.glb');
    expect(modelFile('hq/vt100.far.glb')).toBe('hq/vt100.far.glb');
    haveSmaller(['hq/vt100.near.glb'], false);
    expect(modelFile('hq/vt100.near.glb')).toBe('hq/vt100.near.glb');
    haveSmaller(undefined, true);
    expect(modelFile('hq/vt100.near.glb')).toBe('hq/vt100.near.glb');
  });
});

describe('the picture on a machine\'s glass', () => {
  it('is one for each screen of the console with two', () => {
    expect([pictureOf({ id: 'desk_ibm3036', station: false }), secondOf({ id: 'desk_ibm3036' }), secondOf({ id: 'c64' })])
      .toEqual([expect.stringMatching(/screen\.webp$/), expect.stringMatching(/second\.webp$/), null]);
  });

  it('is what its screen shows, also on the printer, whose first poster is a drawing of itself', () => {
    expect(pictureOf({ id: 'indyr4400' })).toMatch(/\/posters\/indyr4400\/desktop\.webp$/);
    expect(pictureOf({ id: 'hpm477' })).toMatch(/\/posters\/hpm477\/panel\.webp$/);
    expect(pictureOf({ id: 'cm5', station: false })).toBeNull();
  });

  it('are there for every station', () => {
    const stations = readdirSync('../registry/stations').filter((name) => name.endsWith('.json')).map((name) => name.slice(0, -5));
    const missing = stations.filter((id) => !existsSync(`public${pictureOf({ id })?.replace(/^.*(?=\/posters\/)/, '')}`));
    expect(missing).toEqual([]);
  });
});

describe('a picture several machines borrow', () => {
  afterEach(() => vi.unstubAllGlobals());

  it('goes once the last of them has given it back, and is fetched anew after that', async () => {
    const images: { width: number; height: number; close: ReturnType<typeof vi.fn> }[] = [];
    vi.stubGlobal('fetch', vi.fn(async () => new Response('a picture')));
    vi.stubGlobal('createImageBitmap', vi.fn(async () => {
      const image = { width: 4, height: 3, close: vi.fn() };
      images.push(image);
      return image;
    }));
    const shelf = new TextureShelf();
    const [one, other] = await Promise.all([shelf.lend('/posters/a.webp'), shelf.lend('/posters/a.webp')]);
    expect(other).toBe(one);
    const gone = vi.fn();
    one.addEventListener('dispose', gone);
    shelf.giveBack('/posters/a.webp');
    await Promise.resolve();
    expect(gone).not.toHaveBeenCalled();
    shelf.giveBack('/posters/a.webp');
    await vi.waitFor(() => expect(images[0].close).toHaveBeenCalledOnce());
    expect(gone).toHaveBeenCalledOnce();
    expect(await shelf.lend('/posters/a.webp')).not.toBe(one);
  });
});
