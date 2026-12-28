import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import FloorPlan from './FloorPlan';
import Icon from './icons';
import { driveSounds, useDriveSounds } from './useDriveSound';
import type { Stop, Tour } from './hall/tour';
import type { Visitor } from './hall/visitor';

const touch = window.matchMedia('(pointer: coarse)').matches;
/** The floor plan goes away this long after the visitor's last step. */
const PLAN_MS = 10_000;

/** What little lies over the picture while one walks: two signs, the middle of
 *  the picture to aim with, and the floor plan for as long as one is moving. */
export default function VisitPanel({ tour, part, walking, held, aimed, button, words, door, where, onFind, onGo }: {
  tour: Tour;
  part: number;
  walking: boolean;
  /** The mouse is captured. */
  held: boolean;
  /** There is something to open in the middle of the picture. */
  aimed: boolean;
  /** What the button there says, which is too small on its card to read from afar. */
  button: string | null;
  /** What that is, for those who hear the page. */
  words: string;
  /** What the way to the sign-in page is called; null for those who have no need of it. */
  door: string | null;
  where: () => Visitor | null;
  onFind: () => void;
  onGo: (stop: Stop) => void;
}) {
  const [plan, setPlan] = useState(false);
  const sounds = useDriveSounds();
  const soundLabel = sounds ? 'Turn the disk drive sounds off' : 'Turn the disk drive sounds on';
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
          <button type="button" className="museum-icon" aria-label={soundLabel} title={soundLabel} onClick={() => driveSounds.turn(!sounds)}>
            <Icon name={sounds ? 'sound' : 'silent'} />
          </button>
          {door && <a className="museum-icon" href="/login" aria-label={door} title={door}><Icon name="enter" /></a>}
        </span>
        <button type="button" className="museum-icon" aria-label="Find a machine or a room" title="Find a machine or a room" onClick={onFind}>
          <Icon name="find" />
        </button>
      </nav>
      {plan && <FloorPlan tour={tour} part={part} where={where} onGo={onGo} />}
      {(touch || held) && (button
        ? <span className="museum-aimed" aria-hidden="true">{button}</span>
        : <span className={`museum-cross${aimed ? ' is-on' : ''}`} aria-hidden="true" />)}
      <p className="museum-heard" role="status">{words}</p>
    </>
  );
}
