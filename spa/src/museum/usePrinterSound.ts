import { useEffect, type RefObject } from 'react';
import type { Hall } from './hall/engine';
import { MACHINE_PRINTERS } from './hall/machinePrinters';
import type { Teller } from './hall/touch';
import { useMuseumSound } from './museumSound';
import { onPress } from './pressed';
import { RoomPrinters } from './printers/hear';
import { TYPEWRITERS } from './printers/typewriter';

/** Lets everybody in the room hear the machines' own printers from where they stand, for as long as they print. */
export function usePrinterSound({ hall, open, part, machines }: {
  hall: RefObject<Hall | null>;
  /** The hall stands there, and its tab can be seen. */
  open: boolean;
  part: number;
  machines: { id: string }[];
}) {
  const wanted = useMuseumSound();
  useEffect(() => {
    const here = MACHINE_PRINTERS.filter(({ machine }) => machines.some(({ id }) => id === machine));
    const touch = hall.current?.touch;
    if (!open || !wanted || !touch || !(here.length || machines.some(({ id }) => TYPEWRITERS[id]))) return undefined;
    const room = new RoomPrinters(here, (station) => {
      const at = hall.current?.manuals.paperwork.printing(station);
      return at ? touch.toPoint(at) : null;
    }, (station) => touch.toMachine(part, station));
    const tell: Teller = (station, words) => room.tell(station, words);
    touch.tellers.add(tell);
    const quiet = onPress(() => room.press());
    return () => { quiet(); touch.tellers.delete(tell); room.end(); };
  }, [hall, machines, open, part, wanted]);
}
