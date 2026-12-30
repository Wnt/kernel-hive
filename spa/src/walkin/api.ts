import type { WalkinClaim, WalkinQueued, WalkinState } from '../data/walkinTypes';
import { walkinFixture } from './fixture';

// The walk-in HTTP client — CONTRACT-LEDGER §3, and nothing but §3.
//
// Every route here is frozen in the ledger; lane 1 (broker) and lane 2 (auth)
// are building the server halves in parallel. This module therefore codes
// against the CONTRACT, never against their trees, and falls back to a local
// FIXTURE (fixture.ts) when a route is not there yet, so the three surfaces can
// be built and eyeballed before either backend lands. The fixture only ever
// answers a 404/network miss: the instant a real route exists it wins, with no
// flag to remember to turn off.

// Walk-in routes are ORIGIN-ABSOLUTE, deliberately — unlike the gallery's
// runtime documents, which are rendered per staging slot and therefore
// base-relative. There is exactly one broker, at the origin root: a staged UI
// under /staging/<name>/ that asked for /staging/<name>/walkin/state would get
// the SPA shell, fall through to the fixture, and look green while never
// touching the real plane. Same origin, one broker, one truth.

/** An error carrying the server's own wording, plus the body `error` code. */
export class WalkinApiError extends Error {
  readonly code: string;
  readonly status: number;
  constructor(message: string, code: string, status: number) {
    super(message);
    this.name = 'WalkinApiError';
    this.code = code;
    this.status = status;
  }
}

/** True when the walk-in plane refused because access is Closed (§3, 403). */
export function isClosedError(error: unknown): boolean {
  return error instanceof WalkinApiError && error.code === 'walkin_closed';
}

function url(path: string): string {
  return path;
}

/** A route the SPA's history fallback answered instead of the broker. Signalled
 *  with a 404 so it takes the same "not built yet" path as a real 404. */
const NOT_JSON = new WalkinApiError('route not deployed', 'not_json', 404);

/** One JSON call. GET when `body` is omitted, POST otherwise. */
async function call<T>(path: string, body?: unknown): Promise<T> {
  const response = await fetch(url(path), {
    method: body === undefined ? 'GET' : 'POST',
    headers: body === undefined ? {} : { 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
    credentials: 'same-origin',
    cache: 'no-store',
  });
  // A missing walk-in route does NOT 404 on this origin: the SPA server's
  // history fallback hands back index.html with a 200, which json() then
  // chokes on. Without this check the UI sits on "checking…" forever instead
  // of falling through to the fixture — which is exactly what the first staged
  // build did. So an OK response that is not JSON means the route is not there.
  const kind = response.headers.get('content-type') ?? '';
  if (response.ok && !kind.includes('json')) throw NOT_JSON;
  let data: Record<string, unknown> = {};
  try { data = (await response.json()) as Record<string, unknown>; } catch { /* a body-less error is still an error */ }
  if (response.ok && !data) throw NOT_JSON;
  if (!response.ok) {
    const code = typeof data.error === 'string' ? data.error : `http_${response.status}`;
    throw new WalkinApiError(code.replace(/_/g, ' '), code, response.status);
  }
  return data as T;
}

/** A route lane 1/lane 2 has not deployed yet answers 404 (or nothing at all).
 *  That is the ONLY case the fixture is allowed to cover. */
function notBuiltYet(error: unknown): boolean {
  if (error instanceof WalkinApiError) return error.status === 404;
  return error instanceof TypeError; // fetch failed outright (dev server, offline)
}

async function withFixture<T>(path: string, live: () => Promise<T>, stub: () => T): Promise<T> {
  try {
    return await live();
  } catch (error) {
    if (!notBuiltYet(error)) throw error;
    console.warn(`[walkin] ${path} is not deployed yet — using the local fixture`);
    return stub();
  }
}

export function fetchWalkinState(): Promise<WalkinState> {
  // `?walkin=closed|invited|queued` is a PREVIEW override: it shows the state
  // a real backend produces rarely, without waiting for the operator to flip a
  // switch on a live plane. It only ever affects this tab's rendering.
  if (walkinFixture.forced()) return Promise.resolve(walkinFixture.state());
  return withFixture('/walkin/state', () => call<WalkinState>('/walkin/state'), () => walkinFixture.state());
}

/**
 * Claim a clone. `os` is OPTIONAL — omitting it asks the server to pick a
 * station uniformly at random among the enabled pools with free capacity, and
 * that is how the landing page hands a stranger "a machine", singular, with
 * nothing to choose first (LANDING-REDESIGN-CONTRACT.md, "Server contract").
 *
 * The body omits the key entirely rather than sending `{"os": null}` or
 * `{"os": ""}`: the contract says the field is absent, and a broker that
 * validates its input is right to refuse a null where it expected a station id.
 */
export function claimWalkin(os?: string): Promise<WalkinClaim | WalkinQueued> {
  return withFixture(
    '/walkin/claim',
    () => call<WalkinClaim | WalkinQueued>('/walkin/claim', os === undefined ? {} : { os }),
    () => walkinFixture.claim(os),
  );
}

function resetWalkin(clone: string): Promise<WalkinClaim | WalkinQueued> {
  return withFixture(
    '/walkin/reset',
    () => call<WalkinClaim | WalkinQueued>('/walkin/reset', { clone }),
    () => walkinFixture.reset(clone),
  );
}

/**
 * A fresh machine in place of `clone`. `/walkin/reset` is for accounts
 * (scripts/serve/auth/gate.py ANON_PATHS); a visitor without one gives the
 * machine back and takes the next, which keeps their time running as it was.
 */
export async function freshCopy(os: string, clone: string): Promise<WalkinClaim | WalkinQueued> {
  try {
    return await resetWalkin(clone);
  } catch (error) {
    if (!(error instanceof WalkinApiError) || error.status !== 401) throw error;
    await releaseWalkin(clone);
    return claimWalkin(os);
  }
}

/**
 * Tell the server the visitor has TOUCHED this machine.
 *
 * The one thing that starts an anonymous visitor's intro time
 * (LANDING-REDESIGN-CONTRACT.md, "The anonymous budget"). It reports an EVENT
 * and never a duration: the clock, the deadline and the wall all stay on the
 * server, so the worst a hostile client can do by lying is start its own minute
 * early. Not sending it at all is the case that matters, and the answer to that
 * is the un-engaged sweep rather than anything here.
 *
 * Fire-and-forget by design — the caller is a pointerdown on a live guest and
 * must not wait on a round trip to keep typing.
 */
export function engageWalkin(clone: string): Promise<void> {
  return withFixture('/walkin/engage', async () => { await call('/walkin/engage', { clone }); }, () => {
    walkinFixture.engage(clone);
  });
}

export function releaseWalkin(clone: string): Promise<void> {
  return withFixture('/walkin/release', async () => { await call('/walkin/release', { clone }); }, () => {
    walkinFixture.release(clone);
  });
}

/** A claim response is either the clone or a queue position. */
export function isQueued(result: WalkinClaim | WalkinQueued): result is WalkinQueued {
  return (result as WalkinQueued).queued === true;
}
