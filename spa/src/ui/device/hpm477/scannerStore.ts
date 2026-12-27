// ============================================================================
//  hpm477/scannerStore — the scanner's state for the drawing and the panel
//  ---------------------------------------------------------------------------
//  A tiny external store (React's useSyncExternalStore contract), like
//  sheetsStore.ts: the library, what lies on the glass and in the feeder, the
//  scan in progress, the scans kept, the visitor's scan settings and which
//  dialog is open. The hardware port (hardware.ts) feeds it the unit's state
//  from every poll; the store makes the scanner's own calls (scanner.ts builds
//  the bodies) and asks the port to poll again after each one.
// ============================================================================

import {
  DEFAULT_SETTINGS, feederBody, glassBody, readLibrary, readScans, scanBody,
  type FeederSheet, type MarkedSide, type Original, type Scan, type ScannerState, type ScanSettings, type ScanState,
} from './scanner';

type ScannerDialog =
  | { kind: 'glass' }
  | { kind: 'feeder' }
  | { kind: 'scan' }
  | { kind: 'view'; id: number };

export interface ScannerView {
  library: Original[];
  /** What is on the glass (a library name) and in the feeder, as the unit says. */
  glass: string | null;
  feeder: FeederSheet[];
  /** The unit's scanner takes the library's documents while it runs. */
  ready: boolean;
  progress: ScanState | null;
  scans: Scan[];
  settings: ScanSettings;
  dialog: ScannerDialog | null;
  /** A call of this page is on its way. */
  sending: boolean;
  /** The last call's refusal, worded for the visitor. */
  error: string | null;
}

export interface ScannerPort {
  subscribe: (onChange: () => void) => () => void;
  snapshot: () => ScannerView;
  open: (d: ScannerDialog) => void;
  close: () => void;
  putOnGlass: (name: string | null) => Promise<boolean>;
  loadFeeder: (sheets: readonly FeederSheet[]) => Promise<boolean>;
  /** Lays a printed sheet on the glass, or into the feeder behind those there, with what is written on it. */
  lay: (on: 'glass' | 'feeder', front: MarkedSide, back?: MarkedSide) => Promise<boolean>;
  /** The same for a sheet of another printer, as its picture (hall/scanPicture.ts); its name in the scanner, or null. */
  layPicture: (on: 'glass' | 'feeder', picture: Blob, back?: boolean) => Promise<string | null>;
  settle: (s: Partial<ScanSettings>) => void;
  scan: () => Promise<boolean>;
}

export interface ScannerStore extends ScannerPort {
  /** GET /api/state -> `scanner` and `scan`, from the port's poll. The first
   *  time the scanner is ready it fetches the library and the scans kept. */
  setUnit: (scanner: ScannerState | null | undefined, scan: ScanState | null | undefined) => void;
}

const [LAY_TRIES, LAY_WAIT_MS] = [4, 1500];

type Call = (path: string, init?: RequestInit) => Promise<Response>;

const NONE: ScannerView = {
  library: [], glass: null, feeder: [], ready: false, progress: null, scans: [],
  settings: DEFAULT_SETTINGS, dialog: null, sending: false, error: null,
};

const json = (body: unknown): RequestInit => (body instanceof Blob ? { method: 'POST', body } : {
  method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
});

async function why(r: Response): Promise<string> {
  try {
    const e = ((await r.json()) as { error?: string }).error;
    if (e) return e;
  } catch { /* not JSON */ }
  return r.status === 429 ? 'Too many requests; wait a moment.' : `The printer refused (${r.status}).`;
}

