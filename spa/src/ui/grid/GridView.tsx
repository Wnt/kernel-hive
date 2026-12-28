import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { useMuseum } from '../../state/store';
import type { EnrichedVM } from '../../types';
import { matchesQuery, parseQuery, stationTerms } from './stationSearch';
import { countCanPrint, matchesCanPrint } from './printPlane';
import { usePullToRefresh } from './usePullToRefresh';
import { usePwaInstall } from './usePwaInstall';
import { useIsWalkin } from '../../data/SessionContext';
import { visibleLineup, type WalkinScope } from './lineup';
import { OsCard } from './OsCard';
import { poolFor, useWalkinPools } from '../../walkin/usePools';
import { useHolds } from '../../walkin/useHolds';

// ============================================================================
//  GridView — the plain 2D, keyboard-navigable card grid (DEFAULT view)
//  ---------------------------------------------------------------------------
//  Lists the ANNOUNCED lineup — store.listedVms, i.e. the manifest minus
//  `showcase` posters (dropped in useManifest) and minus soft-hidden stations
//  (registry `listing`, filtered in the store), so neither kind gets a card or
//  counts toward the era/total sums below. Read `listedVms`, never `vms`: `vms`
//  still carries the hidden rows so /os/:osId can resolve them. GROUPED BY ERA.
//  Cards are
//  clean CSS placeholders — no live streams open here; only the OS the user
//  opens streams (StreamView), never the whole fleet at once. Clicking /
//  Enter / Space on a card opens that OS full-viewport.
//
//  ONE grid serves both visitor classes. For a walk-in the store is filled from
//  the walk-in projection instead of the fleet manifest (useManifest.ts), and
//  this component changes three things and nothing else: the default SCOPE is
//  the machines they can actually drive, a scope switch reveals the rest of the
//  museum as read-only placards, and a card points at `/walkin/play/<os>` or —
//  for an exhibit nobody may drive — opens the placard rather than a stream.
//  A button that looks pressable and then refuses teaches the visitor the site
//  is broken; a placard teaches them the museum is bigger than what they came
//  for (WALKIN-BRIEF §7).
//
//  Era sections FOLD. Only the two decades the collection is thickest in open
//  on a first visit; after that the viewer's own choices are remembered. The
//  filter (stationSearch.ts) overrides the fold entirely while it is active —
//  an era holding a match is opened whether the viewer had it shut or not, and
//  an era holding none disappears. Anything less and the filter looks broken:
//  you type `irix` and the page answers with a row of closed headers.
// ============================================================================

function yearNum(v: EnrichedVM): number {
  const y = typeof v.year === 'number' ? v.year : parseInt(String(v.year), 10);
  return Number.isFinite(y) ? y : 9999;
}

// Bucket an OS into a decade era. Prefer the curated `era` label, else derive
// from the year so nothing ever lands in an "unknown" pile.
function eraOf(v: EnrichedVM): string {
  if (v.era && /^\d{4}s$/.test(v.era)) return v.era;
  const y = yearNum(v);
  if (!Number.isFinite(y) || y === 9999) return 'Other';
  return `${Math.floor(y / 10) * 10}s`;
}

// A short evocative subtitle per era, purely decorative.
const ERA_SUBTITLE: Record<string, string> = {
  '1980s': 'Typed commands and the first windows',
  '1990s': 'Windows, icons and the first web pages',
  '2000s': 'Colourful desktops and pocket computers',
  '2010s': 'Systems written by enthusiasts',
  '2020s': 'The modern era',
};

interface EraGroup {
  era: string;
  minYear: number;
  items: EnrichedVM[];
}

// Fold state. Open by default on a FIRST visit only: the two decades this
// collection is thickest in, and the ones a visitor is looking for. Every other
// era starts shut so the page opens as a readable index rather than 61 cards.
const DEFAULT_OPEN_ERAS = new Set(['1990s', '2000s']);
const FOLD_STORAGE_KEY = 'kernelHive.gridEraOpen';

type FoldState = Record<string, boolean>;

