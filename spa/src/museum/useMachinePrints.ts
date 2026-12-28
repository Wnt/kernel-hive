import { useEffect, useMemo, useState, type RefObject } from 'react';
import type { Hall } from './hall/engine';
import { MACHINE_PRINTERS, type MachinePrinter } from './hall/machinePrinters';
import type { Printout } from './hall/paperwork';

const POLL_MS = 3000;
const NOTE_MS = 8000;
/** Pages of one printout that are fetched. */
const PAGES = 12;

interface Listed { id: string; pages?: number }
const pictured = async (file: Blob) => ({ file, picture: await createImageBitmap(file) });

/** Watches what the machines of a room print while one is in it, and lays it in their printers. Tells
 *  whoever sits at one of them when a printout has come. */
export function useMachinePrints({ hall, open, machines, using }: {
  hall: RefObject<Hall | null>;
  open: boolean;
  /** Those of the room one is in: the same list as long as it is the same room. */
  machines: { id: string }[];
  /** The station one sits at. */
  using: string | null;
}): string {
  const [printed, setPrinted] = useState<{ id: string; by: MachinePrinter } | null>(null);
  const here = useMemo(() => MACHINE_PRINTERS.filter(({ kind, machine }) => kind !== 'desk' && machines.some(({ id }) => id === machine)), [machines]);
  useEffect(() => {
    if (!open || !here.length) return undefined;
    let timer = 0;
    const ending = new AbortController();
    /** What was seen last of each; one that is closed to this visitor is never asked again. */
    const shown = new Map<MachinePrinter, string | null>();
    const closed = new Set<MachinePrinter>();
    const ask = (address: string, cache: RequestCache) => (
      fetch(address, { credentials: 'same-origin', cache, signal: ending.signal }));
    const get = async (address: string) => {
      const answer = await ask(address, 'default');
      if (!answer.ok) throw new Error(`${address}: ${answer.status}`);
      return answer;
    };
    const look = async (printer: MachinePrinter) => {
      const { station } = printer;
      const address = `/prints/${station}`;
      const answer = await ask(address, 'no-store');
      if ([401, 403, 404, 423].includes(answer.status)) { closed.add(printer); return; }
      if (!answer.ok) return;
      const { prints } = await answer.json() as { prints: Listed[] };
      const last = prints[prints.length - 1];
      const before = shown.get(printer);
      if (!last) {
        if (before) hall.current?.manuals.paperwork.clear(station);
        shown.set(printer, null);
        return;
      }
      if (last.id === before) return;
      const paper: Printout = last.pages === undefined ? await (await get(`${address}/${last.id}`)).text()
        : await Promise.all(Array.from({ length: Math.min(PAGES, last.pages) }, async (_, i) => (
          pictured(await (await get(`${address}/${last.id}/${i + 1}`)).blob()))));
      if (ending.signal.aborted) return;
      hall.current?.manuals.paperwork.show(station, last.id, paper, before !== undefined);
      if (before !== undefined) setPrinted({ id: last.id, by: printer });
      shown.set(printer, last.id);
    };
    const round = async () => {
      if (document.visibilityState === 'visible') {
        for (const printer of here) {
          if (!closed.has(printer)) await look(printer).catch(() => { /* offline for a moment, or the room was left */ });
        }
      }
      if (!ending.signal.aborted) timer = window.setTimeout(() => void round(), POLL_MS);
    };
    void round();
    return () => { ending.abort(); window.clearTimeout(timer); };
  }, [hall, here, open]);
  useEffect(() => {
    if (!printed) return undefined;
    const timer = window.setTimeout(() => setPrinted(null), NOTE_MS);
    return () => window.clearTimeout(timer);
  }, [printed]);
  return printed ? printed.by.notes[using !== null && printed.by.users.includes(using) ? 0 : 1] : '';
}
