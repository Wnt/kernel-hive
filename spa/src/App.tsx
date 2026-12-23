import { lazy, Suspense, useCallback, useEffect, useRef, useState } from 'react';
import { Routes, Route, Navigate, NavLink, useLocation, useParams, useNavigate } from 'react-router-dom';
import GridView from './ui/grid/GridView';
import StreamView from './ui/grid/StreamView';
import ExhibitPoster from './ui/ExhibitPoster';
import { FleetTable } from './ui/FleetTable';
import { About } from './ui/About';
import { AdminPage } from './admin/AdminPage';
import { ObservabilityPage } from './admin/observability/ObservabilityPage';
import { useManifest } from './data/useManifest';
import { useSession } from './data/SessionContext';
import { posterFor } from './data/posterIndex';
import LandingPage from './landing/LandingPage';
import { showsLandingHero, useWalkinPlaneAvailable } from './landing/heroAudience';
import { pinnedStation } from './landing/stationUrl';
import { WALKIN_OS_IDS } from './walkin/fixture';
import { exhibitViewFor } from './ui/grid/exhibitAccess';
import WalkinPlay from './walkin/WalkinPlay';
import WalkinExhibits from './walkin/WalkinExhibits';
import { WalkinChrome } from './walkin/WalkinChrome';
import { IdentityBadge } from './ui/IdentityBadge';
import { useAppbarHeight } from './ui/useAppbarHeight';
import { useMuseum } from './state/store';
import { bindingFromManifest, type OSBinding } from './three/archetypeRegistry';
import { MUSEUM_NAME, MUSEUM_TAGLINES } from './config';
import { useNavigationTelemetry } from './analytics/navigation';

// three.js and the hall come only when somebody opens the museum.
const MuseumView = lazy(() => import('./museum/MuseumView'));

// Dev-only: expose the store so headless verification can read hover/select state.
if (import.meta.env.DEV) (window as any).__museum = useMuseum;

