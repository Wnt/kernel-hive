import { useEffect, type RefObject } from 'react';
import type { RuntimeVMManifestEntry } from '../types';
import { bindingFromManifest } from '../three/archetypeRegistry';
import { onDrives } from '../three/streamClient/drives';
import { streamhostSignalFor } from '../three/streamSignal';
import type { Hall } from './hall/engine';
import { RoomDrives } from './drives/hear';
import { DRIVES_OF } from './drives/machines';
import { useMuseumSound } from './museumSound';

/** Lets one hear the disk drives of the machine one sits at or stands before, whoever uses it: they
 *  sound from their place in the machine, and only what the machine's session tells of is heard. */
export function useDriveSound({ hall, open, part, machines, vms }: {
  hall: RefObject<Hall | null>;
  /** The hall stands there, and its tab can be seen. */
  open: boolean;
  part: number;
  machines: { id: string }[];
  /** The stations this visitor may use. */
  vms: RuntimeVMManifestEntry[];
}) {
  const wanted = useMuseumSound();
  useEffect(() => {
    const touch = hall.current?.touch;
    const here = vms.filter(({ id }) => DRIVES_OF[id] && machines.some((machine) => machine.id === id));
    if (!open || !wanted || !touch || !here.length) return undefined;
    const room = new RoomDrives((station, drive) => touch.toMachine(part, station, drive));
    const deaf = here.map((vm) => onDrives(streamhostSignalFor(bindingFromManifest(vm)), (motions) => room.take(vm.id, motions)));
    const tell = (station: string, words: Parameters<NonNullable<typeof touch.onTell>>[1]) => room.tell(station, words);
    touch.onTell = tell;
    const press = () => room.press();
    if (navigator.userActivation?.hasBeenActive) press();
    const presses = ['pointerdown', 'pointerup', 'keydown'] as const;
    presses.forEach((name) => window.addEventListener(name, press, { capture: true, passive: true }));
    return () => {
      presses.forEach((name) => window.removeEventListener(name, press, { capture: true }));
      if (touch.onTell === tell) touch.onTell = null;
      deaf.forEach((stop) => stop());
      room.end();
    };
  }, [hall, machines, open, part, vms, wanted]);
}
