import { useEffect, type RefObject } from 'react';
import type { Hall } from './hall/engine';
import { MACHINE_PRINTERS } from './hall/machinePrinters';
import { useMuseumSound } from './museumSound';
import { onPress } from './pressed';
import { RoomPrinters } from './printers/hear';

/** Lets everybody in the room hear the machines' own printers from where they stand, for as long as they print. */
export function usePrinterSound({ hall, open, machines }: {
  hall: RefObject<Hall | null>;
  /** The hall stands there, and its tab can be seen. */
  open: boolean;
  machines: { id: string }[];
}) {
  const wanted = useMuseumSound();
  useEffect(() => {
    const here = MACHINE_PRINTERS.filter(({ machine }) => machines.some(({ id }) => id === machine));
    if (!open || !wanted || !here.length) return undefined;
    const room = new RoomPrinters(here, (station) => {
      const at = hall.current?.manuals.paperwork.printing(station);
      return at ? hall.current!.touch.toPoint(at) : null;
    });
    const quiet = onPress(() => room.press());
    return () => { quiet(); room.end(); };
  }, [hall, machines, open, wanted]);
}
