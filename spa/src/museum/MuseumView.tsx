import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link, Navigate, useNavigate, useSearchParams } from 'react-router-dom';
import { useSession } from '../data/SessionContext';
import { useWalkinPlaneAvailable } from '../landing/heroAudience';
import { stationPath } from '../landing/stationUrl';
import { nowAt } from '../data/moved';
import { useMuseum } from '../state/store';
import type { RuntimeVMManifestEntry } from '../types';
import { deviceDrawingFor } from '../ui/device/deviceRegistry';
import ExhibitPoster from '../ui/ExhibitPoster';
import { mayDrive } from '../ui/grid/exhibitAccess';
import { PRINTER_STATION } from '../ui/grid/printPlane';
import { WALKIN_OS_IDS } from '../walkin/fixture';
import { forgetSpot, keepOnLeaving, keepSpot, keptSpot, searchAt } from './address';
import { brochureOf, exhibitRows, yearOn } from './exhibits';
import Finder from './Finder';
import JobDesk from './ibm7094/JobDesk';
import { BATCH_MACHINE, useBatchMachine } from './ibm7094/useBatchMachine';
import { Hall } from './hall/engine';
import { forgetAhead, onArriving } from './hall/ahead';
import { HallGone, HallMissing } from './hall/files';
import { askForHall } from './hall/first';
import { watchStation } from './hall/liveStream';
import type { Unit } from './hall/place';
import { loadTour, type Stop, type Thing, type Tour } from './hall/tour';
import { holdsProgram } from './buttonKeys';
import { did, hallOpened } from '../data/presence';
import { beginHallEpisode, endHallEpisode, noteHallApproach, noteHallOpen } from './hallEngagement';
import { advanceIntro, dropIntro, openIntro, showIntro } from './intro';
import { listenToHall, type Asked, type Controls } from './input';
import { keptWithout } from './keptWithout';
import ManualReader from './ManualReader';
import Carried, { LeftBehind } from './Carried';
import { keepWhatOneCarries } from './keptPocket';
import { pocket, type Printout } from './pocket';
import PrinterSeat from './PrinterSeat';
import Seat from './Seat';
import { renewPage, reportGone } from './staleHall';
import TakeApart from './TakeApart';
import ThumbStick from './ThumbStick';
import { useMachinePrints } from './useMachinePrints';
import { useSeatAddress, type Sits } from './useSeatAddress';
import { FULL, usePrinters } from './usePrinters';
import { useDriveSound } from './useDriveSound';
import { usePrinterSound } from './usePrinterSound';
import { useHush } from './museumSound';
import { useRoomSound } from './useRoomSound';
import VisitPanel from './VisitPanel';
import WalkinSeat from './WalkinSeat';
import { useWalked } from './walked';
import './museum.css';

// ============================================================================
//  /museum — the walkable museum
//  ---------------------------------------------------------------------------
//  An entrance hall and a room for each era. The building, where its machines
//  stand and the light on them are made in Blender (blender/halls) and fetched
//  from /hall/<version>/ (hall/files.ts). hall/engine.ts draws them and walks
//  the visitor. This component ties that to the lineup, the address bar, the
//  words on the page and the station whose picture runs on its own screen.
//
//  One always walks, as in a first-person game: with the mouse captured, or with
//  a thumb on the knob (input.ts). What is in the middle of the picture gets a
//  line round it, and a click or a tap opens it: a machine is sat down at
//  (Seat.tsx) and takes the mouse and the keys until one steps back, its card
//  opens to read, and the button on the card takes the machine apart
//  (TakeApart.tsx). Something to read lets go of the mouse, and closing it takes
//  hold again. So that the hall is seen, nothing is explained over the picture.
// ============================================================================

/** A machine is aimed at this long before a station's stream is opened. */
const DWELL_MS = 1200;
const ENTRANCE = 'aula';
/** Of the wait for the hall, how much goes by while its files come; the rest builds it from them. */
const COMING = 0.9;

// Before anything is drawn: this code is fetched only for somebody on the way in.
askForHall();

