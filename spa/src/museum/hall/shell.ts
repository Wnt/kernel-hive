import type { Object3D, Scene } from 'three';
import type { Place } from './place';

/** Shows a room without its machines in place of the blank veil in its door: on a slow line one looks
 *  into the lit room meanwhile. Nobody enters it until `furnished` shows the machines, all at once. */
export function showShell(place: Place, veil: Object3D, scene: Scene, ready: () => Promise<void>, redraw: () => void) {
  const holders = place.machines.map(({ holder }) => holder).filter((holder) => holder.visible);
  let off = false;
  for (const holder of holders) holder.visible = false;
  const shown = ready().then(() => {
    if (off) return;
    scene.add(place.group);
    scene.remove(veil);
    redraw();
  });
  return {
    shown,
    furnished: () => { for (const holder of holders) holder.visible = true; },
    /** The machines did not come: the door is shut again, until the room is asked for anew. */
    undo: () => { off = true; scene.remove(place.group); scene.add(veil); redraw(); },
  };
}

/** From inside a room only that room and the aula can be seen. The others are hidden, those still without their
 *  machines too: the alcoves of one reach into those of the next. */
export function seenFrom(part: number, built: (Object3D | null)[]) {
  built.forEach((group, i) => { if (group) group.visible = part === 0 || i === 0 || i === part; });
}
