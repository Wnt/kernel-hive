import { useEffect, useRef, useState, useSyncExternalStore } from 'react';
import { computer, type Listing, type Status } from './computer';
import { JOBS, SAMPLE } from './jobs';
import './jobDesk.css';

const touch = window.matchMedia('(pointer: coarse)').matches;
const KEPT = 'kh-7094-program';
const PHASES: Record<Status['phase'], string> = {
  off: 'Off', loading: 'Hanging the tapes', running: 'Running', between: 'Done, next tapes coming', failed: 'The machine did not start',
};
const ENDS: Record<Listing['end'], string> = {
  done: '', halted: 'The system stopped and waited for its operator.',
  time: 'The operator stopped it after three minutes.', paper: 'The operator stopped it: too much paper.',
};
const clock = (seconds: number) => `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, '0')}`;
const kept = () => { try { return window.sessionStorage.getItem(KEPT); } catch { return null; } };
const keep = (text: string) => { try { window.sessionStorage.setItem(KEPT, text); } catch { /* it is only not kept */ } };

/** Beside the IBM 7094: what it does now, the jobs to choose from, and a program of one's own. */
export default function JobDesk({ onRead, onAbout, onClose }: {
  /** Takes the last listing in hand. */
  onRead: () => void;
  onAbout: () => void;
  onClose: () => void;
}) {
  const { phase, job, seconds, log, listing } = useSyncExternalStore(computer.subscribe, computer.snapshot);
  const [writes, setWrites] = useState(false);
  const [text, setText] = useState(() => kept() ?? SAMPLE);
  const panel = useRef<HTMLElement>(null);
  const field = useRef<HTMLTextAreaElement>(null);
  useEffect(() => { panel.current?.focus({ preventScroll: true }); }, []);
  useEffect(() => { if (writes && !touch) field.current?.focus({ preventScroll: true }); }, [writes]);
  const off = phase === 'failed';
  /** On a phone the desk hides the machine, and one wants to see it work. */
  const sent = () => { if (touch) onClose(); };
  return (
    <section
      ref={panel} className="museum-list job-desk" aria-label="IBM 7094" tabIndex={-1}
      onKeyDown={(event) => { if (event.key === 'Escape') { event.stopPropagation(); onClose(); } }}
    >
      <header>
        <h2>IBM 7094</h2>
        <button type="button" className="museum-button" onClick={onAbout}>About</button>
        <button type="button" className="museum-close" aria-label="Close" onClick={onClose}>×</button>
      </header>
      <div className="job-now">
        <p><b>{job?.name ?? 'No job'}</b><span>{PHASES[phase]}{phase === 'running' && ` ${clock(seconds)}`}</span></p>
        <pre aria-label="The operator’s printer">{log.join('\n') || ' '}</pre>
        {listing && (
          <div className="job-listing">
            <p>{`Listing: ${listing.name}. ${ENDS[listing.end]}`}</p>
            <button type="button" className="museum-button" onClick={onRead}>Read it</button>
          </div>
        )}
      </div>
      {writes ? (
        <form onSubmit={(event) => { event.preventDefault(); keep(text); computer.submitText(text); sent(); }}>
          <textarea
            ref={field} value={text} aria-label="Your FORTRAN program" spellCheck={false} autoCapitalize="characters" autoCorrect="off" autoComplete="off"
            onChange={({ target }) => setText(target.value)}
          />
          <p>FORTRAN IV. It takes about a minute, as it did in 1962.</p>
          <div>
            <button type="button" className="museum-button" onClick={() => setWrites(false)}>Back</button>
            <button type="submit" className="museum-button is-main" disabled={off || !text.trim()}>Run it</button>
          </div>
        </form>
      ) : (
        <ul>
          <li><button type="button" className="job-own" disabled={off} onClick={() => setWrites(true)}><span><b>Write your own</b>A FORTRAN program for the machine to run</span></button></li>
          {JOBS.map((one) => (
            <li key={one.key}>
              <button type="button" disabled={off} aria-current={one === job || undefined} onClick={() => { computer.submit(one); sent(); }}><span><b>{one.name}</b>{one.about}</span></button>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
