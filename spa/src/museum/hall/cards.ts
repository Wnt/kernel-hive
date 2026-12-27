// The cards of a part's machines: printed when one comes in, let go of when one has left.
import type { Texture } from 'three';
import { drawCard, fontsReady, type Label } from './paper';
import { printCard, type HallMachine, type Place } from './place';

/** Prints the cards one at a time, the nearest first, until `over`. */
export async function printCards(
  { machines }: Place, labels: ReadonlyMap<string, Label>, color: string, far: (machine: HallMachine) => number,
  over: () => boolean, printed: () => void,
) {
  await fontsReady();
  for (const { id, card, open = [] } of [...machines].sort((a, b) => far(a) - far(b))) {
    const label = labels.get(id);
    if (!card || !label) continue;
    if (over()) return;
    printCard(card, drawCard(label, color, open.map(({ name }) => name)));
    printed();
    await new Promise((resolve) => { setTimeout(resolve, 50); });
  }
}

export function clearCards(place: Place | null) {
  for (const { card } of place?.machines ?? []) {
    if (!card) continue;
    (card.face.uniforms.map.value as Texture).dispose();
    printCard(card, null);
  }
}
