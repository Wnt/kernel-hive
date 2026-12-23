import { useCallback, useEffect, useMemo, useRef } from 'react';
import { useSession } from '../data/SessionContext';
import { ConversionGate } from '../landing/gate/ConversionGate';
import { heroBlockedLine } from '../landing/heroPolicy';
import { useHeroSession } from '../landing/useHeroSession';
import type { RuntimeVMManifestEntry } from '../types';
import { engageWalkin } from '../walkin/api';
import { WALKIN_ANON_BUDGET_COPY, WALKIN_CLOSED_COPY } from '../walkin/reasons';
import { accessAllows } from '../walkin/sessionEnd';
import type { Hall } from './hall/engine';
import Icon from './icons';
import Seat from './Seat';

/** The server takes a copy back from an account that has not used it for three minutes. */
const STILL_HERE_MS = 60_000;

/**
 * Sitting down as a visitor without an invitation: they get a copy of the machine
 * to themselves, the same one the 2D page hands out (useHeroSession), and it goes
 * back when they get up. Until it has come one stands where one stood.
 */
export default function WalkinSeat({ hall, canvas, part, vm, onLeave, onFull, onAccount }: {
  hall: Hall;
  canvas: HTMLCanvasElement;
  part: number;
  vm: RuntimeVMManifestEntry;
  onLeave: (byKey: boolean) => void;
  onFull: () => void;
  /** The visitor made an account or signed in, which this page does not know of yet. */
  onAccount: () => void;
}) {
  const { role } = useSession();
  const hero = useHeroSession(vm.id);
  const { phase, noteInput, stop, take } = hero;
  const claim = phase.kind === 'live' ? phase.claim : null;
  const copy = useMemo(() => claim && {
    ...vm, transport: 'streamhost' as const, signalEndpoint: claim.signalEndpoint,
  }, [claim, vm]);

  // An account has no wall at the end of its time: the copy just goes back.
  useEffect(() => {
    if (!claim || role === 'anon') return undefined;
    const timer = window.setTimeout(stop, claim.ttlSeconds * 1000);
    return () => window.clearTimeout(timer);
  }, [claim, role, stop]);

  const told = useRef(0);
  const used = useCallback(() => {
    noteInput();
    if (role === 'anon' || !claim || Date.now() - told.current < STILL_HERE_MS) return;
    told.current = Date.now();
    void engageWalkin(claim.clone).catch(() => {});
  }, [claim, noteInput, role]);

  const waiting = !copy || hero.expired;
  useEffect(() => {
    if (!waiting) return undefined;
    const leave = (event: KeyboardEvent) => {
      if (event.key !== 'Escape') return;
      event.preventDefault();
      event.stopImmediatePropagation();
      onLeave(true);
    };
    window.addEventListener('keydown', leave, true);
    return () => window.removeEventListener('keydown', leave, true);
  }, [onLeave, waiting]);

  const access = hero.state?.access;
  const shut = access !== undefined && !accessAllows(access, role);
  const [words, again] = !hero.playable ? [heroBlockedLine(hero.caps), null]
    : shut ? [WALKIN_CLOSED_COPY, null]
      : phase.kind === 'queued' ? [`Every ${vm.displayName} is taken. You are number ${phase.position} in line.`, 'Try again']
        : phase.kind === 'stopped' ? [`Your ${vm.displayName} went back to the museum.`, 'Take it again']
          : phase.kind === 'refused' ? [
            phase.code === 'budget' ? WALKIN_ANON_BUDGET_COPY : phase.code === 'closed' ? WALKIN_CLOSED_COPY : 'No machine could be started right now.',
            phase.code === 'error' ? 'Try again' : null,
          ] : [`Starting a ${vm.displayName} for you…`, null];
  const busy = hero.playable && !shut && (phase.kind === 'idle' || phase.kind === 'claiming');
  return (
    <>
      {copy && (
        <Seat
          key={claim?.clone}
          hall={hall}
          canvas={canvas}
          part={part}
          vm={copy}
          paused={hero.expired}
          onInput={used}
          onRetry={stop}
          onLeave={onLeave}
          onFull={onFull}
        />
      )}
      {!copy && !hero.expired && (
        <p className={`museum-pill${busy ? ' is-waiting' : ''}`} role="status">
          {words}
          {again && <button type="button" onClick={() => take(vm.id)}>{again}</button>}
          <button type="button" onClick={() => onLeave(false)}>Step back</button>
        </p>
      )}
      {hero.remainingSeconds !== null && hero.budgetSeconds !== null && (
        <ConversionGate
          remainingSeconds={hero.remainingSeconds}
          budgetSeconds={hero.budgetSeconds}
          expired={hero.expired}
          stationTitle={vm.displayName}
          onRegistered={onAccount}
          onSignedIn={onAccount}
        />
      )}
      {hero.expired && (
        // The time is up at the machine only: the rest of the museum stays open.
        <button type="button" className="museum-icon museum-wall-close" aria-label="Back to the museum" title="Back to the museum" onClick={() => onLeave(false)}>
          <Icon name="close" />
        </button>
      )}
    </>
  );
}
