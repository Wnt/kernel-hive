import { useEffect, useRef, useState, useSyncExternalStore, type RefObject } from 'react';
import type { Hall } from '../hall/engine';
import { LEAN } from '../hall/lean';
import { MACHINE_PRINTERS } from '../hall/machinePrinters';
import { computer } from './computer';

export const BATCH_MACHINE = 'ibm7094';
const PRINTER = 'ibm716';
/** Metres within which it is switched on. It goes on running until one leaves its room. */
const NEAR = LEAN ? 5 : 14;
const LOOK_MS = 500;
const NOTE_MS = 8000;
const NOTE = MACHINE_PRINTERS.find(({ station }) => station === BATCH_MACHINE)!.notes[0];

/** Runs the IBM 7094 while a visitor is near it, and lays what it printed on its table. Tells whoever wrote a program of
 *  their own that it is there. */
export function useBatchMachine({ hall, open, desk, part, machines }: {
  hall: RefObject<Hall | null>;
  /** The hall stands there, and its tab can be seen. */
  open: boolean;
  /** One sits at the job desk, which says itself that a listing has come. */
  desk: boolean;
  part: number;
  machines: { id: string }[];
}): string {
  const here = open && machines.some(({ id }) => id === BATCH_MACHINE);
  useEffect(() => {
    if (!here) return undefined;
    const look = () => {
      const far = hall.current?.touch.toMachine(part, BATCH_MACHINE)?.far ?? Infinity;
      if (far > NEAR) return;
      window.clearInterval(timer);
      computer.start();
    };
    const timer = window.setInterval(look, LOOK_MS);
    return () => {
      window.clearInterval(timer);
      computer.stop();
    };
  }, [hall, here, part]);

  const { listing, paper } = useSyncExternalStore(computer.subscribe, computer.snapshot);
  useEffect(() => {
    if (open && paper) hall.current?.manuals.paperwork.show(PRINTER, 'log', paper, true);
  }, [hall, open, paper]);
  const [note, setNote] = useState('');
  const told = useRef(listing);
  const sits = useRef(desk);
  useEffect(() => { sits.current = desk; }, [desk]);
  useEffect(() => {
    if (!open || !listing) return undefined;
    hall.current?.manuals.paperwork.show(BATCH_MACHINE, listing.id, listing.text, true);
    if (told.current === listing || !listing.own) return undefined;
    told.current = listing;
    if (sits.current) return undefined;
    setNote(NOTE);
    const timer = window.setTimeout(() => setNote(''), NOTE_MS);
    return () => {
      window.clearTimeout(timer);
      setNote('');
    };
  }, [hall, listing, open]);
  return note;
}