// Storage can be absent (SSR-ish contexts), blocked (Safari private mode throws
// on ACCESS, not just on write) or hold something another version wrote. Any of
// those is a first visit, which is a perfectly good answer.
function readFoldState(): FoldState {
  try {
    const raw = window.localStorage.getItem(FOLD_STORAGE_KEY);
    if (!raw) return {};
    const parsed: unknown = JSON.parse(raw);
    if (typeof parsed !== 'object' || parsed === null || Array.isArray(parsed)) return {};
    return Object.fromEntries(
      Object.entries(parsed as Record<string, unknown>)
        .filter((entry): entry is [string, boolean] => typeof entry[1] === 'boolean'),
    );
  } catch {
    return {};
  }
}

function writeFoldState(state: FoldState): void {
  try { window.localStorage.setItem(FOLD_STORAGE_KEY, JSON.stringify(state)); }
  catch { /* the fold still works for this visit; only the memory is lost */ }
}

// GridView unmounts while an OS stream route is open. Keep its scroll offset in
// UI memory so returning to the grid restores the same spot, while a real page
// load (including a direct /os/:osId deep-link) still starts at the top.
let savedScrollTop: number | null = null;

/**
 * The header's stable identity across this component's two return shapes.
 *
 * Not cosmetic, and it cost a live machine to find: the loading branch below
 * renders the header as child 0 and the loaded branch renders it as child 1
 * (after the pull-to-refresh affordance), so unkeyed reconciliation matched it
 * against a DIFFERENT element the moment the manifest arrived and REMOUNTED the
 * whole subtree. On the landing page that subtree is a claimed machine and a
 * live stream: a browser probe against the staged build (2026-09-10) saw two
 * claims and two connects on one page load. One key, and the header survives
 * the transition it has no reason to notice.
 */
const HEADER_KEY = 'grid-view-header';

export interface GridViewProps {
  /** Walk-in only: open the read-only placard for an exhibit nobody may drive. */
  onOpenPlacard?: (osId: string) => void;
  /** Walk-in only: force the scope (the `/walkin/exhibits` route enters at `all`). */
  initialScope?: WalkinScope;
  /**
   * Full-bleed content above the card grid, INSIDE this component's scroll box
   * — the landing page's live hero (landing/LandingTop.tsx).
   *
   * It is a slot rather than a sibling because `.grid-view` is the page's one
   * scroll container (`position: absolute; inset: 0; overflow-y: auto`): a hero
   * rendered outside it would either need a second scroller, or this one would
   * have to stop being absolute and take its scroll restore, its pull-to-
   * refresh and its era folding with it. One scroller, one scroll position,
   * one place the visitor's spot is remembered.
   *
   * Supplying a header ALSO changes two behaviours, and both are the same fact:
   * a page with a header owns the visitor's first interaction, and this grid is
   * no longer the whole page.
   *
   *   * The filter is NOT autofocused. Above the fold there is a live guest
   *     that every keystroke is forwarded to; focusing a text box on mount
   *     would silently eat the visitor's first sentence into a search field.
   *   * Pull-to-refresh is off. It arms at scrollTop 0, which is now the hero,
   *     so a stray downward drag on a phone would reload the document — and a
   *     reload drops the machine the visitor is holding.
   */
  header?: React.ReactNode;
}

