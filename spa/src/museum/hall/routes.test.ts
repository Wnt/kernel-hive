// The camera's way to every machine that comes apart, and back, with the hall's own files: it may not
// go through a wall. They are too big for git, so this only runs where the release is in build/hall
// (scripts/dev/publish-hall.py pack writes it there): run it with every new hall.
import { Group, PerspectiveCamera, Ray, Texture, Vector3, type Object3D } from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { afterAll, beforeAll, describe, expect, it, vi } from 'vitest';
import { Bench } from './bench';
import type { BareTable } from './bare';
import { DESK, type ExactModels } from './exact';
import type { TextureShelf } from './files';
import { placed } from './ground';
import { Kit } from './kit';
import { buildPlace, type HallMachine, type Place, type TourPart, type Unit } from './place';
import { version } from './release.json';

// The app is built without Node's types; this is all of them that is needed.
const { existsSync, readFileSync } = await import('node:fs' as string) as {
  existsSync: (at: URL) => boolean; readFileSync: (at: URL) => Uint8Array<ArrayBuffer>;
};
const HALL = new URL(`../../../../build/hall/${version}/`, import.meta.url);
const EYE = 1.6;
const SCREENS = { desktop: 16 / 9, phone: 9 / 19.5 };

/** The shapes of a model, without its pictures: there is no browser here to unpack them. */
async function shapes(name: string): Promise<Group> {
  const packed = new Blob([readFileSync(new URL(`hq/${name}.glb.gz`, HALL))]);
  const raw = await new Response(packed.stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  const length = new DataView(raw).getUint32(12, true);
  const about = JSON.parse(new TextDecoder().decode(new Uint8Array(raw, 20, length))) as {
    materials?: unknown; textures?: unknown; images?: unknown; meshes: { primitives: { material?: number }[] }[];
  };
  delete about.materials;
  delete about.textures;
  delete about.images;
  for (const { primitives } of about.meshes) for (const one of primitives) delete one.material;
  // As long as it was, so that nothing after it moves.
  const text = new TextEncoder().encode(JSON.stringify(about));
  new Uint8Array(raw, 20, length).fill(0x20).set(text);
  const { scene } = await new GLTFLoader().setMeshoptDecoder(MeshoptDecoder)
    .parseAsync(raw, '');
  return scene;
}

const CELL = 0.5;
/** The walls by where they are on the floor plan: a hall has a quarter of a million triangles to ask. */
class Walls {
  private cells = new Map<string, number[]>();
  private corners: number[] = [];

  constructor(place: Place) {
    const corner = new Vector3();
    for (const { geometry, matrixWorld } of place.walls) {
      const { index } = geometry;
      for (let i = 0; i < index!.count; i += 3) {
        const at = this.corners.length;
        for (let k = 0; k < 3; k += 1) {
          this.corners.push(...corner.fromBufferAttribute(geometry.attributes.position, index!.getX(i + k)).applyMatrix4(matrixWorld).toArray());
        }
        const span = (axis: number) => {
          const all = [0, 3, 6].map((k) => Math.floor(this.corners[at + k + axis] / CELL));
          return [Math.min(...all), Math.max(...all)];
        };
        const [[x0, x1], [z0, z1]] = [span(0), span(2)];
        for (let x = x0; x <= x1; x += 1) {
          for (let z = z0; z <= z1; z += 1) {
            const key = `${x} ${z}`;
            if (!this.cells.has(key)) this.cells.set(key, []);
            this.cells.get(key)!.push(at);
          }
        }
      }
    }
  }

  /** How far it is to the first one, at most `far`; those nearer than `near` do not count. */
  reach(from: Vector3, way: Vector3, near: number, far: number) {
    const ray = new Ray(from, way);
    const [a, b, c, hit] = [new Vector3(), new Vector3(), new Vector3(), new Vector3()];
    const seen = new Set<string>();
    let least = far;
    for (let gone = 0; gone < least + CELL; gone += CELL / 8) {
      const key = `${Math.floor((from.x + way.x * gone) / CELL)} ${Math.floor((from.z + way.z * gone) / CELL)}`;
      if (seen.has(key)) continue;
      seen.add(key);
      for (const at of this.cells.get(key) ?? []) {
        if (!ray.intersectTriangle(a.fromArray(this.corners, at), b.fromArray(this.corners, at + 3), c.fromArray(this.corners, at + 6), false, hit)) continue;
        const distance = hit.distanceTo(from);
        if (distance >= near && distance < least) least = distance;
      }
    }
    return least;
  }
}

/** Where the camera goes through a wall on the way there and back. */
async function crossings(place: Place, walls: Walls, machine: HallMachine, unit: Unit, stand: Vector3, aspect: number, shown: Map<HallMachine, Object3D>) {
  const kit = new Kit(await shapes(`${unit.unit}.open`));
  const exact = {
    fetchKit: () => Promise.resolve(kit),
    standKit: (_: HallMachine, scene: Object3D, { pos = [0, 0, 0], rotY = 0 }: Unit) => {
      scene.position.set(...pos);
      scene.rotation.y = rotY;
      const desk = new Group();
      desk.position.y = DESK;
      machine.holder.add(desk.add(scene));
      machine.holder.updateMatrixWorld(true);
      scene.updateMatrixWorld(true);
    },
    shape: (other: HallMachine) => shown.get(other) ?? null,
    hide: () => {},
    dropKit: (scene: Object3D) => { scene.removeFromParent(); },
  } as unknown as ExactModels;
  const bare = { show: () => {}, dispose: () => {} } as unknown as BareTable;
  const bench = new Bench(exact, () => Promise.resolve(bare), (from, way, far) => walls.reach(from, way, 0.5, far), () => {});
  const found: string[] = [];
  const camera = new PerspectiveCamera(60, aspect);
  let last = stand.clone();
  const follow = (what: string) => {
    for (let i = 0; i < 400 && bench.update(0.05); i += 1) {
      camera.position.copy(stand);
      camera.quaternion.identity();
      bench.place(camera);
      const step = camera.position.clone().sub(last);
      const far = step.length();
      if (far > 1e-4 && walls.reach(last, step.divideScalar(far), 0, far) < far) {
        found.push(`${machine.id}/${unit.unit} ${what} at ${camera.position.toArray().map((x) => x.toFixed(2)).join(' ')}`);
      }
      last = camera.position.clone();
    }
  };
  await bench.open(machine, place, unit, () => {});
  follow('coming');
  bench.close();
  follow('leaving');
  return found;
}

describe.skipIf(!existsSync(HALL))('the way to a machine that comes apart', () => {
  const tour = existsSync(HALL) ? JSON.parse(new TextDecoder().decode(readFileSync(new URL('tour.json', HALL)))) as { parts: TourPart[] } : { parts: [] };
  beforeAll(() => {
    vi.stubGlobal('window', { matchMedia: () => ({ matches: false }) });
    vi.stubGlobal('self', globalThis);
    vi.stubGlobal('fetch', (url: string) => Promise.resolve(new Response(readFileSync(new URL(url.split(`${version}/`)[1], HALL)))));
  });
  afterAll(() => { vi.unstubAllGlobals(); });

  it.each(tour.parts.map((part) => [part.label, part] as const))('goes through no wall: %s', async (_, part) => {
    const shelf = { get: () => Promise.resolve(new Texture()) } as unknown as TextureShelf;
    const place = await buildPlace(part, shelf);
    const walls = new Walls(place);
    const shown = new Map<HallMachine, Object3D>();
    for (const machine of place.machines) {
      if (!machine.floor || !machine.hq) continue;
      const shape = await shapes(`${machine.hq}.far`);
      machine.holder.add(shape);
      shape.position.y = DESK;
      shape.updateMatrixWorld(true);
      shown.set(machine, shape);
    }
    const found: string[] = [];
    for (const machine of place.machines) {
      const stop = part.walk.stops.find(({ key }) => key === machine.key);
      if (!stop) continue;
      const [x, z] = placed(part.place)(stop.stand);
      for (const unit of machine.open ?? []) {
        for (const aspect of Object.values(SCREENS)) {
          found.push(...await crossings(place, walls, machine, unit, new Vector3(x, EYE, z), aspect, shown));
        }
      }
    }
    expect(found).toEqual([]);
  }, 600_000);
});