export default function MuseumView() {
  // The ANNOUNCED lineup only: a soft-hidden station is not shown.
  const lineup = useMuseum((state) => state.listedVms);
  const listed = useMemo(() => new Set(lineup.map(({ id }) => id)), [lineup]);
  const [tour, setTour] = useState<Tour | null>(null);
  const [error, setError] = useState<unknown>(null);
  const fail = useCallback((reason: unknown) => {
    if (!(reason instanceof HallGone && renewPage(reason))) setError(reason);
  }, []);
  useEffect(() => {
    beginHallEpisode();
    showIntro();
    onArriving((share) => advanceIntro(share * COMING));
    return () => {
      onArriving(null);
      forgetAhead();
      dropIntro();
      endHallEpisode();
    };
  }, []);
  useEffect(() => {
    if (!listed.size) return undefined;
    let left = false;
    loadTour(listed).then(
      (loaded) => { if (!left) setTour(loaded); },
      (reason: unknown) => { if (!left) fail(reason); },
    );
    return () => { left = true; };
  }, [fail, listed]);
  if (error) return <Closed error={error} />;
  if (!tour) return null; // the intro plays
  return <Visit tour={tour} onError={fail} />;
}

function Closed({ error }: { error: unknown }) {
  useEffect(dropIntro, []);
  // Nothing that a reload would mend: the same machines are on the 2D page.
  if (error instanceof HallMissing) return <Navigate to="/grid" replace />;
  return (
    <div className="grid-empty museum-closed" role="alert">
      <p>The 3D museum did not load. Reload the page to try again.</p>
      <Link to="/grid">Go to the grid</Link>
    </div>
  );
}

const machineOf = (tour: Tour, station: string | null) =>
  tour.parts.flatMap(({ machines }) => machines).find(({ id }) => id === station);
/** The computer a station's system runs on here, as its exact model says. */
const hardwareOf = (tour: Tour, station: string) => machineOf(tour, station)?.machine;

