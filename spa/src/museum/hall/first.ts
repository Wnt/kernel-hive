// What the entrance hall is made of, asked for as soon as this code is there.
import { ask } from './ahead';
import { addressOf, addressOfPacked, addressOfPicture, pictureOf } from './files';
import { atlasOf, lightOf, type Spec, type TourPart } from './place';

export function askForHall() {
  const read = async <T>(name: string) => JSON.parse(await (await ask(addressOf(name))).text()) as T;
  void (async () => {
    const { parts: [hall] } = await read<{ parts: TourPart[] }>('tour.json');
    const about = read<Spec>(`${hall.file}.json`);
    for (const address of [
      addressOfPacked(`${hall.file}.bin`), addressOf(lightOf(hall)), addressOf(atlasOf(hall)),
    ]) void ask(address).catch(() => {});
    const { meshes, materials } = await about;
    const rest = [
      ...meshes.flatMap(({ material }) => materials[material].tex ?? []).map((tex) => addressOf(`tex/${tex}`)),
      ...hall.machines.flatMap(({ hq, with: joined = [] }) => (hq ? [hq, ...joined.map(({ model }) => model)] : []))
        .map((model) => addressOfPacked(`hq/${model}.far.glb`)),
      ...hall.machines.flatMap((machine) => (machine.hq && pictureOf(machine)) || []).map(addressOfPicture),
    ];
    for (const address of rest) void ask(address).catch(() => {});
  })().catch(() => {}); // the hall asks again itself, and says what is wrong
}
