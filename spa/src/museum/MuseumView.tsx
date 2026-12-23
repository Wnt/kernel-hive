import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import { useSession } from '../data/SessionContext';
import { useMuseum } from '../state/store';
import { deviceDrawingFor } from '../ui/device/deviceRegistry';
import ExhibitPoster from '../ui/ExhibitPoster';
import { mayDrive } from '../ui/grid/exhibitAccess';
import { brochureOf, exhibitRows } from './exhibits';
import { Hall, loadTour, type Stop, type Thing, type Tour } from './hall/engine';
import { HallMissing } from './hall/files';
import { watchStation } from './hall/liveStream';
import { beginHallEpisode, endHallEpisode, noteHallApproach, noteHallOpen } from './hallEngagement';
import { listenToHall, type Asked, type Controls } from './input';
import RoomList from './RoomList';
import Seat from './Seat';
import TakeApart from './TakeApart';
import ThumbStick from './ThumbStick';
import VisitPanel from './VisitPanel';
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
//  One is either on the guided TOUR, from stop to stop with the mouse free, or
//  FREE to walk about as in a first-person game, with the mouse captured
//  (input.ts). Something to read lets go of the mouse, and closing it takes
//  hold again. A click on a machine sits down at it (Seat.tsx): it fills the
//  picture and takes the mouse and the keys until one steps back.
// ============================================================================

/** The visitor stands still this long before a station's stream is opened. */
const DWELL_MS = 1200;
const ENTRANCE = 'aula';

export default function MuseumView() {
  // The ANNOUNCED lineup only: a soft-hidden station is not shown.
  const lineup = useMuseum((state) => state.listedVms);
  const listed = useMemo(() => new Set(lineup.map(({ id }) => id)), [lineup]);
  const [tour, setTour] = useState<Tour | null>(null);
  const [error, setError] = useState<unknown>(null);
  useEffect(() => {
    beginHallEpisode();
    return endHallEpisode;
  }, []);
  useEffect(() => {
    if (!listed.size) return undefined;
    let left = false;
    loadTour(listed).then(
      (loaded) => { if (!left) setTour(loaded); },
      (reason: unknown) => { if (!left) setError(reason); },
    );
    return () => { left = true; };
  }, [listed]);
  if (error) return <Closed error={error} />;
  if (!tour) return <div className="grid-empty">Opening the museum…</div>;
  return <Visit tour={tour} onError={setError} />;
}