export default function App() {
  useManifest();
  // One router-level navigation observer — see analytics/navigation.ts's
  // header.
  useNavigationTelemetry();

  const { role } = useSession();
  const walkin = role === 'walkin';
  // The role question and the availability question, required together —
  // see heroAudience.ts. Disabled for every role showsLandingHero already
  // refuses, so only a stranger's tab ever spends the extra GET.
  const walkinPlaneAvailable = useWalkinPlaneAvailable(role === 'anon');
  const showHero = showsLandingHero(role) && walkinPlaneAvailable;

  const vms = useMuseum((s) => s.vms);

  const [posterId, setPosterId] = useState<string | null>(null);

  // The exhibit-info modal is opened from within the station's /os/:osId stream
  // route. It has no route of its own, so nothing closes it automatically —
  // without this it stays open (overlaying the grid) after navigating back
  // out of the view that opened it.
  const location = useLocation();
  const prevPathnameRef = useRef(location.pathname);
  useEffect(() => {
    if (prevPathnameRef.current !== location.pathname) {
      prevPathnameRef.current = location.pathname;
      setPosterId(null);
    }
  }, [location.pathname]);

  const posterVm = vms.find((v) => v.id === posterId) ?? null;
  const openPoster = useCallback((osId: string) => setPosterId(osId), []);

  const appRootRef = useRef<HTMLDivElement>(null);
  const appbarRef = useAppbarHeight();

  // NOTE: the opened grid stream owns Escape itself (StreamView forwards it to
  // the guest). App-level Esc handling here would steal Escape from the guest, so
  // there is deliberately none.

  // ---- shared top bar: title + Grid/3D toggle + app-level Fullscreen ----
  const TopBar = (
    <header className="appbar" ref={appbarRef}>
      <div className="appbar-brand">
        <h1>{MUSEUM_NAME}</h1>
        <span className="appbar-tag" aria-hidden="true">
          {MUSEUM_TAGLINES.map((tagline) => (
            <span key={tagline} className="appbar-tag-item">{tagline}</span>
          ))}
        </span>
      </div>
      <div className="appbar-actions">
        <IdentityBadge />
        {/* The navigation is the role fence made visible. A walk-in is refused
            /museum, /fleet and /about at the gate (gate.py WALKIN_PATHS), and a
            link that 302s the visitor back to where they started teaches them
            the site is broken. So they get the two surfaces they DO have —
            which the grid's own scope switch already spans — and the operator
            keeps the four they have always had. Nothing here grants access;
            the gate does that, whatever this renders. */}
        <div className="seg appbar-seg">
          <NavLink to="/" end className={({ isActive }) => (isActive ? 'active' : '')}>
            {walkin ? 'Machines' : 'Grid'}
          </NavLink>
          {!walkin && (
            <>
              <NavLink to="/museum" className={({ isActive }) => (isActive ? 'active' : '')}>3D Museum (early access)</NavLink>
              <NavLink to="/fleet" className={({ isActive }) => (isActive ? 'active' : '')}>Fleet table</NavLink>
              <NavLink to="/about" className={({ isActive }) => (isActive ? 'active' : '')}>About</NavLink>
            </>
          )}
          {walkin && (
            <NavLink to="/walkin/exhibits" className={({ isActive }) => (isActive ? 'active' : '')}>Exhibits</NavLink>
          )}
        </div>
      </div>
    </header>
  );

  const collection = showHero
    ? <LandingPage onOpenPlacard={openPoster} />
    : <>{TopBar}<GridView onOpenPlacard={openPoster} /></>;

  return (
    <div className="app-root" ref={appRootRef}>
      <Routes>
        {/* ---------- DEFAULT: the landing hero for a stranger, the plain
            grid for everyone else ----------
            A live, driveable machine above the fold and the decade-grouped
            collection below it (landing/LandingPage.tsx) — but only for role
            'anon' ON AN ORIGIN WHERE THE WALK-IN PLANE ACTUALLY EXISTS
            (heroAudience.ts's showsLandingHero() + useWalkinPlaneAvailable(),
            required together as `showHero` above). The LAN origin resolves
            `anon` too (no /auth/* there at all) but has no broker behind
            `/walkin/state` — a capability check, not a hostname test, so a
            LAN visitor still gets a hero on the very first frame and settles
            on the grid the instant the check confirms there is nothing to
            claim, rather than a machine that 404s the moment it is touched.
            It replaces the three static poster cards a stranger used to get
            at /walkin, which told nobody what this museum is because it
            asked them to press something before anything moved.

            `admin`, `viewer` and `walkin` get `/` exactly as it rendered
            before this session (`git show d9476c3e:spa/src/App.tsx`): the
            plain grid behind the shared TopBar. A conversion pitch and a
            free-minute countdown are noise to a visitor who already has a
            seat — see heroAudience.ts for the full decision and its test. */}
        <Route
          path="/"
          element={collection}
        />

        {/* ---------- the 2D collection, under an address of its own ---------- */}
        <Route path="/grid" element={collection} />

        {/* ---------- Full-viewport live stream of one station (deep-linkable) ---------- */}
        {/* Not every visitor gets the stream: a `showcase` exhibit has no live
            station behind it for ANYONE, and a walk-in/anonymous stranger's
            only interactive surface is their own claimed clone, never the
            shared museum tile — /signal/<station>.json is refused to both at
            the gate. OsStreamRoute resolves which of stream/notes/stub this
            session gets (grid/exhibitAccess.ts's exhibitViewFor) once the
            manifest has answered which transport this osId is. */}
        <Route
          path="/os/:osId"
          element={<OsStreamRoute onOpenPoster={openPoster} posterOpen={posterId !== null} />}
        />

        {/* ---------- operator fleet table: tier / emulator / kiosk / I/O paths per station ---------- */}
        <Route path="/fleet" element={<>{TopBar}<FleetTable /></>} />

        {/* ---------- about the project + generated weekly release notes ---------- */}
        <Route path="/about" element={<>{TopBar}<About /></>} />

        {/* ---------- operator: walk-in access panel (CONTRACT-LEDGER.md §7) ----------
            /admin itself is claimed by config.py's AUTH_PAGES (exact-match lookup
            in static_files.py) for the static people/passkeys page, which stays as
            is. The walk-in panel lives one path down, at /admin/walkin, which falls
            through to the SPA untouched — see spa/src/admin/AdminPage.tsx. */}
        <Route path="/admin/walkin" element={<AdminPage />} />
        <Route path="/admin/observability" element={<ObservabilityPage />} />

        {/* ---------- 3D museum ---------- */}
        <Route
          path="/museum"
          element={(
            <Suspense fallback={<div className="grid-empty">Opening the museum…</div>}>
              <MuseumView />
            </Suspense>
          )}
        />
        <Route path="/museum2" element={<MuseumRedirect />} />

        {/* ---------- the walk-in surfaces, in the SAME router ----------
            They used to be a second app booted by main.tsx from the path
            alone, which is what left a signed-up walk-in stranded on the root
            URL. One router, one grid, one placard; the role decides what is in
            them.

            `/walkin` is the DOOR, and it means two different things by role.
            A stranger with no account gets the landing page — what they are
            being offered, live pool counts, and one tap to make a passkey. A
            visitor who already HAS a walk-in account has walked through it
            already, so they are sent to the museum proper, where their own
            machines are the grid's default scope.

            `/walkin/exhibits` is kept — it is a published path and the walk-in
            landing links to it — but for an ACCOUNT it is now just the grid at
            its wider scope, not a separate listing to maintain. */}
        {/* `/walkin` is now `/` for everyone. It stays as a REDIRECT because
            it is a published path — the one printed on the door — and a
            bookmark that 404s is a visitor lost for good. The role split it
            used to carry is gone with the landing page it split: a stranger
            and a walk-in account get the same front door now, and the server's
            `anon` budget is what tells them apart. */}
        <Route path="/walkin" element={<Navigate to="/" replace />} />
        <Route
          path="/walkin/exhibits"
          element={
            walkin
              ? <>{TopBar}<GridView initialScope="all" onOpenPlacard={openPoster} /></>
              : <WalkinChrome><WalkinExhibits /></WalkinChrome>
          }
        />
        <Route path="/walkin/play/:os" element={<div className="walkin-root"><WalkinPlay /></div>} />

        {/* ---------- `/walkin/<station>` — the landing page, pinned ----------
            `/` claims whichever machine the broker has, which made the front
            door a DIFFERENT station on every load: a refresh, a restored tab
            or the visitor's own back button handed them a machine they had not
            chosen and took away the one they were using. So the first claim
            publishes itself here (landing/stationUrl.ts rewrites `/` to this
            address, REPLACE not push) and this address claims that station on
            the way back in.

            It is the landing page, not a third surface: same hero, same
            switcher, same grid below the fold — the param only decides which
            machine the auto-claim asks for. `/walkin/exhibits` keeps winning
            over this route because React Router ranks a static segment above a
            dynamic one, and an unknown station id falls back to the broker's
            pick rather than rendering a refusal (pinnedStation()).

            Without the hero — a signed-in viewer, or a LAN origin with no
            broker behind /walkin/state — there is no claim to pin, so the
            address means the surface that DOES seat an account: /walkin/play. */}
        <Route path="/walkin/:os" element={<PinnedWalkin showHero={showHero} onOpenPlacard={openPoster} />} />

        {/* ---------- unknown path → grid ---------- */}
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>

      {posterId && posterVm && (
        <ExhibitPoster osId={posterId} vm={posterVm} onClose={() => setPosterId(null)} />
      )}
    </div>
  );
}

