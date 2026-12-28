import { Link, useNavigate } from 'react-router-dom';
import { reach } from '../../analytics';
import { bindingFromManifest } from '../../three/archetypeRegistry';
import { posterFor } from '../../data/posterIndex';
import type { EnrichedVM } from '../../types';
import type { WalkinPool } from '../../data/walkinTypes';
import { cardTarget } from './lineup';
import { formatHold } from '../../walkin/useHolds';
import { printChipLabel, printChipTitle, printerPath } from './printPlane';

// One card in the grid, for either visitor class.
//
// WHERE A CARD GOES, per visitor class (lineup.ts `cardTarget`):
//   invited / operator  → the station's own console, /os/<id>
//   walk-in, playable   → their private clone, /walkin/play/<os>
//   walk-in, on display → the placard, opened in place — never a stream link
//                         the gate would refuse, and never a dead button.
//
// The placard case is still an <a>, not a <button>, so the grid's roving
// arrow-key navigation — which indexes HTMLAnchorElement refs — keeps working
// across a mixed grid without learning about a second element type.
//
// A CLONE-TARGET CARD CAN ALSO BE HELD — the same "switch away and it's frozen
// for you" state StationSwitcher.tsx draws as `landing-chip--held`. The grid
// is the OTHER place a walk-in can see that station (GridView's card grid
// isn't only the landing hero's three chips), so the same fact has to be
// legible here too: a held card would otherwise show "Play it" over a pool
// meter that already excludes it, which reads as an ordinary free machine,
// not as the one this visitor is about to resume.

/** "2 of 3 free", with the free slots also drawn as pips. The walk-in landing
 *  page draws the same meter: one lineup, one vocabulary. */
function PoolMeter({ pool }: { pool: WalkinPool | undefined }) {
  if (!pool) return <span className="walkin-pool">checking…</span>;
  const pips = Array.from({ length: pool.size }, (_, index) => index < pool.free);
  return (
    <span className={`walkin-pool${pool.free === 0 ? ' walkin-pool--none' : ''}`}>
      <span className="walkin-pips" aria-hidden="true">
        {pips.map((free, index) => (
          <span key={index} className={`walkin-pip${free ? ' walkin-pip--free' : ''}`} />
        ))}
      </span>
      {pool.free} of {pool.size} free
    </span>
  );
}

// The "Prints" chip is a way to the printer for a visitor who may open it (not a
// walk-in, whose cards go to their own clones). It is a span, not an <a>: the
// card around it is already a link, and links do not nest. Mouse only; the
// station page's own "Prints to the HP M477" link is the keyboard way there.
function CardBody({ vm, search }: { vm: EnrichedVM; search?: string }) {
  const navigate = useNavigate();
  const toPrinter = search === undefined ? null : printerPath(vm);
  const b = bindingFromManifest(vm);
  const hero = posterFor(vm.id)?.hero;
  return (
    <>
      <span className="os-poster" aria-hidden="true">
        <span className="os-poster-screen">
          {hero ? (
            <img className="os-poster-shot" src={hero} alt="" loading="lazy" decoding="async" />
          ) : (
            <>
              <span className="os-poster-name">{vm.displayName}</span>
              <span className="os-poster-year">{vm.year}</span>
            </>
          )}
        </span>
        {b.bootVideo && (
          <span className="os-badge os-badge--bootvid" title="Has a video of its start">▶ Boot</span>
        )}
        {b.hardwareInput && (
          <span className="os-badge os-badge--hwinput" title="Keyboard and mouse go to the machine directly">HW input</span>
        )}
        {/* A graphical exhibit whose pointer is relative only. Not a fault — the
            machine never had an absolute pointer, or we have not built one for
            it yet — so it warns rather than errors, and it sits below the
            HW-input slot because a station can never have both. */}
        {b.relativePointerOnly && (
          <span
            className="os-badge os-badge--relptr"
            title="The pointer moves like a laptop's touchpad and does not follow your finger exactly"
          >
            Rel. pointer
          </span>
        )}
      </span>
      <span className="os-card-body">
        <span className="os-card-name">{vm.displayName}</span>
        <span className="os-card-meta">{vm.lineage}</span>
        <span className="os-card-chips">
          <span className="os-chip">{vm.year}</span>
          <span className="os-chip">{vm.arch}</span>
          {printChipLabel(vm) && (
            <span
              className={`os-chip os-chip--print${toPrinter ? ' os-chip--link' : ''}`}
              title={printChipTitle(vm) ?? undefined}
              aria-label={printChipTitle(vm) ?? undefined}
              role={toPrinter ? 'link' : undefined}
              onClick={toPrinter ? (e) => {
                e.preventDefault(); // the card's own navigation
                e.stopPropagation();
                reach('fleet.print.chip', 'act');
                navigate({ pathname: toPrinter, search });
              } : undefined}
            >
              {'\u{1F5A8}\uFE0E '}{printChipLabel(vm)}
            </span>
          )}
        </span>
      </span>
    </>
  );
}

