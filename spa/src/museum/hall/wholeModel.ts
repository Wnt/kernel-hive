// The files of the exact machine models, fetched and unpacked, with those that belong to a machine beside it.
import { Group } from 'three';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { fetchPacked, modelFile } from './files';
import { FAR_SIZES, LEAN, NEAR_SIZES, smallTextures } from './lean';
import type { HallMachine } from './place';
import { wholeGlass } from './tube';

const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const farLoader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
if (LEAN) {
  loader.register(smallTextures(NEAR_SIZES));
  farLoader.register(smallTextures(FAR_SIZES));
}
// Models are unpacked one at a time: a room full at once would stop the picture.
let unpacking: Promise<unknown> = Promise.resolve();
export async function fetchModel(name: string, by = loader, signal?: AbortSignal) {
  const raw = await fetchPacked(modelFile(name), signal);
  const made = unpacking.then(() => new Promise((resolve) => { setTimeout(resolve); })).then(() => {
    if (signal?.aborted) throw new DOMException('not needed any more', 'AbortError');
    return by.parseAsync(raw, '');
  });
  unpacking = made.catch(() => {});
  const { scene } = await made;
  const [, model, kind] = /([^/]+)\.(near|far|open)\.glb$/.exec(name)!;
  wholeGlass(scene, model, kind === 'far');
  return scene;
}

export const joinedName = (model: string) => `with ${model}`;

/** A machine's model with those that belong to it, such as a cabinet's terminal. */
export async function fetchWhole({ hq, with: joined = [] }: HallMachine, kind: 'near' | 'far', signal?: AbortSignal) {
  const [whole, ...others] = await Promise.all([hq!, ...joined.map(({ model }) => model)]
    .map((name) => fetchModel(`hq/${name}.${kind}.glb`, kind === 'far' ? farLoader : loader, signal)));
  others.forEach((other, i) => {
    const { pos, rotY, screen } = joined[i];
    const holder = new Group();
    holder.name = joinedName(joined[i].model);
    holder.position.set(...pos);
    holder.rotation.y = rotY;
    holder.add(other);
    // The station's picture belongs on one screen only.
    if (!screen) other.traverse((part) => { if (part.name === 'screen') part.name = 'glass'; });
    whole.add(holder);
  });
  return whole;
}