function Closed({ error }: { error: unknown }) {
  return (
    <div className="grid-empty museum-closed" role="alert">
      <p>
        {error instanceof HallMissing
          ? 'The 3D museum is not set up on this server. Every machine is still in the grid.'
          : 'The 3D museum did not load. Reload the page to try again.'}
      </p>
      <Link to="/">Go to the grid</Link>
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
  const { role } = useSession();
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const { stops } = tour;
  const canvas = useRef<HTMLCanvasElement>(null);
  const hall = useRef<Hall | null>(null);
  const controls = useRef<Controls | null>(null);
  const [open, setOpen] = useState(false);
  const [state, setState] = useState({ part: 0, arrived: false, waiting: false });
  const [free, setFree] = useState(false);
  const [mouse, setMouse] = useState<'held' | 'free' | 'refused'>('free');
  const [thing, setThing] = useState<Thing | null>(null);
  /** The station whose card is open to read. */
  const [reading, setReading] = useState<string | null>(null);
  /** The room whose list of machines is open. */
  const [listed, setListed] = useState<number | null>(null);
  /** The machine being taken apart. */
  const [apart, setApart] = useState<{ part: number; station: string } | null>(null);
  /** The machine being used. */
  const [seat, setSeat] = useState<{ part: number; station: string } | null>(null);
  const [planOpen, setPlanOpen] = useState(() => window.innerWidth >= 1000);
  // The mouse was captured when something was opened, so closing it takes it back.
  const resume = useRef(false);
  const planHeld = useRef(false);

  // The address bar is the source of truth, so reload and Back land on the spot.
  const wanted = params.get('at') ?? ENTRANCE;
  const stop = stops.find(({ key }) => key === wanted)
    ?? stops.find(({ station }) => station === wanted) ?? stops[0];
  const first = useRef(stop);

  useEffect(() => {
    const labels = new Map(lineup.map((vm) => [vm.id, {
      name: vm.displayName, year: vm.era_year ?? vm.year, machine: hardwareOf(tour, vm.id), blurb: vm.blurb,
    }]));
    const made = new Hall(canvas.current!, tour, labels, {
      onMove: setState, onThing: setThing, onError: (error) => console.warn('[museum]', error),
    });
    hall.current = made;
    // The same handle check.mjs takes the tour with.
    if (import.meta.env.DEV || import.meta.env.VITE_HALL_BASE) Object.assign(window, { __museumHall: made });
    made.open(first.current).then(() => setOpen(true), onError);
    return () => {
      hall.current = null;
      setOpen(false);
      made.dispose();
    };
  }, [lineup, onError, tour]);

  const walked = useRef(first.current);
  useEffect(() => {
    if (!open || walked.current === stop) return;
    walked.current = stop;
    hall.current?.go(stop);
  }, [open, stop]);

  const letGo = useCallback(() => {
    if (controls.current?.release()) resume.current = true;
  }, []);
  const toTour = useCallback(() => {
    resume.current = false;
    controls.current?.release();
    setFree(false);
    if (hall.current) hall.current.free = false;
  }, []);
  const go = useCallback((next: Stop) => {
    toTour();
    setApart(null);
    setSeat(null);
    // Coming back from a walk of one's own the address may not change at all.
    if (walked.current === next) hall.current?.go(next);
    setParams((current) => {
      const updated = new URLSearchParams(current);
      if (next.key === ENTRANCE) updated.delete('at');
      else updated.set('at', next.key);
      return updated;
    }, { replace: true });
  }, [setParams, toTour]);
  const step = useCallback((by: 1 | -1) => {
    go(stops[(stops.indexOf(stop) + by + stops.length) % stops.length]);
  }, [go, stop, stops]);
  const wander = useCallback(() => {
    setFree(true);
    hall.current?.wander();
    // The keys belong to the feet now, not to the button pressed last.
    (document.activeElement as HTMLElement | null)?.blur();
  }, []);
  const read = useCallback((station: string) => { letGo(); setReading(station); }, [letGo]);
  const showList = useCallback((part: number) => { letGo(); setListed(part); }, [letGo]);
  const close = useCallback(() => {
    setReading(null);
    setListed(null);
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
    navigate(`/os/${station}`, { state: { fromMuseum: true } });
  }, [navigate, stop, stops]);

  /** Gets up from a machine, back to where one stood. */
  const rise = useCallback((byKey: boolean) => {
    setSeat(null);
    if (!resume.current) return;
    resume.current = false;
    const capture = () => controls.current?.capture();
    // Escape is still down, and would let go of the mouse again.
    if (byKey) window.addEventListener('keyup', capture, { once: true });
    else capture();
  }, []);

  const here = !free && state.arrived ? stop : null;
  const seen = free && thing && thing.kind !== 'board' ? thing : null;
  const station = open ? seen?.station ?? here?.station ?? null : null;
  const part = seen?.part ?? here?.part ?? 0;

  // The card already shows the machine one is on the way to, so its keys work too.
  const ahead = open && !free ? stop.station : station;
  /** The same visitors use a machine here as on its own page; the others read about it. */
  const drives = (one: { transport: Parameters<typeof mayDrive>[1] } | undefined) => one !== undefined && mayDrive(role, one.transport);
  /** Uses a machine where it stands, or on its own page if its screen is not enough for that. */
  const sitAt = (id: string) => {
    const at = free ? state.part : stop.part;
    const wantedVm = lineup.find((one) => one.id === id);
    if (!drives(wantedVm)) { read(id); return; }
    if (wantedVm?.transport !== 'streamhost' || deviceDrawingFor(id) || !hall.current?.usable(at, id)) { enter(id); return; }
    noteHallOpen(id);
    // From half way there the eye would fly through the walls.
    if (!free && !state.arrived) hall.current.visitor.stand(stop.at, stop.view);
    letGo();
    setReading(null);
    setListed(null);
    (document.activeElement as HTMLElement | null)?.blur();
    setSeat({ part: at, station: id });
  };
  const page: Asked = {
    free,
    reading: reading !== null,
    station: ahead,
    apart: apart !== null,
    seated: seat !== null,
    step,
    home: () => go(stops[0]),
    wander,
    open: (chosen) => {
      if (chosen.kind === 'board') { showList(chosen.part); return; }
      if (chosen.kind === 'card') { read(chosen.station); return; }
      if (free) { sitAt(chosen.station); return; }
      // On the tour the first click walks to a machine, and a click on the one in front uses it.
      const target = stops.find((one) => one.part === chosen.part && one.station === chosen.station);
      if (target && target === here) sitAt(chosen.station);
      else if (target) go(target);
    },
    read,
    use: sitAt,
    takeApart: () => {
      if (!ahead || !machineOf(tour, ahead)?.open) return;
      letGo();
      setListed(null);
      setApart({ part: free ? part : stop.part, station: ahead });
    },
    part: (by) => hall.current?.bench.step(by),
    list: () => { if (listed === null) showList(state.part); else close(); },
    plan: () => {
      // Behind a captured mouse the plan is hidden: show it, and next time go on.
      if (controls.current?.release()) {
        planHeld.current = true;
        setPlanOpen(true);
        return;
      }
      if (planOpen && planHeld.current && free) controls.current?.capture();
      planHeld.current = false;
      setPlanOpen(!planOpen);
    },
    escape: () => {
      if (listed !== null || apart) close();
      else if (free && hall.current) go(hall.current.nearestStop());
    },
    onCapture: (state) => {
      setMouse(state);
      // With the mouse captured a list could not be clicked.
      if (state === 'held') setListed(null);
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

  const seated = seat !== null;
  const vm = lineup.find(({ id }) => id === station);
  const watched = drives(vm);
  useEffect(() => {
    // Sitting at a machine one has its stream already.
    if (!vm || !watched || seated) return undefined;
    let end = () => {};
    const timer = window.setTimeout(() => {
      noteHallApproach(vm.id);
      end = watchStation(vm, {
        onPicture: (picture) => hall.current?.show(part, vm.id, picture),
        onFrame: () => hall.current?.redraw(),
      });
    }, DWELL_MS);
    return () => {
      window.clearTimeout(timer);
      end();
    };
  }, [part, seated, vm, watched]);

  const apartName = lineup.find(({ id }) => id === apart?.station)?.displayName ?? '';
  const seatVm = lineup.find(({ id }) => id === seat?.station);
  const readVm = lineup.find(({ id }) => id === reading);
  return (
    <div className={`museum${free ? ' is-free' : ''}${free && mouse === 'held' ? ' is-held' : ''}${apart ? ' is-apart' : ''}${seat ? ' is-seated' : ''}`}>
      <canvas ref={canvas} aria-label="3D view of the museum" style={{ cursor: thing && !seat ? 'pointer' : undefined }} />
      {!open && <div className="museum-loading grid-empty">Opening the museum…</div>}
      <VisitPanel
        tour={tour}
        lineup={lineup}
        stop={free ? null : stop}
        part={free ? state.part : stop.part}
        waiting={state.waiting}
        mouse={mouse}
        thing={thing}
        listed={listed}
        planOpen={planOpen}
        onPlan={page.plan}
        onGo={(next) => {
          if (listed !== null) setListed(next.station ? listed : next.part);
          go(next);
        }}
        onRoom={(next) => {
          setListed(next.part);
          go(next);
        }}
        onStep={step}
        onRead={read}
        onUse={sitAt}
        drives={drives}
        onApart={page.takeApart}
        onList={showList}
        onFree={() => {
          wander();
          controls.current?.capture();
        }}
        onTour={() => { if (hall.current) go(hall.current.nearestStop()); }}
      />
      {listed !== null && (
        <RoomList
          tour={tour}
          lineup={lineup}
          part={listed}
          here={station}
          onGo={(next) => {
            // Enter is for the machine now, not for the list again.
            (document.activeElement as HTMLElement | null)?.blur();
            // On a small screen the list would hide the machine one chose.
            if (window.innerWidth < 760) setListed(null);
            go(next);
          }}
          onClose={close}
        />
      )}
      {free && <ThumbStick onPush={(push) => {
        Object.assign(hall.current!.visitor.push, push);
        hall.current!.redraw();
      }}
      />}
      {apart && hall.current && (
        <TakeApart
          key={`${apart.part}/${apart.station}`}
          hall={hall.current}
          part={apart.part}
          station={apart.station}
          name={apartName}
          units={machineOf(tour, apart.station)!.open!}
          onClose={close}
        />
      )}
      {seat && seatVm && hall.current && canvas.current && (
        <Seat
          key={seatVm.id}
          hall={hall.current}
          canvas={canvas.current}
          part={seat.part}
          vm={seatVm}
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
          onUse={drives(readVm) ? () => sitAt(readVm.id) : undefined}
          onClose={close}
        />
      )}
    </div>
  );
}
