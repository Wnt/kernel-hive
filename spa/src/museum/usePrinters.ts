import { useCallback, useEffect, useMemo, useRef, useState, type RefObject } from 'react';
import { reach } from '../analytics';
import { createM477Hardware, type M477Hardware } from '../ui/device/hpm477/hardware';
import { previewOf } from '../ui/device/hpm477/scanner';
import { PRINTER_STATION } from '../ui/grid/printPlane';
import { finishedKeys, stageOf } from '../ui/print/printNotice';
import { watchPrints } from '../ui/print/printPoll';
import type { Hall } from './hall/engine';
import type { Scanned } from './hall/printer';
import type { Leaf } from './hall/sheet';
import { documentOf, jobOf, leafOf, onScanner, sheetsFrom, type Going } from './printouts';

/** After getting up from a machine its last print may still be on its way. */
const AFTER_MS = 60_000;
const NOTE_MS = 6000;
const BASE = `/mfp/${PRINTER_STATION}`;

/** A printer beside the machine it was printed from, and the jobs it came for. */
interface Guest { part: number; station: string; jobs: ReadonlySet<number> }
export interface HallPrinter {
  hardware: M477Hardware;
  /** The sheets in its bin, those on its table and what lies on the glass, as this visitor sees them. */
  sheets: () => { bin: Leaf[]; taken: Leaf[]; glass: Leaf[] };
  /** Shows them as they are now, such as after something was written on one. */
  tell: () => void;
  /** Lays a sheet on the glass or into the feeder, to be scanned on the side that is up; true as `pull` says it. */
  lay: (key: string, on: Scanned, side: number) => boolean;
  /** Takes what lies on the glass off it. */
  lift: () => void;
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
  const hardware = useMemo(() => createM477Hardware({ base: BASE }), []);
  const [guest, setGuest] = useState<Guest | null>(null);
  const [note, setNote] = useState('');
  const pulled = useRef(new Set<string>());
  /** Where a sheet is taken that the printer has not answered for yet. */
  const moving = useRef(new Map<string, Going>());
  const latest = useRef({ guest, nameOf });
  useEffect(() => { latest.current = { guest, nameOf }; });

  const sheets = useCallback(() => {
    const { guest: from, nameOf: name } = latest.current;
    const { listing } = hardware.sheets.snapshot();
    const { glass, feeder, library } = hardware.scanner.snapshot();
    const mine = from ? sheetsFrom(listing, from.station, from.jobs) : listing;
    const { on, other } = onScanner(listing, glass, feeder, moving.current);
    const ink = hall.current?.printers.ink;
    const leaves = (place: Scanned | 'bin' | 'pile', some = mine) => some
      .filter(({ key, inBin }) => (on.get(key) ?? (!pulled.current.has(key) && (from !== null || inBin) ? 'bin' : 'pile')) === place)
      .map((sheet) => leafOf(sheet, name, (url) => ink?.pageOf(url) ?? url));
    return { bin: leaves('bin'), taken: leaves('pile'), glass: other ? [documentOf(other, library, BASE)] : leaves('glass', listing) };
  }, [hall, hardware]);

  const at = guest?.part ?? part;
  const wanted = home || guest !== null;
  const tell = useCallback(() => {
    const machine = hall.current?.printer(at);
    if (!machine) return;
    const flags = hardware.snapshot();
    const { listing } = hardware.sheets.snapshot();
    const { feeder } = hardware.scanner.snapshot();
    const first = feeder[0]?.front;
    const { ink } = hall.current!.printers;
    if (listing.length) ink.keep(new Set(listing.flatMap(({ pages }) => pages.map(({ url }) => url))));
    void hall.current!.printers.wake(machine);
    hall.current!.printers.show(machine, { flags, ...sheets(), feeder: first ? previewOf(BASE, first) : null });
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

  /** Has it lie there at once, and back where it was if the printer will not have it. */
  const move = useCallback((key: string, to: Going, asked: Promise<boolean>) => {
    moving.current.set(key, to);
    tell();
    void asked.then((done) => {
      moving.current.delete(key);
      tell();
      if (!done) setNote(hardware.scanner.snapshot().error ?? 'The scanner is busy');
    });
  }, [hardware, tell]);

  const lay = useCallback((key: string, on: Scanned, side: number) => {
    const sheet = hardware.sheets.snapshot().listing.find((one) => one.key === key);
    const ink = hall.current?.printers.ink;
    if (!sheet || !ink) return false;
    // Taken off the scanner again it lies on the table.
    const last = sheets().bin.some((leaf) => leaf.key === key) && pull(key);
    const [up, down] = [side, 1 - side].map((i) => sheet.pages[i] && ink.marksOn(sheet.pages[i].url));
    if (up ?? down) move(key, on, hardware.scanner.lay(on, (up ?? down)!, up && down ? down : undefined));
    return last;
  }, [hall, hardware, move, pull, sheets]);

  const lift = useCallback(() => {
    const [there] = sheets().glass;
    if (there) move(there.key, 'pile', hardware.scanner.putOnGlass(null));
  }, [hardware, move, sheets]);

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

  const printer = useMemo((): HallPrinter => ({ hardware, sheets, tell, lay, lift, pull, take }), [hardware, lay, lift, pull, sheets, take, tell]);
  return { printer, note, forget };
}