/** `/walkin/<station>`: the landing page with the auto-claim pinned to one
 *  machine, or — for anyone the hero is not for — the account's own play
 *  surface for that same station. */
function PinnedWalkin(
  { showHero, onOpenPlacard }: { showHero: boolean; onOpenPlacard?: (osId: string) => void },
) {
  const { os } = useParams();
  const pinned = pinnedStation(os, WALKIN_OS_IDS);
  if (!showHero) return <Navigate to={`/walkin/play/${os}`} replace />;
  return <LandingPage onOpenPlacard={onOpenPlacard} pinned={pinned} />;
}

function MuseumRedirect() {
  const { search } = useLocation();
  return <Navigate to={{ pathname: '/museum', search }} replace />;
}

// Full-viewport live stream of a single station, deep-linked at /os/:osId. StreamView
// auto-connects on mount (useLiveStream starts whenever streamable), so loading
// /os/<id> directly powers on + streams that station with no extra side-effect.
// Not every visitor gets that: exhibitViewFor (grid/exhibitAccess.ts) decides
// stream vs notes vs stub per role + transport, and 'notes' renders the SAME
// ExhibitPoster the (i) button opens as an overlay — here it IS the route's
// content instead, so /os/<id> stays a real, reloadable address rather than a
// dead end or a redirect that throws the URL away.
function OsStreamRoute({
  onOpenPoster,
  posterOpen,
}: {
  onOpenPoster: (osId: string) => void;
  posterOpen: boolean;
}) {
  const { osId } = useParams();
  const navigate = useNavigate();
  const location = useLocation();
  const { role } = useSession();
  const vms = useMuseum((s) => s.vms);
  const vm = vms.find((entry) => entry.id === osId);
  if (vms.length === 0) return <div className="grid-empty">Loading the collection…</div>;
  if (!vm) return <Navigate to="/" replace />; // unknown / missing osId → grid

  const backOut = () => {
    if (
      typeof location.state === 'object'
      && location.state !== null
      && (location.state as { fromMuseum?: boolean }).fromMuseum
    ) {
      navigate(-1);
    } else {
      navigate({ pathname: '/', search: location.search });
    }
  };

  if (exhibitViewFor(role, vm.transport, posterFor(vm.id) !== undefined) === 'notes') {
    return <ExhibitPoster osId={vm.id} vm={vm} onClose={backOut} />;
  }

  const binding = bindingFromManifest(vm);
  return (
    <OsStreamSession
      key={`${location.key}:${osId}`}               // snapshot state once per history entry
      os={binding}
      onExit={backOut}
      onOpenPoster={() => onOpenPoster(vm.id)}
      posterOpen={posterOpen}
    />
  );
}

