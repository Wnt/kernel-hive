// What the entrance hall is made of, asked for as soon as this code is there.
import { ask } from './ahead';
import { addressOf, addressOfPacked, addressOfPicture, pictureOf } from './files';
import { atlasOf, lightOf, type Spec, type TourPart } from './place';

const wallsOf = (part: TourPart) => [addressOfPacked(`${part.file}.bin`), addressOf(lightOf(part)), addressOf(atlasOf(part))];
const furnishingOf = (part: TourPart, { meshes, materials }: Spec) => [
  ...meshes.flatMap(({ material }) => materials[material].tex ?? []).map((tex) => addressOf(`tex/${tex}`)),
  ...part.machines.flatMap(({ hq, with: joined = [] }) => (hq ? [hq, ...joined.map(({ model }) => model)] : []))
    .map((model) => addressOfPacked(`hq/${model}.far.glb`)),
  ...part.machines.flatMap((machine) => (machine.hq && pictureOf(machine)) || []).map(addressOfPicture),
];

/** Bytes of a file as they come, into the browser's own cache. */
async function toCache(address: string, signal: AbortSignal, tell: (got: number, all: number) => void = () => {}) {
  const response = await fetch(address, { signal });
  if (!response.ok || !response.body) throw new Error(`${address}: ${response.status}`);
  const all = Number(response.headers.get('content-length') ?? 0);
  tell(0, all);
  const reader = response.body.getReader();
  for (;;) {
    const { done, value } = await reader.read();
    if (done) return;
    tell(value.length, 0);
  }
}

/** A room's walls and light; `share` hears how much of them has come, from 0 to 1. */
export async function wallsAhead(part: TourPart, signal: AbortSignal, share: (share: number) => void) {
  let [got, all, known] = [0, 0, 0];
  const files = [addressOf(`${part.file}.json`), ...wallsOf(part)];
  await Promise.all(files.map((address) => toCache(address, signal, (more, size) => {
    got += more;
    all += size;
    if (!more) known += 1;
    if (known === files.length) share(Math.min(1, got / Math.max(1, all)));
  })));
}

export async function restAhead(part: TourPart, signal: AbortSignal) {
  const about = await (await fetch(addressOf(`${part.file}.json`), { signal })).json() as Spec;
  await Promise.all([...new Set(furnishingOf(part, about))].map((address) => toCache(address, signal)));
}

export function askForHall() {
  const read = async <T>(name: string) => JSON.parse(await (await ask(addressOf(name))).text()) as T;
  void (async () => {
    const { parts: [hall] } = await read<{ parts: TourPart[] }>('tour.json');
    const about = read<Spec>(`${hall.file}.json`);
    for (const address of wallsOf(hall)) void ask(address).catch(() => {});
    for (const address of furnishingOf(hall, await about)) void ask(address).catch(() => {});
  })().catch(() => {}); // the hall asks again itself, and says what is wrong
}
