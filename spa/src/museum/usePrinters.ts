import { useCallback, useEffect, useMemo, useRef, useState, type RefObject } from 'react';
import { reach } from '../analytics';
import { createM477Hardware, type M477Hardware } from '../ui/device/hpm477/hardware';
import type { Sheet } from '../ui/device/hpm477/sheets';
import { PRINTER_STATION } from '../ui/grid/printPlane';
import { finishedKeys, stageOf } from '../ui/print/printNotice';
import { watchPrints } from '../ui/print/printPoll';
import type { Hall } from './hall/engine';
import type { Leaf } from './hall/sheet';
import { jobOf, leafOf, sheetsFrom } from './printouts';

/** After getting up from a machine its last print may still be on its way. */
const AFTER_MS = 60_000;
const NOTE_MS = 6000;

/** A printer beside the machine it was printed from, and the jobs it came for. */
interface Guest { part: number; station: string; jobs: ReadonlySet<number> }
export interface HallPrinter {
  hardware: M477Hardware;
  /** The sheets in its bin and those on its table, as this visitor sees them. */
  sheets: () => { bin: Leaf[]; taken: Leaf[] };
  /** Draws one sheet out of the bin; true when that left the bin empty and the printer was told so. */
  pull: (key: string) => boolean;
  /** Takes the sheets out of the bin; the printer that came along keeps them to its visitor. */
  take: () => void;
}

/**
 * The office printer in the hall. The one in its own room shows what the printer
 * shows on its station page. When a machine one uses prints, another comes beside
 * it with the sheets printed there; it goes when one walks away.
 */
export function usePrinters({ hall, part, home, using, nameOf }: {
  hall: RefObject<Hall | null>;
  /** The part one is in. */
  part: number;
  /** The printer's own room is this one, and the visitor may use it. */
  home: boolean;
  /** The machine in use, when it prints and the visitor may use the printer. */
  using: { part: number; station: string } | null;
  nameOf: (station: string) => string | undefined;
}) {
  const hardware = useMemo(() => createM477Hardware({ base: `/mfp/${PRINTER_STATION}` }), []);
  const [guest, setGuest] = useState<Guest | null>(null);
  const [note, setNote] = useState('');
  const pulled = useRef(new Set<string>());
  const latest = useRef({ guest, nameOf });
  useEffect(() => { latest.current = { guest, nameOf }; });

  const sheets = useCallback(() => {
    const { guest: from, nameOf: name } = latest.current;
    const { listing } = hardware.sheets.snapshot();
    const mine = from ? sheetsFrom(listing, from.station, from.jobs) : listing;
    const inBin = ({ key, inBin: lies }: Sheet) => !pulled.current.has(key) && (from !== null || lies);
    const leaves = (some: Sheet[]) => some.map((sheet) => leafOf(sheet, name));
    return { bin: leaves(mine.filter(inBin)), taken: leaves(mine.filter((sheet) => !inBin(sheet))) };
  }, [hardware]);

  const at = guest?.part ?? part;
  const wanted = home || guest !== null;
  const tell = useCallback(() => {
    const machine = hall.current?.printer(at);
    if (!machine) return;
    const flags = hardware.snapshot();
    const { bin, taken } = sheets();
    const { glass, feeder, library } = hardware.scanner.snapshot();
    const document = library.find(({ name }) => name === feeder[0]?.front)?.preview ?? null;
    void hall.current!.printers.wake(machine);
    hall.current!.printers.show(machine, {
      flags: { ...flags, glassDoc: Boolean(flags.lidOpen && glass) }, bin, taken, feeder: document,
    });
  }, [at, hall, hardware, sheets]);
  useEffect(() => {
    if (!wanted) return undefined;
    const ends = [hardware, hardware.sheets, hardware.scanner, hardware.sound].map((port) => port.subscribe(tell));
    tell();
    return () => ends.forEach((end) => end());
  }, [guest, hardware, tell, wanted]);

  const take = useCallback(() => {
    if (!latest.current.guest) { hardware.act({ call: 'take' }); return; }
    for (const { key } of sheets().bin) pulled.current.add(key);
    tell();
  }, [hardware, sheets, tell]);

  const pull = useCallback((key: string) => {
    pulled.current.add(key);
    tell();
    // The printer itself knows no single sheets: its bin is empty once the last one is out.
    const last = !latest.current.guest && !sheets().bin.length;
    if (last) hardware.act({ call: 'take' });
    return last;
  }, [hardware, sheets, tell]);

  // --- what the machine in use prints ----------------------------------------------
  const [watched, setWatched] = useState(using);
  const [usedPart, usedStation] = [using?.part, using?.station];
  useEffect(() => {
    if (usedPart !== undefined && usedStation !== undefined) {
      setWatched((now) => (now?.part === usedPart && now.station === usedStation ? now : { part: usedPart, station: usedStation }));
      return undefined;
    }
    const timer = window.setTimeout(() => setWatched(null), AFTER_MS);
    return () => window.clearTimeout(timer);
  }, [usedPart, usedStation]);
  useEffect(() => {
    if (!watched) return undefined;
    const { part: from, station } = watched;
    const old = new Set<string>();
    const said = new Map<string, string>();
    const jobs = new Set<number>();
    let left = false;
    const stop = watchPrints(station, (answer, first) => {
      if (first) finishedKeys(answer).forEach((key) => old.add(key));
      for (const job of answer.jobs) {
        const stage = old.has(job.key) ? null : stageOf(job, answer.jammed);
        if (!stage || said.get(job.key) === stage) continue;
        const begins = !said.has(job.key);
        said.set(job.key, stage);
        const number = jobOf(job.key);
        if (number !== null) jobs.add(number);
        if (begins) reach('station.print.jobSeen');
        // Sent away while its sheets were still coming, it does not come back for them.
        const coming = begins ? hall.current?.bringPrinter(from, station, latest.current.nameOf(station) ?? station)
          : Promise.resolve(hall.current?.printers.beside === station);
        void coming?.then((came) => {
          if (left) return;
          if (came && begins) setGuest({ part: from, station, jobs: new Set(jobs) });
          const where = came ? 'the printer beside you' : 'the HP printer in its own room';
          setNote(stage === 'printing' ? `Printing on ${where}` : stage === 'printed' ? `Printed on ${where}` : `Paper jam in ${where}`);
        });
      }
    });
    return () => { left = true; stop(); };
  }, [hall, watched]);
  useEffect(() => {
    if (!note) return undefined;
    const timer = window.setTimeout(() => setNote(''), NOTE_MS);
    return () => window.clearTimeout(timer);
  }, [note]);

  /** The printer beside the machine has gone, or is sent away now. */
  const forget = useCallback(() => {
    hall.current?.printers.sendAway();
    pulled.current.clear();
    setGuest(null);
  }, [hall]);

  const printer = useMemo((): HallPrinter => ({ hardware, sheets, pull, take }), [hardware, pull, sheets, take]);
  return { printer, note, forget };
}
