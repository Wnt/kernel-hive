import { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';
import FloorPlan from './FloorPlan';
import FullScreenButton from './FullScreen';
import { useGamepadInHand } from './gamepad';
import Icon from './icons';
import { turnSound, useMuseumSound } from './museumSound';
import type { Deed } from './deed';
import type { Stop, Tour } from './hall/tour';
import type { Visitor } from './hall/visitor';

const touch = window.matchMedia('(pointer: coarse)').matches;
/** The floor plan goes away this long after the visitor's last step. */
const PLAN_MS = 10_000;

/** What little lies over the picture while one walks: two signs, the middle of
 *  the picture to aim with, and the floor plan for as long as one is moving. */
export default function VisitPanel({ tour, part, walking, held, aimed, deed, door, where, onFind, onGo }: {
  tour: Tour;
  part: number;
  walking: boolean;
  /** The mouse is captured. */
  held: boolean;
  /** There is something to open in the middle of the picture. */
  aimed: boolean;
  /** What a click there does. */
  deed: Deed;
  /** What the way to the sign-in page is called; null for those who have no need of it. */
  door: string | null;
  where: () => Visitor | null;
  onFind: () => void;
  onGo: (stop: Stop) => void;
}) {
  const [plan, setPlan] = useState(false);
  /** One aims with the middle of the picture, not with the mouse. */
  const middle = useGamepadInHand() || touch || held;
  const sounds = useMuseumSound();
  const soundLabel = sounds ? 'Turn the sound off' : 'Turn the sound on';
  useEffect(() => {
    if (walking) { setPlan(true); return undefined; }
    const timer = window.setTimeout(() => setPlan(false), PLAN_MS);
    return () => window.clearTimeout(timer);
  }, [part, walking]);
  return (
    <>
      <nav className="museum-bar" aria-label="Museum">
        <span>
          <Link className="museum-icon" to="/grid" aria-label="All machines on one page" title="All machines on one page"><Icon name="grid" /></Link>
          <Link className="museum-icon" to="/about" aria-label="About the museum, and how to reach it" title="About the museum"><Icon name="about" /></Link>
          <button type="button" className="museum-icon" aria-label={soundLabel} title={soundLabel} onClick={() => turnSound(!sounds)}>
            <Icon name={sounds ? 'sound' : 'silent'} />
          </button>
          {door && <a className="museum-icon" href="/login" aria-label={door} title={door}><Icon name="enter" /></a>}
        </span>
        <span>
          <FullScreenButton />
          <button type="button" className="museum-icon" aria-label="Find a machine or a room" title="Find a machine or a room" onClick={onFind}>
            <Icon name="find" />
          </button>
        </span>
      </nav>
      {plan && <FloorPlan tour={tour} part={part} where={where} onGo={onGo} />}
      {middle && (!deed.label || deed.quiet) && <span className={`museum-cross${aimed ? ' is-on' : ''}`} aria-hidden="true" />}
      {middle && deed.label && <span className={`museum-aimed${deed.quiet ? ' is-small' : ''}`} aria-hidden="true">{deed.label}</span>}
      {!middle && <AtMouse words={deed.label} />}
      <p className="museum-heard" role="status">{deed.words}</p>
    </>
  );
}

/** The same words beside a mouse that is not captured. */
function AtMouse({ words }: { words: string | null }) {
  const label = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const follow = ({ clientX, clientY, target }: PointerEvent) => {
      const { current } = label;
      if (!current) return;
      // Over a sign or a page one points at that, not at the hall.
      current.style.opacity = target instanceof HTMLCanvasElement ? '1' : '0';
      const left = Math.min(clientX + 16, window.innerWidth - current.offsetWidth - 8);
      current.style.transform = `translate(${left}px, ${clientY + 20}px)`;
    };
    window.addEventListener('pointermove', follow);
    return () => window.removeEventListener('pointermove', follow);
  }, []);
  // It stays there without words, to be in its place when they come.
  return <span ref={label} className="museum-aimed is-small is-at-mouse" aria-hidden="true" hidden={!words}>{words}</span>;
}