export function createScannerStore({ base, call, refresh }: { base: string; call: Call; refresh: () => void }): ScannerStore {
  const listeners = new Set<() => void>();
  let view: ScannerView = NONE;
  /** The scan this page started: its result opens in the viewer when it is done. */
  let mine: number | null = null;
  let libraryLoaded = false;
  let primed = false;
  const set = (patch: Partial<ScannerView>) => {
    view = { ...view, ...patch };
    for (const l of listeners) l();
  };

  const loadScans = async () => {
    try {
      const r = await call('/api/scans');
      if (r.ok) set({ scans: readScans(await r.json(), base) });
    } catch { /* keep the last list */ }
  };
  const loadLibrary = async () => {
    if (libraryLoaded) return;
    try {
      const r = await call('/api/originals');
      if (!r.ok) return;
      const library = readLibrary(await r.json(), base);
      if (library.length) {
        libraryLoaded = true;
        set({ library });
      }
    } catch { /* asked again on the next load */ }
  };

  async function send(path: string, body: unknown): Promise<Response | null>;
  /** `again`: a refusal because the scanner runs, or because one sheet follows the other too soon, is no error yet. */
  async function send(path: string, body: unknown, again: boolean): Promise<Response | 'busy' | null>;
  async function send(path: string, body: unknown, again = false): Promise<Response | 'busy' | null> {
    set({ sending: true, error: null });
    try {
      const r = await call(path, json(body));
      if (again && (r.status === 409 || r.status === 429)) return 'busy';
      if (!r.ok) {
        set({ sending: false, error: await why(r) });
        return null;
      }
      set({ sending: false });
      return r;
    } catch {
      set({ sending: false, error: 'The printer is not answering.' });
      return null;
    } finally {
      refresh();
    }
  }

  const place = async (on: 'glass' | 'feeder', path: string, body: unknown, duplex: boolean): Promise<string | null> => {
    // The scanner takes nothing while it runs, and its carriage is a moment on its way back.
    for (let left = LAY_TRIES; ; left -= 1) {
      const r = await send(path, body, left > 1);
      if (r === 'busy') {
        await new Promise((done) => { setTimeout(done, LAY_WAIT_MS); });
        continue;
      }
      if (!r) return null;
      const { original, feeder } = (await r.json()) as { original?: string; feeder?: { documents?: FeederSheet[] } };
      if (on === 'glass' && original) set({ glass: original });
      if (on === 'feeder' && feeder?.documents) set({ feeder: feeder.documents });
      set({ settings: { ...view.settings, source: on, duplex } });
      return original ?? '';
    }
  };

  return {
    subscribe(onChange) {
      listeners.add(onChange);
      return () => { listeners.delete(onChange); };
    },
    snapshot: () => view,
    setUnit(scanner, scan) {
      const glass = scanner?.glass?.original ?? null;
      const feeder = scanner?.feeder?.documents ?? [];
      const ready = scanner?.models === true && scanner?.originals === true;
      const progress = scan?.state ? scan : null;
      const was = view.progress;
      const patch: Partial<ScannerView> = {};
      if (glass !== view.glass) patch.glass = glass;
      if (JSON.stringify(feeder) !== JSON.stringify(view.feeder)) patch.feeder = feeder;
      if (ready !== view.ready) patch.ready = ready;
      if (JSON.stringify(progress) !== JSON.stringify(was)) patch.progress = progress;
      if (Object.keys(patch).length) set(patch);
      if (ready && !primed) {
        primed = true;
        void loadLibrary();
        void loadScans();
      } else if (ready && !libraryLoaded) void loadLibrary();
      // A scan to the browser just finished: the list again, and ours opens.
      const finished = progress?.dest === 'browser' && progress.state === 'done' && was?.state === 'running';
      if (finished) {
        const id = progress.id;
        void loadScans().then(() => {
          if (id != null && id === mine) {
            mine = null;
            if (view.scans.some((s) => s.id === id)) set({ dialog: { kind: 'view', id } });
          }
        });
      }
    },
    open(d) {
      if (d.kind === 'glass' || d.kind === 'feeder') void loadLibrary();
      if (d.kind === 'view') void loadScans();
      set({ dialog: d, error: null });
    },
    close() {
      if (view.dialog || view.error) set({ dialog: null, error: null });
    },
    async putOnGlass(name) {
      const r = await send('/api/glass', glassBody(name));
      if (r) set({ glass: name, settings: { ...view.settings, source: 'glass', duplex: false } });
      return !!r;
    },
    async loadFeeder(sheets) {
      const r = await send('/api/feeder', feederBody(sheets));
      if (r) {
        const two = sheets.some((s) => !!s.back);
        set({ feeder: [...sheets], settings: sheets.length ? { ...view.settings, source: 'feeder', duplex: two } : view.settings });
      }
      return !!r;
    },
    async lay(on, front, back) {
      const both = on === 'feeder' && Boolean(back);
      return await place(on, '/api/lay', { on, front, ...(both ? { back } : {}) }, both) !== null;
    },
    layPicture: (on, picture, back = false) => place(on, `/api/paper/${on}`, picture, back),
    settle(s) {
      set({ settings: { ...view.settings, ...s } });
    },
    async scan() {
      const r = await send('/api/scan', scanBody(view.settings));
      if (!r) return false;
      try {
        const st = (await r.json()) as ScanState;
        mine = typeof st.id === 'number' ? st.id : null;
        if (st.state) set({ progress: st });
      } catch { mine = null; }
      return true;
    },
  };
}