/** What a card says of a machine this visitor cannot use. */
const CLOSED_TAG = { invited: 'For invited visitors', nobody: 'Out of use for now' };

export interface OsCardProps {
  vm: EnrichedVM;
  /** Whether this tab belongs to a walk-in account. */
  walkin: boolean;
  /** Query string carried across navigation into a station. */
  search: string;
  /** Live pool status for a walk-in's playable stations. */
  pool: WalkinPool | undefined;
  /** Seconds left on THIS visitor's own hold on this station, if any — from
   *  `useHolds`, ticking locally between GridView's 15s polls. Undefined
   *  means "not held", same as an empty `holds` array; see walkinTypes.ts. */
  held?: number;
  cardRef: (el: HTMLAnchorElement | null) => void;
  onKeyDown: (e: React.KeyboardEvent) => void;
  onOpenPlacard?: (osId: string) => void;
}

export function OsCard({ vm, walkin, search, pool, held, cardRef, onKeyDown, onOpenPlacard }: OsCardProps) {
  const target = cardTarget(vm.id, walkin, vm.closed !== undefined);
  const placard = target.kind === 'placard';
  const isHeld = target.kind === 'clone' && held !== undefined;
  const shared = {
    role: 'listitem' as const,
    ref: cardRef,
    className: `os-card${placard ? ' os-card--placard' : ''}${isHeld ? ' os-card--held' : ''}`,
    style: { ['--accent' as string]: vm.accent },
    onKeyDown,
    // The held fact goes into the accessible name too, not only the visible
    // tag: `aria-label` REPLACES a link's normal accessible name (the DOM
    // content underneath is not additionally announced), so a screen-reader
    // user tabbing the grid would otherwise never learn this card is theirs
    // and waiting — the same gap StationSwitcher.tsx's chip had to fix.
    'aria-label': `${vm.displayName}, ${vm.year}. ${vm.blurb ?? ''} ${
      vm.closed ? CLOSED_TAG[vm.closed]
        : placard ? 'On display, read about it.'
        : isHeld ? `Held for you, ${formatHold(held!)} left.`
        : 'Open live.'
    }`,
  };

  if (placard) {
    return (
      // The href is a real, reachable page rather than "#": middle-click and
      // "open in new tab" then land somewhere true, while a plain click keeps
      // the placard in place without losing the visitor's scroll position.
      // It carries the bundle's BASE_URL by hand because this is a raw <a> —
      // react-router applies the basename to <Link>, not to an href, and
      // without it a staged preview's cards point at the PRODUCTION site.
      <a
        {...shared}
        href={`${import.meta.env.BASE_URL}walkin/exhibits#${vm.id}`}
        onClick={(e) => { e.preventDefault(); onOpenPlacard?.(vm.id); }}
      >
        <CardBody vm={vm} />
        <span className="os-card-foot">
          <span className="walkin-tag">{vm.closed ? CLOSED_TAG[vm.closed] : 'On display, read about it'}</span>
        </span>
      </a>
    );
  }

  return (
    <Link {...shared} to={{ pathname: target.to, search }}>
      <CardBody vm={vm} search={target.kind === 'clone' ? undefined : search} />
      {target.kind === 'stream' && vm.closed && (
        <span className="os-card-foot"><span className="walkin-tag">{CLOSED_TAG[vm.closed]}</span></span>
      )}
      {target.kind === 'clone' && (
        <span className="os-card-foot">
          {isHeld ? (
            // Held wins over the ordinary playable tag outright: this is not
            // "free to try", it is reserved, and the pool meter beside it
            // already reads correctly with no changes (the server already
            // excludes a held clone from `free` — it still owns its session).
            <span className="walkin-tag walkin-tag--held">
              Yours, waiting · {formatHold(held!)}
            </span>
          ) : (
            <span className="walkin-tag walkin-tag--playable">
              {pool?.free === 0 ? 'Join the queue' : 'Play it'}
            </span>
          )}
          <PoolMeter pool={pool} />
        </span>
      )}
    </Link>
  );
}
