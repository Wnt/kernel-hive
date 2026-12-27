import { useEffect, useRef, type RefObject } from 'react';
import type { RuntimeVMManifestEntry } from '../types';
import type { Hall } from './hall/engine';
import { hearMusic } from './hall/roomSound';

/** The machines that make music for the whole room, through something that stands beside them: an MT-32.
 *  The server must know them too (scripts/serve/station_sounds.py). */
const LOUD: ReadonlySet<string> = new Set(['atarist']);

/** Lets one hear such a machine of the room one is in, from where it stands, whoever plays it. Whoever sits at
 *  it hears it from its own stream; here it is silent then, and goes on without a gap when one gets up. */
export function useRoomSound({ hall, open, part, machines, vms, seat }: {
  hall: RefObject<Hall | null>;
  /** The hall stands there, and its tab can be seen. */
  open: boolean;
  part: number;
  machines: { id: string }[];
  /** The stations this visitor may use. */
  vms: RuntimeVMManifestEntry[];
  /** The station one sits at. */
  seat: string | null;
}) {
  const vm = vms.find(({ id }) => LOUD.has(id) && machines.some((machine) => machine.id === id));
  const sitting = useRef(seat);
  useEffect(() => { sitting.current = seat; });
  useEffect(() => {
    if (!open || !vm) return undefined;
    return hearMusic(vm, () => (sitting.current === vm.id ? null : hall.current?.touch.toMachine(part, vm.id) ?? null));
  }, [hall, open, part, vm]);
}
