import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { Raycaster } from 'three';
import type { Hall } from './hall/engine';

/** A guide beside a machine takes this share of the picture's width at most, and leaves the buttons above it free. */
const WIDEST = 0.32;
const ABOVE_AND_BELOW = 130;
/** At the right the machine's mouse is under it: there it has no more than this share of the height. */
const OVER_MOUSE = 0.7;
/** A sheet of paper is so much higher than wide, and cannot be read on a page where it gets fewer pixels. */
const HIGH = Math.SQRT2;
const LEAST = 260;
/** A press that goes further than this is no click. */
const CLICK_PX = 7;
/** On this part of a sheet a click goes back. */
const BACK = 0.25;
/** It lies at the left, for a mouse and most drives are at the right: but not beside these, whose tower stands at the left. */
const AT_RIGHT = new Set(['debian22', 'redhat62', 'suse64']);
/** Who has kept a guide beside one machine finds the next one's there too. */
let kept = false;

/** How much of a page a guide gets beside a machine: a share of its width, or 0 when there is no room. */
export function roomFor(wide: number, high: number, right = false): number {
  const share = Math.min(WIDEST, Math.min(high - ABOVE_AND_BELOW, right ? high * OVER_MOUSE : Infinity) / HIGH / wide);
  return share * wide < LEAST ? 0 : share;
}

/** A page this wide, in pixels, is easy to read; beside it there is room for a button and for a press beside it. */
const [READ, BESIDE] = [520, 128];
/** In a window lower than this, such as a phone's on its side, a whole page is too small to read. */
const LOW = 500;

/** How many times a guide is enlarged in a window for its words to be large enough; it is then read from its top down. */
export function readingZoom(wide: number, high: number): number {
  if (high >= LOW) return 1;
  // As large as bundle.ts holds up a whole page.
  const whole = Math.min((high * 0.94) / HIGH, wide * 0.92);
  const zoom = Math.min(READ, wide - BESIDE) / whole;
  return zoom < 1.15 ? 1 : zoom;
}

type Point = Pick<PointerEvent, 'pointerId' | 'clientX' | 'clientY' | 'button' | 'type'>;
type Papers = Pick<Hall['manuals']['held'], 'step' | 'at' | 'shareOf'>;
export type GuidedHall = Pick<Hall, 'sheetAt' | 'rayAt' | 'redraw'> & { manuals: { open: boolean; held: Papers } };

/** The mouse on the guide of the machine in use: one click takes it off the desk, and the next ones leaf through it. */
export class GuideHand {
  private grip: { id: number; from: [number, number]; held: boolean } | null = null;

  /** `lying`: whether the guide on the desk is there; `onTurn`: another page is up. */
  constructor(private hall: GuidedHall, private lying: (at: [number, number]) => boolean, private take: () => void, private onTurn: () => void) {}

  /** Whether the guide that is held beside the machine is under a point of the page. */
  over({ clientX, clientY }: Pick<Point, 'clientX' | 'clientY'>) {
    return this.hall.manuals.open && this.hall.sheetAt([clientX, clientY]) !== null;
  }

  /** The same for the one that lies on the desk. */
  lies({ clientX, clientY }: Pick<Point, 'clientX' | 'clientY'>) {
    return !this.hall.manuals.open && this.lying([clientX, clientY]);
  }

  /** A press on either of them. */
  down({ pointerId, clientX, clientY, button }: Point) {
    if (button === 0) this.grip = { id: pointerId, from: [clientX, clientY], held: this.hall.manuals.open };
  }

  /** Whether this pointer's press was on the guide. */
  has(pointerId: number) { return this.grip?.id === pointerId; }

  drop() { this.grip = null; }

  up({ pointerId, clientX, clientY, type }: Point) {
    const { grip, hall } = this;
    if (grip?.id !== pointerId) return false;
    this.grip = null;
    if (type !== 'pointerup' || Math.hypot(clientX - grip.from[0], clientY - grip.from[1]) > CLICK_PX) return true;
    if (!grip.held) { this.take(); return true; }
    if (!hall.manuals.open) return true;
    const { held } = hall.manuals;
    if (held.shareOf(hall.rayAt([clientX, clientY])) < BACK) held.step(-1);
    // After the last page comes the first again.
    else if (!held.step(1)) held.step(-held.at);
    this.onTurn();
    hall.redraw();
    return true;
  }
}

/** Keeps the paper guide of the machine in use beside it, for whoever wants it there. On a page without room for both,
 *  such as a phone's, it lies `over` the machine instead (ManualReader.tsx), until it is put away. */
export function useGuideAside(hall: Hall, part: number, station: string) {
  const right = AT_RIGHT.has(station);
  const [wanted, setWanted] = useState(kept);
  const [room, setRoom] = useState(() => roomFor(window.innerWidth, window.innerHeight, right));
  const [over, setOver] = useState(false);
  const [words, setWords] = useState('');
  useEffect(() => {
    const measure = () => setRoom(roomFor(window.innerWidth, window.innerHeight, right));
    window.addEventListener('resize', measure);
    return () => window.removeEventListener('resize', measure);
  }, [right]);
  const offered = hall.guide(part, station) !== null;
  const shown = offered && room > 0 && wanted && !over;
  const say = useCallback(() => setWords(hall.manuals.held.leaf?.words ?? ''), [hall]);
  // Before it is taken, for it to come straight to its place.
  useEffect(() => {
    if (!shown) return undefined;
    hall.beside(right ? room : -room);
    return () => hall.beside(0);
  }, [hall, right, room, shown]);
  useEffect(() => {
    if (!shown) return undefined;
    let left = false;
    const none = () => { if (!left) setWanted(false); };
    hall.takeManual(part, station).then((taken) => {
      if (!taken) none();
      else if (!left) say();
    }, (error: unknown) => {
      console.warn('[museum]', error);
      none();
    });
    return () => {
      left = true;
      setWords('');
      hall.putManual();
    };
  }, [hall, part, say, shown, station]);

  const toggle = useCallback((on: boolean) => {
    if (!room) { setOver(on); return; }
    kept = on;
    setWanted(on);
  }, [room]);
  const putAway = useCallback(() => setOver(false), []);
  const offer = useRef(offered);
  useEffect(() => { offer.current = offered; }, [offered]);
  const hand = useMemo(() => {
    const ray = new Raycaster();
    const lying = (at: [number, number]) => {
      const guide = offer.current ? hall.guide(part, station) : null;
      if (!guide) return false;
      ray.ray.copy(hall.rayAt(at));
      return ray.intersectObject(guide.target).length > 0;
    };
    return new GuideHand(hall, lying, () => toggle(true), say);
  }, [hall, part, say, station, toggle]);
  return { offered, shown, over: offered && over, putAway, toggle, hand, words };
}