export default function GridView({ onOpenPlacard, initialScope = 'playable', header }: GridViewProps = {}) {
  const vms = useMuseum((s) => s.listedVms);
  const gridRef = useRef<HTMLDivElement>(null);
  // Preserve query parameters across navigation into a station.
  const { search } = useLocation();

  const walkin = useIsWalkin();
  const [scope, setScope] = useState<WalkinScope>(initialScope);
  // Only a walk-in has pools, so only a walk-in starts the poll.
  const { state: poolState } = useWalkinPools(walkin);
  // Same reasoning as pools: an invited session's grid never carries a
  // `holds` block from the server (WalkinState), so `useHolds(undefined)`
  // is a no-op there and the grid's cards render exactly as before.
  const holds = useHolds(poolState?.holds);

  // The scope switch is the walk-in's only lineup control, and it narrows —
  // it never widens past what the projection already carries, because the
  // projection IS the fence (lineup.ts). An invited session has no scope.
  const streamable = useMemo(() => visibleLineup(vms, walkin, scope), [vms, walkin, scope]);

  // Touch pull-to-refresh. A standalone/installed PWA has no browser chrome and
  // so no native pull-to-refresh; the grid supplies its own on its scroll box. A
  // full reload re-fetches the rendered manifest, so a newly-listed (or
  // just-recaptured) station shows up. `vms.length > 0` gates it because the
  // loading placeholder below is a different, ref-less element.
  const pull = usePullToRefresh(
    gridRef,
    useCallback(() => { window.location.reload(); }, []),
    vms.length > 0 && !header,
  );

  // PWA install affordance for the footer. A standalone/installed app hides it;
  // an installable browser shows the button; iOS Safari shows Share-sheet help.
  const install = usePwaInstall();

  // Group by era, sort items by year within a group, and groups chronologically.
  const groups = useMemo<EraGroup[]>(() => {
    const by = new Map<string, EnrichedVM[]>();
    for (const v of streamable) {
      const era = eraOf(v);
      const arr = by.get(era) ?? [];
      arr.push(v);
      by.set(era, arr);
    }
    const out: EraGroup[] = [];
    for (const [era, items] of by) {
      items.sort((a, b) => yearNum(a) - yearNum(b) || a.displayName.localeCompare(b.displayName));
      out.push({ era, minYear: Math.min(...items.map(yearNum)), items });
    }
    out.sort((a, b) => a.minYear - b.minYear);
    return out;
  }, [streamable]);

  // ---- filter ----------------------------------------------------------
  const [query, setQuery] = useState('');
  const [canPrintOnly, setCanPrintOnly] = useState(false);
  const filterRef = useRef<HTMLInputElement>(null);

  // One term set per station, rebuilt only when the lineup itself changes —
  // never per keystroke.
  const termsById = useMemo(
    () => new Map(streamable.map((v) => [v.id, stationTerms(v)])),
    [streamable],
  );
  const parsed = useMemo(() => parseQuery(query), [query]);
  const printCount = useMemo(() => countCanPrint(streamable), [streamable]);
  const printFiltering = canPrintOnly && printCount > 0;
  const filtering = parsed.length > 0 || printFiltering;

  // Groups as the page will actually show them: filtered, and emptied eras
  // dropped so a search never renders a header with nothing under it.
  const shownGroups = useMemo<EraGroup[]>(() => {
    if (!filtering) return groups;
    return groups
      .map((g) => ({
        ...g,
        items: g.items.filter((v) => matchesQuery(termsById.get(v.id)!, parsed) && (!printFiltering || matchesCanPrint(v))),
      }))
      .filter((g) => g.items.length > 0);
  }, [groups, filtering, parsed, termsById, printFiltering]);

  const matchCount = shownGroups.reduce((n, g) => n + g.items.length, 0);

  // ---- fold ------------------------------------------------------------
  const [foldState, setFoldState] = useState<FoldState>(readFoldState);

  // A filter run OVERRIDES the fold rather than replacing it: every era with a
  // match is open while typing, and clearing the box hands the viewer their own
  // expand/collapse choices back untouched.
  const isOpen = useCallback(
    (era: string) => (filtering ? true : foldState[era] ?? DEFAULT_OPEN_ERAS.has(era)),
    [filtering, foldState],
  );

  const toggleEra = useCallback((era: string) => {
    setFoldState((prev) => {
      const next = { ...prev, [era]: !(prev[era] ?? DEFAULT_OPEN_ERAS.has(era)) };
      writeFoldState(next);
      return next;
    });
  }, []);

  // Flat DOM order of card refs for roving arrow-key navigation. Cards are now
  // <Link> anchors, so the ref array is typed for HTMLAnchorElement. Only cards
  // that are actually rendered (open era, matching the filter) get an index.
  const cardRefs = useRef<(HTMLAnchorElement | null)[]>([]);
  const flatCount = shownGroups.reduce((n, g) => (isOpen(g.era) ? n + g.items.length : n), 0);

  // Save from the still-mounted scroll container before the route removes it.
  useLayoutEffect(() => () => {
    if (gridRef.current) savedScrollTop = gridRef.current.scrollTop;
  }, []);

  // Restore only after the catalog has rendered enough layout to accept the
  // previous offset. useLayoutEffect applies it before the returning frame.
  useLayoutEffect(() => {
    if (vms.length > 0 && savedScrollTop !== null && gridRef.current) {
      gridRef.current.scrollTop = savedScrollTop;
    }
  }, [vms.length]);

  // Autofocus the filter so the operator can type the moment the page settles —
  // but only where a keyboard is already present. On a touch device focusing an
  // input pops the on-screen keyboard over the collection you came to look at.
  // GridView owns the '/' route alone, so nothing else is competing for focus.
  useEffect(() => {
    if (header) return;
    if (window.matchMedia?.('(pointer: fine)').matches) filterRef.current?.focus();
  }, [header]);

  // Escape empties the filter from anywhere on the grid. It is free here: the
  // Escape the rest of the app protects belongs to an opened station's
  // StreamView, which is a different route and unmounts this one.
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => { if (e.key === 'Escape') setQuery(''); };
    window.addEventListener('keydown', onKeyDown);
    return () => window.removeEventListener('keydown', onKeyDown);
  }, []);

  const focusCard = (i: number) => {
    if (i < 0 || i >= flatCount) return;
    cardRefs.current[i]?.focus();
  };

  const onGridKeyDown = (e: React.KeyboardEvent, idx: number) => {
    switch (e.key) {
      case 'ArrowRight':
      case 'ArrowDown':
        e.preventDefault();
        focusCard(idx + 1);
        break;
      case 'ArrowLeft':
      case 'ArrowUp':
        e.preventDefault();
        focusCard(idx - 1);
        break;
      case 'Home':
        e.preventDefault();
        focusCard(0);
        break;
      case 'End':
        e.preventDefault();
        focusCard(flatCount - 1);
        break;
      case ' ':
      case 'Spacebar':               // legacy key name
        // Native <a href> activates on Enter but NOT Space; the old <button>
        // activated on both. Preserve Space activation and stop page scroll.
        e.preventDefault();
        cardRefs.current[idx]?.click();
        break;
      default:
        break;
    }
  };

  if (vms.length === 0) {
    // The catalog is static and non-empty, so an empty list only ever means the
    // one-off mount effect hasn't populated the store yet.
    // The header renders here too, and that is load-bearing rather than tidy:
    // on the landing page the header IS the page, so a manifest that is slow —
    // or, for a signed-out stranger, refused — must not take the running
    // machine down with it.
    return (
      <div className="grid-view">
        <div className="grid-view-header" key={HEADER_KEY}>{header}</div>
        <div className="grid-empty">Loading the collection…</div>
      </div>
    );
  }

  // Running index across all groups keeps arrow navigation continuous.
  let running = -1;

  return (
    <div ref={gridRef} className="grid-view" role="region" aria-label="Operating system collection">
      {/* Pull-to-refresh affordance — slides out from under the app bar as the
          list is pulled down, spins once a refresh is committed. Decorative:
          the reload it triggers is the real feedback. */}
      <div
        className={`grid-refresh${pull.armed ? ' is-armed' : ''}`}
        style={{
          transform: `translate(-50%, ${Math.round(pull.distance)}px)`,
          opacity: pull.refreshing || pull.distance > 2 ? 1 : 0,
        }}
        aria-hidden="true"
      >
        <span
          className={`grid-refresh-icon${pull.refreshing ? ' is-refreshing' : ''}`}
          style={pull.refreshing ? undefined : { transform: `rotate(${Math.min(1, pull.distance / 64) * 270}deg)` }}
        >
          ↻
        </span>
      </div>
      <div className="grid-view-header" key={HEADER_KEY}>{header}</div>
      <div className="grid-view-inner">
        {/* The walk-in scope switch. "Machines you can play" is the default
            because it is what the visitor came for; "The whole museum" is the
            option to read every listed exhibit's placard (WALKIN-BRIEF §7) —
            the same collection an invited visitor sees, minus the interactive
            surface. An invited session has no switch: their grid is already
            the whole museum, and drawing a dead control would only ask them to
            wonder what the other half is. */}
        {walkin && (
          <div className="seg grid-scope" role="tablist" aria-label="How much of the collection to show">
            <button
              type="button"
              role="tab"
              aria-selected={scope === 'playable'}
              className={scope === 'playable' ? 'active' : ''}
              onClick={() => setScope('playable')}
            >
              Machines you can play
            </button>
            <button
              type="button"
              role="tab"
              aria-selected={scope === 'all'}
              className={scope === 'all' ? 'active' : ''}
              onClick={() => setScope('all')}
            >
              The whole museum
            </button>
          </div>
        )}
        <div className="grid-filter">
          <input
            ref={filterRef}
            className="grid-filter-input"
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Filter — win2k, windows 3, unix, irix, dos…"
            aria-label="Filter the collection by name, era or family"
            aria-describedby="grid-filter-status"
            autoComplete="off"
            spellCheck={false}
          />
          {printCount > 0 && (
            <button
              type="button"
              className={`grid-filter-toggle${canPrintOnly ? ' grid-filter-toggle--on' : ''}`}
              aria-pressed={canPrintOnly}
              title="Only the machines that print on the museum’s HP printer"
              onClick={() => setCanPrintOnly((on) => !on)}
            >
              {'\u{1F5A8}\uFE0E '}Can print
            </button>
          )}
          {filtering && (
            <button type="button" className="grid-filter-clear" onClick={() => { setQuery(''); setCanPrintOnly(false); }}>
              Clear
            </button>
          )}
          <span id="grid-filter-status" className="grid-filter-status" role="status">
            {filtering ? `${matchCount} of ${streamable.length}` : `${streamable.length} systems · press /`}
          </span>
        </div>

        {filtering && matchCount === 0 && (
          <div className="grid-empty grid-empty--nomatch">
            {query.trim() ? `Nothing in the collection matches \u201C${query.trim()}\u201D.` : 'No machine prints yet.'}
          </div>
        )}

        {shownGroups.map((g) => {
          const open = isOpen(g.era);
          const panelId = `era-panel-${g.era}`;
          return (
            <section className="era-section" key={g.era} aria-label={`Era ${g.era}`}>
              <h2 className="era-header">
                <button
                  type="button"
                  className="era-toggle"
                  aria-expanded={open}
                  aria-controls={panelId}
                  onClick={() => toggleEra(g.era)}
                >
                  <span className="era-caret" aria-hidden="true">{open ? '▾' : '▸'}</span>
                  <span className="era-name">{g.era}</span>
                  <span className="era-sub">{ERA_SUBTITLE[g.era] ?? ''}</span>
                  {/* Kept on a collapsed header too: a shut era must never read
                      as an empty one. */}
                  <span className="era-count">{g.items.length}</span>
                </button>
              </h2>

              <div className="card-grid" id={panelId} role="list" hidden={!open}>
                {open && g.items.map((v) => {
                  running += 1;
                  const idx = running;
                  return (
                    <OsCard
                      key={v.id}
                      vm={v}
                      walkin={walkin}
                      search={search}
                      pool={poolFor(poolState, v.id)}
                      held={holds[v.id]}
                      cardRef={(el) => { cardRefs.current[idx] = el; }}
                      onKeyDown={(e) => onGridKeyDown(e, idx)}
                      onOpenPlacard={onOpenPlacard}
                    />
                  );
                })}
              </div>
            </section>
          );
        })}
        <footer className="grid-foot">
          {filtering
            ? `${matchCount} matching ${matchCount === 1 ? 'system' : 'systems'} in ${shownGroups.length} ${shownGroups.length === 1 ? 'era' : 'eras'}`
            : `${groups.length} eras · ${streamable.length} operating systems`}
          {' · '}
          <a
            className="grid-foot-link"
            href="https://github.com/Wnt/kernel-hive"
            target="_blank"
            rel="noopener noreferrer"
          >
            Source on GitHub
          </a>
          {install.canInstall && (
            <>
              {' · '}
              <button type="button" className="grid-foot-install" onClick={install.promptInstall}>
                ⬇ Install app
              </button>
            </>
          )}
          {!install.installed && !install.canInstall && install.iosSafari && (
            <span className="grid-foot-hint">
              {' · '}To install: tap Share, then “Add to Home Screen”
            </span>
          )}
        </footer>
      </div>
    </div>
  );
}