function Visit({ tour, onError }: {
  tour: Tour;
  onError: (error: unknown) => void;
}) {
  const stations = useMuseum((state) => state.listedVms);
  const lineup = useMemo(() => [...stations, ...exhibitRows(tour)], [stations, tour]);
  const { role, closed } = useSession();
  /** The same visitors use a machine here as on its own page. */
  const drives = (one: RuntimeVMManifestEntry | undefined) => one !== undefined && mayDrive(role, one.transport);
  /** The others may use a copy of some, and read about the rest. */
  const stranger = role === 'walkin' || role === 'anon';
  const copies = useWalkinPlaneAvailable(role === 'anon') && stranger;
  const borrows = (id: string) => copies && !closed?.[id] && WALKIN_OS_IDS.some((one) => one === id);
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const { stops } = tour;
  const canvas = useRef<HTMLCanvasElement>(null);
  const hall = useRef<Hall | null>(null);
  const controls = useRef<Controls | null>(null);
  const [open, setOpen] = useState(false);
  /** Counts the times the graphics card lost the hall. */
  const [lost, setLost] = useState(0);
  const [state, setState] = useState({ part: 0, arrived: false, waiting: false });
  const [held, setHeld] = useState(false);
  const [thing, setThing] = useState<Thing | null>(null);
  /** Another tab lies over the page, and stops the picture of the machine one looks at. */
  const [hidden, setHidden] = useState(document.hidden);
  useEffect(() => {
    const look = () => setHidden(document.hidden);
    document.addEventListener('visibilitychange', look);
    return () => document.removeEventListener('visibilitychange', look);
  }, []);
  /** The station whose card is open to read. */
  const [reading, setReading] = useState<string | null>(null);
  /** The room whose machines the finder shows; null while it is closed. */
  const [listed, setListed] = useState<number | null>(null);
  /** One chooses or writes a job for the machine that runs them one after another. */
  const [jobs, setJobs] = useState(false);
  /** The machine being taken apart. */
  const [apart, setApart] = useState<{ part: number; station: string; unit: Unit } | null>(null);
  /** The machine being used, and what on it one clicked to sit down there. */
  const [seat, setSeat] = useState<{ part: number; station: string; press?: string } | null>(null);
  /** The paper guide being read, a machine's printout, or one that the visitor carries. */
  const [manual, setManual] = useState<{ part: number; station: string; printed: boolean; carried?: Printout } | null>(null);
  const seatVm = lineup.find(({ id }) => id === seat?.station);
  const printerVm = lineup.find(({ id }) => id === PRINTER_STATION);
  const nameOf = useCallback((id: string) => lineup.find((one) => one.id === id)?.displayName, [lineup]);
  const { printer, note, forget } = usePrinters({
    hall,
    part: state.part,
    home: open && drives(printerVm) && tour.parts[state.part].machines.some(({ id }) => id === PRINTER_STATION),
    using: seat && seatVm?.print === 'client' && drives(printerVm) ? seat : null,
    nameOf,
  });
  const mine = useMemo(() => lineup.filter((one) => mayDrive(role, one.transport)), [lineup, role]);
  const { machines } = tour.parts[state.part];
  useHush();
  useRoomSound({ hall, open: open && !hidden, part: state.part, machines, seat: seat?.station ?? null, vms: mine });
  useDriveSound({ hall, open: open && !hidden, part: state.part, machines, vms: mine });
  usePrinterSound({ hall, open: open && !hidden, part: state.part, machines });
  const paper = useMachinePrints({ hall, open, machines: tour.parts[state.part].machines, using: seat?.station ?? null });
  const told = useBatchMachine({ hall, open: open && !hidden, desk: jobs, part: state.part, machines });
  const printerLeft = useRef(forget);
  useEffect(() => { printerLeft.current = forget; });
  // The mouse was captured when something was opened, so closing it takes it back.
  const resume = useRef(false);

  // The address bar is the source of truth, so reload and Back land on the spot.
  const wanted = nowAt(params.get('at') ?? ENTRANCE);
  const stop = stops.find(({ key }) => key === wanted)
    ?? stops.find(({ station }) => station === wanted) ?? stops[0];
  const first = useRef(stop);
  const walked = useRef(stop);

  useEffect(() => {
    const labels = new Map(lineup.map((vm) => [vm.id, {
      name: vm.displayName, year: yearOn(vm), sorted: vm.era_year, machine: hardwareOf(tour, vm.id), blurb: vm.blurb,
    }]));
    let made: Hall;
    /** Where the visitor is, which the address does not tell of one who walks. */
    let room: string | undefined;
    let part = -1; // nowhere yet
    const keep = () => { if (part >= 0) keepSpot(made.visitor, part); };
    const drawn = canvas.current!;
    const anew = () => {
      keep();
      setApart(null);
      setJobs(false);
      setSeat(null);
      setManual(null);
      first.current = walked.current;
      setLost((times) => times + 1);
    };
    try {
      made = new Hall(drawn, tour, labels, {
        onMove: (now) => {
          setState(now);
          part = now.part;
          room = now.part ? `room:${now.part}` : undefined;
        },
        onThing: setThing,
        onError: (error) => {
          console.warn('[museum]', error);
          // Not under the hands of somebody who uses a machine.
          if (!(error instanceof HallGone)) return;
          if (hall.current?.away) reportGone(error);
          else renewPage(error, room);
        },
        onPrinterLeft: () => printerLeft.current(),
        onLost: anew,
      });
    } catch (error) {
      console.warn('[museum]', error);
      onError(new HallMissing('this browser draws no 3D'));
      return undefined;
    }
    hall.current = made;
    // The same handle check.mjs takes the tour with.
    if (import.meta.env.DEV || import.meta.env.VITE_HALL_BASE) Object.assign(window, { __museumHall: made });
    showIntro(); // again, if the graphics card lost the hall
    made.open(keptSpot(made.ground) ?? first.current).then(() => { setOpen(true); openIntro(); hallOpened(); }, onError);
    const endKeeping = keepOnLeaving(keep); // before the hall goes
    const release = keptWithout(() => {
      hall.current = null;
      made.dispose();
      Object.assign(drawn, { width: 1, height: 1 });
    }, anew);
    return () => {
      hall.current = null;
      endKeeping();
      setOpen(false);
      setThing(null); // a new hall tells only of what one looks at there
      if (release()) made.dispose();
    };
  }, [lineup, lost, onError, tour]);

  // A visitor's copy has no line to the museum's telephone exchange: the pages about it are left out.
  useEffect(() => {
    if (open && hall.current) hall.current.manuals.line = !stranger;
  }, [open, stranger]);

  useEffect(() => {
    if (!open || walked.current === stop) return;
    walked.current = stop;
    hall.current?.go(stop);
  }, [open, stop]);

  const letGo = useCallback(() => {
    if (controls.current?.release()) resume.current = true;
  }, []);
  const go = useCallback((next: Stop) => {
    resume.current = false;
    controls.current?.release();
    setApart(null);
    setJobs(false);
    setSeat(null);
    setManual(null);
    // After a walk about the address may not change at all.
    if (walked.current === next) hall.current?.go(next);
    setParams((current) => {
      const updated = new URLSearchParams(searchAt(current.toString(), next.key));
      if (next.key === ENTRANCE) updated.delete('at');
      return updated;
    }, { replace: true });
  }, [setParams]);
  const read = useCallback((station: string) => { letGo(); setJobs(false); setReading(station); }, [letGo]);
  const showList = useCallback((part: number) => { did('find'); letGo(); setJobs(false); setListed(part); }, [letGo]);
  const showJobs = useCallback(() => { letGo(); setListed(null); setReading(null); setJobs(true); }, [letGo]);
  const close = useCallback(() => {
    setReading(null);
    setListed(null);
    setJobs(false);
    setApart(null);
    if (resume.current) controls.current?.capture();
    resume.current = false;
  }, []);
  const enter = useCallback((station: string) => {
    // Before the navigate: it unmounts the museum, and the episode has to know
    // the machine was opened before it settles its counts.
    noteHallOpen(station);
    // Coming back, one stands at the machine one used.
    const at = stops.find((one) => one.station === station && one.part) ?? stops.find((one) => one.station === station);
    if (at && at.station !== stop.station) navigate(`?at=${at.key}`, { replace: true });
    forgetSpot();
    const page = !stranger ? `/os/${station}` : role === 'anon' ? stationPath(station) : `/walkin/play/${station}`;
    navigate(page, { state: { fromMuseum: true } });
  }, [navigate, role, stop, stops, stranger]);
  /** Loads the page again for a visitor who now has an account, at the machine they were at. */
  const comeBack = (station: string) => {
    const at = stops.find((one) => one.station === station && one.part === state.part);
    const query = new URLSearchParams(window.location.search);
    if (at) query.set('at', at.key);
    window.location.assign(`${window.location.pathname}?${query}`);
  };

  const up = useRef(() => {});
  /** Gets up from a machine or puts a guide down, back to where one stood. */
  const rise = useCallback((byKey: boolean) => {
    setSeat(null);
    up.current();
    setManual(null);
    if (!resume.current) return;
    resume.current = false;
    const capture = () => controls.current?.capture();
    // Escape is still down, and would let go of the mouse again.
    if (byKey) window.addEventListener('keyup', capture, { once: true });
    else capture();
  }, []);

  const seen = open && thing && thing.kind !== 'board' ? thing : null;
  const station = seen?.station ?? null;
  const part = seen?.part ?? 0;
  /** Whether a machine's screen and keys are enough to use it where it stands. */
  const sits = (id: string, at: number): Sits => {
    const wantedVm = lineup.find((one) => one.id === id);
    if (id === BATCH_MACHINE || (!borrows(id) && (!drives(wantedVm) || wantedVm?.transport !== 'streamhost'))) return 'never';
    // A machine with a drawing is used by the keys on its model, if it has them; the printer by its parts.
    const drawing = deviceDrawingFor(id);
    const keyed = drawing !== null && !drawing.parts;
    return hall.current?.usable(at, id, keyed) ? 'now' : keyed ? 'soon' : 'never';
  };
  /** Uses a machine where it stands, or on its own page. */
  const sitAt = (id: string, press?: string, at = state.part) => {
    if (id === BATCH_MACHINE) { did('sit', id); showJobs(); return; }
    if (!borrows(id) && !drives(lineup.find((one) => one.id === id))) { read(id); return; }
    if (sits(id, at) !== 'now') { enter(id); return; }
    noteHallOpen(id);
    did('sit', id);
    letGo();
    setReading(null);
    setListed(null);
    (document.activeElement as HTMLElement | null)?.blur();
    setSeat({ part: at, station: id, press });
    satDown(at, id);
  };
  const { satDown, gotUp } = useSeatAddress({
    hall, open, stop, stops, walked, seat, sits,
    sit: (id, at) => sitAt(id, undefined, at),
    // Back is no click, which the mouse is only captured after.
    stand: () => { resume.current = false; setSeat(null); },
  });
  useEffect(() => { up.current = gotUp; });
  const takeApart = (one: { part: number; station: string }, unit: Unit) => {
    did('apart', one.station);
    letGo();
    setListed(null);
    setJobs(false);
    setApart({ part: one.part, station: one.station, unit });
  };
  useEffect(keepWhatOneCarries, []);
  const readCarried = (carried: Printout) => {
    letGo();
    setListed(null);
    setJobs(false);
    setManual({ part: state.part, station: '', printed: false, carried });
  };
  const seated = seat !== null || manual !== null;
  const page: Asked = {
    reading: reading !== null,
    apart: apart !== null,
    seated,
    home: () => go(stops[0]),
    open: (chosen) => {
      if (chosen.kind === 'board') showList(chosen.part);
      else if (chosen.kind === 'away') forget();
      else if (chosen.kind === 'part') {
        hall.current?.touch.click(chosen.part, chosen.station, chosen.id);
        if (holdsProgram(chosen.station, chosen.id)) sitAt(chosen.station, chosen.id);
      }
      else if (chosen.kind === 'card') read(chosen.station);
      else if (chosen.kind === 'manual' || chosen.kind === 'paper') {
        const printed = chosen.kind === 'paper';
        if (!printed) did('guide', chosen.station);
        letGo();
        setListed(null);
        setJobs(false);
        setManual({ part: chosen.part, station: chosen.station, printed });
      }
      else if (chosen.kind === 'apart') takeApart(chosen, chosen.unit);
      else sitAt(chosen.station);
    },
    read,
    takeApart: (chosen) => {
      if (!chosen || chosen.kind === 'board') return;
      const unit = chosen.kind === 'apart' ? chosen.unit : machineOf(tour, chosen.station)?.open?.[0];
      if (unit) takeApart(chosen, unit);
    },
    list: () => { if (listed === null) showList(state.part); else close(); },
    carried: (number) => {
      const printout = pocket.snapshot()[number - 1];
      if (printout) readCarried(printout);
    },
    escape: () => { if (listed !== null || jobs || apart || reading !== null) close(); },
    onCapture: (now) => {
      setHeld(now);
      if (!now) return;
      // With the mouse captured a list or a page could not be clicked, and nothing is left to give it back to.
      resume.current = false;
      setListed(null);
      setJobs(false);
      setReading(null);
    },
  };
  const latest = useRef(page);
  useEffect(() => { latest.current = page; });
  useEffect(() => {
    if (!open || !canvas.current || !hall.current) return undefined;
    const made = listenToHall(canvas.current, hall.current, () => latest.current);
    controls.current = made;
    return () => {
      controls.current = null;
      made.stop();
    };
  }, [open]);

  const vm = lineup.find(({ id }) => id === station);
  const watched = drives(vm);
  useEffect(() => {
    // Sitting at a machine one has its stream already.
    if (!vm || !watched || seated || hidden) return undefined;
    let end = () => {};
    const timer = window.setTimeout(() => {
      noteHallApproach(vm.id);
      did('look', vm.id);
      end = watchStation(vm, {
        onPicture: (picture) => hall.current?.show(part, vm.id, picture),
        onFrame: () => hall.current?.redraw(),
        onWords: (words) => hall.current?.touch.tell(part, vm.id, words),
      });
    }, DWELL_MS);
    return () => {
      window.clearTimeout(timer);
      end();
    };
  }, [hidden, part, seated, vm, watched]);

  const apartName = lineup.find(({ id }) => id === apart?.station)?.displayName ?? '';
  const readVm = lineup.find(({ id }) => id === reading);
  const where = useCallback(() => hall.current?.visitor ?? null, []);
  useWalked(where, open, tour.parts[state.part].label);
  const seenName = lineup.find(({ id }) => id === station)?.displayName ?? '';
  const units = thing?.kind === 'apart' ? machineOf(tour, thing.station)?.open?.length ?? 0 : 0;
  const button = thing?.kind !== 'apart' ? null : units > 1 ? `Take apart: ${thing.unit.name}` : 'Take it apart';
  const words = !open || !thing ? '' : thing.kind === 'board' ? `Machines in ${tour.parts[thing.part].label}`
    : thing.kind === 'card' ? `Read about ${seenName}` : thing.kind === 'manual' ? `How to use ${seenName}` : thing.kind === 'paper' ? 'Read the printout'
      : thing.kind === 'part' ? thing.name : thing.kind === 'apart' ? `Take ${seenName} apart` : thing.kind === 'away' ? 'Take this printer away'
        : station === BATCH_MACHINE ? `Give ${seenName} a job` : seenName;
  return (
    <div className={`museum${open ? '' : ' is-opening'}${held ? ' is-held' : ''}${apart ? ' is-apart' : ''}${seated ? ' is-seated' : ''}`}>
      <canvas ref={canvas} aria-label="3D view of the museum" style={{ cursor: thing && !seated ? 'pointer' : undefined }} />
      <VisitPanel
        tour={tour}
        part={state.part}
        walking={open && !state.arrived}
        held={held}
        aimed={thing !== null}
        button={button}
        words={words}
        door={role === 'anon' ? 'Sign in' : role === 'walkin' ? 'Your account' : null}
        where={where}
        onFind={page.list}
        onGo={go}
      />
      {listed !== null && (
        <Finder
          tour={tour}
          lineup={lineup}
          part={listed}
          here={station}
          onRoom={(next) => {
            setListed(next.part);
            go(next);
          }}
          onGo={(next) => {
            // Enter is for the machine now, not for the list again.
            (document.activeElement as HTMLElement | null)?.blur();
            // On a small screen the list would hide the machine one chose.
            if (window.innerWidth < 760) setListed(null);
            go(next);
          }}
          onElsewhere={(id) => sitAt(id)}
          onClose={close}
        />
      )}
      {jobs && (
        <JobDesk
          onRead={() => page.open({ kind: 'paper', part: state.part, station: BATCH_MACHINE })}
          onAbout={() => read(BATCH_MACHINE)}
          onClose={close}
        />
      )}
      {/* The thumb may still be on it when another finger opens something. */}
      <ThumbStick onPush={(push) => hall.current?.push(seated || apart || reading !== null ? { ahead: 0, right: 0, run: false } : push)} />
      {apart && hall.current && (
        <TakeApart
          key={`${apart.part}/${apart.station}/${apart.unit.unit}`}
          hall={hall.current}
          part={apart.part}
          station={apart.station}
          name={apartName}
          unit={apart.unit}
          onClose={close}
        />
      )}
      {manual && hall.current && canvas.current && (
        <ManualReader
          hall={hall.current}
          canvas={canvas.current}
          part={manual.part}
          station={manual.station}
          printed={manual.printed}
          carried={manual.carried}
          onLeft={printer.leave}
          onFull={() => printer.say(FULL)}
          onLeave={rise}
        />
      )}
      {open && !seated && !apart && reading === null && listed === null && !jobs && <Carried onOpen={readCarried} />}
      {note || paper || told ? <p className="museum-pill is-low" role="status">{note || paper || told}</p> : <LeftBehind />}
      {seat && seatVm?.id === PRINTER_STATION && hall.current && canvas.current && (
        <PrinterSeat
          hall={hall.current}
          canvas={canvas.current}
          part={seat.part}
          vm={seatVm}
          printer={printer}
          onLeave={rise}
          onFull={() => enter(seatVm.id)}
          onAway={() => { rise(false); forget(); }}
        />
      )}
      {seat && seatVm && borrows(seatVm.id) && hall.current && canvas.current && (
        <WalkinSeat
          key={seatVm.id}
          hall={hall.current}
          canvas={canvas.current}
          part={seat.part}
          vm={seatVm}
          onLeave={rise}
          onFull={() => enter(seatVm.id)}
          onAccount={() => comeBack(seatVm.id)}
        />
      )}
      {seat && seatVm && drives(seatVm) && seatVm.id !== PRINTER_STATION && hall.current && canvas.current && (
        <Seat
          key={seatVm.id}
          hall={hall.current}
          canvas={canvas.current}
          part={seat.part}
          vm={seatVm}
          press={seat.press}
          onLeave={rise}
          onFull={() => enter(seatVm.id)}
        />
      )}
      {readVm && (
        <ExhibitPoster
          osId={readVm.id}
          vm={readVm}
          machine={hardwareOf(tour, readVm.id)}
          brochure={brochureOf(readVm)}
          onUse={drives(readVm) || borrows(readVm.id) || readVm.id === BATCH_MACHINE ? () => sitAt(readVm.id) : undefined}
          onClose={close}
        />
      )}
    </div>
  );
}