// Browser history entries survive a document reload, unlike React component
// state. Snapshot whether THIS entry was already opened before marking it: the
// initial visit must still play the boot clip, while a reload (or forward-nav
// back to the same entry) should connect straight to the live station. Keeping the
// marker alongside React Router's own history fields keeps the decision scoped
// to this navigation entry. A per-OS session mirror below covers engines that
// restore history state late; a genuinely first visit still gets the boot.
const BOOT_VIDEO_HISTORY_KEY = 'kernelHive.bootVideoPlayedFor';
const BOOT_VIDEO_SESSION_PREFIX = 'kernelHive.bootVideoPlayed:';

function bootVideoPlayedFor(osId: string): boolean {
  const state = window.history.state;
  const historyPlayed = typeof state === 'object'
    && state !== null
    && state[BOOT_VIDEO_HISTORY_KEY] === osId;
  if (historyPlayed) return true;

  // Firefox exposes a restored history.state slightly after the app's first
  // render during reload. Keep a per-OS session mirror so that engine can make
  // the decision synchronously; a new tab/session still gets its first boot.
  try { return window.sessionStorage.getItem(`${BOOT_VIDEO_SESSION_PREFIX}${osId}`) === '1'; }
  catch { return false; }
}

function markBootVideoPlayed(osId: string): void {
  const state = window.history.state;
  const routerState = typeof state === 'object' && state !== null ? state : {};
  window.history.replaceState(
    { ...routerState, [BOOT_VIDEO_HISTORY_KEY]: osId },
    '',
  );
  try { window.sessionStorage.setItem(`${BOOT_VIDEO_SESSION_PREFIX}${osId}`, '1'); }
  catch { /* storage blocked — history state remains the primary marker */ }
}

function OsStreamSession({
  os,
  onExit,
  onOpenPoster,
  posterOpen,
}: {
  os: OSBinding;
  onExit: () => void;
  onOpenPoster: () => void;
  posterOpen: boolean;
}) {
  // The lazy initializer is deliberately stable across later App/store renders.
  // On the first mount it reads false, then the effect marks the current entry;
  // after a hard reload the new document reads true from that same entry.
  const [bootVideoPlayed, setBootVideoPlayed] = useState(() => bootVideoPlayedFor(os.osId));
  const markedByThisMount = useRef(false);

  useEffect(() => {
    if (!os.bootVideo || bootVideoPlayed) return;

    // Firefox can restore history.state just after the first render on reload.
    // Re-read it in the effect, but don't mistake the marker this mount wrote
    // for a prior visit when React StrictMode intentionally re-runs effects.
    if (bootVideoPlayedFor(os.osId)) {
      if (!markedByThisMount.current) setBootVideoPlayed(true);
      return;
    }

    markBootVideoPlayed(os.osId);
    markedByThisMount.current = true;
  }, [bootVideoPlayed, os.bootVideo, os.osId]);

  return (
    <StreamView
      os={os}
      onExit={onExit}
      playBootVideo={!bootVideoPlayed}
      onOpenPoster={onOpenPoster}
      posterOpen={posterOpen}
    />
  );
}
