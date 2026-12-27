// Goes through the real hall, so it runs where the hall release is unpacked in build/hall, as routes.test.ts does.
import { Matrix4, Vector3 } from 'three';
import { describe, expect, it } from 'vitest';
import { besideSpot, type Sight } from './guest';
import { Ground, placed } from './ground';
import type { Place, TourPart } from './place';
import { version } from './release.json';

// The app is built without Node's types; this is all of them that is needed.
const { existsSync, readdirSync, readFileSync } = await import('node:fs' as string) as {
  existsSync: (at: URL) => boolean; readdirSync: (at: URL) => string[]; readFileSync: (at: URL) => Uint8Array<ArrayBuffer>;
};
const HALL = new URL(`../../../../build/hall/${version}/`, import.meta.url);
const STATIONS = new URL('../../../../registry/stations/', import.meta.url);
const json = (at: URL): unknown => JSON.parse(new TextDecoder().decode(readFileSync(at)));
/** The stations that print. */
const PRINTS = readdirSync(STATIONS).filter((name) => name.endsWith('.json')
  && /"planes":\[[^\]]*"print"/.test(JSON.stringify(json(new URL(name, STATIONS)))))
  .map((name) => name.slice(0, -5));

async function unpacked(at: URL): Promise<DataView> {
  const packed = new Blob([readFileSync(at)]).stream();
  return new DataView(await new Response(packed.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer());
}

describe.skipIf(!existsSync(HALL))('printers in the hall', () => {
  it('find a place beside every machine that prints, and hide no card', async () => {
    const { parts } = json(new URL('tour.json', HALL)) as { parts: TourPart[] };
    const ground = new Ground(parts);
    const without = (await Promise.all(parts.map(async (part, index) => {
      const spec = json(new URL(`${part.file}.json`, HALL)) as Place['spec'];
      const raw = await unpacked(new URL(`${part.file}.bin.gz`, HALL));
      const move = placed(part.place);
      const whole = new Matrix4().makeRotationY(part.place.rotY).setPosition(...part.place.pos);
      const all = part.machines.map(({ id, key }, k) => {
        const { matrix, card } = spec.machines[k];
        const holder = new Matrix4().fromArray(matrix).premultiply(whole);
        const stop = part.walk.stops.find((one) => one.key === key);
        const eye = stop && move(stop.stand);
        if (!card || !eye) return { id, holder, eye, sight: null };
        // The middle of its printed face, between the first and the last corner.
        const [x, z] = [0, 2].map((axis) => [4, 1].reduce((sum, back) => (
          sum + raw.getInt16(card.offset + ((card.vertices - back) * 4 + axis) * 2, true) / spec.scale / 2), 0));
        const at = new Vector3(x, 0, z).applyMatrix4(holder);
        return { id, holder, eye, sight: [eye, [at.x, at.z]] as Sight };
      });
      const sights = all.flatMap(({ sight }) => (sight ? [sight] : []));
      return all.filter(({ id, eye, holder: { elements: m } }) => eye && PRINTS.includes(id) && !besideSpot(
        [m[12], m[14]], [m[8], m[10]], eye,
        (x, z) => ([index, -1].includes(ground.part(x, z)) ? ground.clearance(x, z) : -1), sights,
      )).map(({ id }) => `${id} in part ${index}`);
    }))).flat();
    expect(PRINTS).toContain('tru64');
    expect(without).toEqual([]);
  }, 30_000);
});
