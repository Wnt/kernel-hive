// ============================================================================
//  ScannerDialogs — the M477's scanner, for a visitor (E4)
//  ---------------------------------------------------------------------------
//  Four dialogs over the stage, one at a time (scannerStore.ts `dialog`):
//    glass   choose a document of the library and lay it on the glass (the
//            drawing's lid, or "Put a document on the glass" in the panel);
//    feeder  stack 1..N sheets, one- or two-sided, into the document feeder
//            (the drawing's feeder, or "Load the feeder" in the panel);
//    scan    scan to this browser: source, colour, resolution, two-sided,
//            then the progress; when it is done the scan opens in
//    view    the scans kept, one at a time, every image with a Download link.
//  A copy is not here: it is the printer's own, from Copy on its live screen.
//  Every dialog owns the keyboard while it is open (Modal.tsx).
// ============================================================================

import { useState } from 'react';
import type { DeviceHardware } from '../deviceTypes';
import { Modal } from './Modal';
import {
  canScan, FEEDER_MAX, RESOLUTIONS, scanCaption, scanProgress, titleOf,
  type FeederSheet, type Original, type ScanSettings,
} from './scanner';
import type { ScannerPort, ScannerView } from './scannerStore';
import { useScanner } from './useScanner';

export function ScannerDialogs({ hardware }: { hardware: DeviceHardware }) {
  const [view, port] = useScanner(hardware);
  const d = view.dialog;
  if (!d) return null;
  if (d.kind === 'glass') return <GlassDialog view={view} port={port} />;
  if (d.kind === 'feeder') return <FeederDialog view={view} port={port} />;
  if (d.kind === 'scan') return <ScanDialog view={view} port={port} />;
  return <ScanViewer view={view} port={port} id={d.id} />;
}

function Library({ library, pick, current, label }: {
  library: Original[]; pick: (name: string) => void; current?: string | null; label: (o: Original) => string;
}) {
  if (library.length === 0) return <p className="dev-svc-note" role="status">Loading the documents…</p>;
  return (
    <ul className="scan-library" data-testid="m477-library">
      {library.map((o) => (
        <li key={o.name}>
          <button
            type="button"
            className="scan-doc"
            aria-pressed={current === undefined ? undefined : current === o.name}
            aria-label={label(o)}
            onClick={() => pick(o.name)}
          >
            <img src={o.preview} alt="" width={124} height={176} loading="lazy" />
            <span>{o.title}</span>
          </button>
        </li>
      ))}
    </ul>
  );
}

function Problem({ error }: { error: string | null }) {
  return error ? <p className="dev-svc-error" role="alert">{error}</p> : null;
}

function GlassDialog({ view, port }: { view: ScannerView; port: ScannerPort }) {
  const put = (name: string | null) => { void port.putOnGlass(name).then((ok) => { if (ok) port.close(); }); };
  return (
    <Modal title="The scanner glass" onClose={port.close} testId="m477-glass-dialog">
      <p className="sheet-caption" role="status">
        {view.glass ? `On the glass: ${titleOf(view.library, view.glass)}.` : 'The glass is empty.'}{' '}
        Choose a document to lay face down on the glass. The library has six; uploads are not possible.
      </p>
      <Library library={view.library} current={view.glass} pick={put}
        label={(o) => `Lay ${o.title} on the glass`} />
      <Problem error={view.error} />
      <div className="sheet-nav">
        <button type="button" className="sheet-btn" disabled={!view.glass || view.sending} onClick={() => put(null)}>
          Take the document off the glass
        </button>
      </div>
    </Modal>
  );
}

function FeederDialog({ view, port }: { view: ScannerView; port: ScannerPort }) {
  const [sheets, setSheets] = useState<FeederSheet[]>([]);
  const [twoSided, setTwoSided] = useState(false);
  const title = (n: string | null | undefined) => titleOf(view.library, n);
  const last = sheets[sheets.length - 1];
  const wantsBack = twoSided && last != null && !last.back;
  const add = (name: string) => {
    if (wantsBack) setSheets([...sheets.slice(0, -1), { ...last, back: name }]);
    else if (sheets.length < FEEDER_MAX) setSheets([...sheets, { front: name }]);
  };
  const load = (s: FeederSheet[]) => { void port.loadFeeder(s).then((ok) => { if (ok) port.close(); }); };
  const loaded = view.feeder.length;
  return (
    <Modal title="The document feeder" onClose={port.close} testId="m477-feeder-dialog">
      <p className="sheet-caption" role="status">
        {loaded ? `In the feeder: ${loaded} ${loaded === 1 ? 'sheet' : 'sheets'}.` : 'The feeder is empty.'}{' '}
        Pick documents in the order they should feed{twoSided ? ', each sheet its front and then its back' : ''}.
      </p>
      <label className="scan-check">
        <input type="checkbox" checked={twoSided} onChange={(e) => setTwoSided(e.target.checked)} /> Two-sided sheets
      </label>
      <Library library={view.library} pick={add}
        label={(o) => (wantsBack ? `Back of sheet ${sheets.length}: ${o.title}` : `Add a sheet: ${o.title}`)} />
      <ol className="scan-stack" aria-label="Sheets to load, first one fed first" data-testid="m477-feeder-stack">
        {sheets.map((s, i) => (
          <li key={i}>{title(s.front)}{s.back ? ` / back: ${title(s.back)}` : twoSided ? ' / back: (choose)' : ''}</li>
        ))}
      </ol>
      <Problem error={view.error} />
      <div className="sheet-nav">
        <button type="button" className="sheet-btn" disabled={sheets.length === 0} onClick={() => setSheets(sheets.slice(0, -1))}>
          Remove the last sheet
        </button>
        <button type="button" className="sheet-btn" disabled={sheets.length === 0 || view.sending} onClick={() => load(sheets)}>
          {sheets.length ? `Load ${sheets.length} ${sheets.length === 1 ? 'sheet' : 'sheets'}` : 'Load'}
        </button>
        <button type="button" className="sheet-btn" disabled={loaded === 0 || view.sending} onClick={() => load([])}>
          Take the document out
        </button>
      </div>
    </Modal>
  );
}

function Choice<T extends string | number>({ legend, name, value, options, set, disabled }: {
  legend: string; name: string; value: T; options: readonly { v: T; label: string }[]; set: (v: T) => void; disabled?: boolean;
}) {
  return (
    <fieldset className="scan-choice" disabled={disabled}>
      <legend>{legend}</legend>
      {options.map((o) => (
        <label key={String(o.v)}>
          <input type="radio" name={name} checked={value === o.v} onChange={() => set(o.v)} /> {o.label}
        </label>
      ))}
    </fieldset>
  );
}

function ScanDialog({ view, port }: { view: ScannerView; port: ScannerPort }) {
  const s = view.settings;
  const busy = view.progress?.state === 'running';
  const blocked = canScan(s, view.glass, view.feeder, busy || view.sending);
  const set = (p: Partial<ScanSettings>) => port.settle(p);
  const feederN = view.feeder.length;
  return (
    <Modal title="Scan to this browser" onClose={port.close} testId="m477-scan-dialog">
      <p className="sheet-caption">
        On the glass: {view.glass ? titleOf(view.library, view.glass) : 'nothing'}.{' '}
        In the feeder: {feederN ? `${feederN} ${feederN === 1 ? 'sheet' : 'sheets'}` : 'nothing'}.{' '}
        <button type="button" className="sheet-btn" onClick={() => port.open({ kind: 'glass' })}>Glass…</button>{' '}
        <button type="button" className="sheet-btn" onClick={() => port.open({ kind: 'feeder' })}>Feeder…</button>
      </p>
      <div className="scan-form">
        <Choice legend="Scan from" name="scan-source" value={s.source} set={(v) => set({ source: v })} disabled={busy}
          options={[{ v: 'glass', label: 'Glass' }, { v: 'feeder', label: 'Document feeder' }]} />
        <Choice legend="Colour" name="scan-color" value={s.color} set={(v) => set({ color: v })} disabled={busy}
          options={[{ v: 'color', label: 'Colour' }, { v: 'grey', label: 'Greyscale' }]} />
        <Choice legend="Resolution" name="scan-res" value={s.res} set={(v) => set({ res: v })} disabled={busy}
          options={RESOLUTIONS.map((r) => ({ v: r, label: `${r} dpi` }))} />
        <fieldset className="scan-choice" disabled={busy || s.source !== 'feeder'}>
          <legend>Sides</legend>
          <label>
            <input type="checkbox" checked={s.source === 'feeder' && s.duplex} onChange={(e) => set({ duplex: e.target.checked })} />{' '}
            Both sides (feeder only)
          </label>
        </fieldset>
      </div>
      <p className="sheet-caption" role="status" aria-live="polite" data-testid="m477-scan-progress">
        {scanProgress(view.progress) || blocked || 'Ready to scan.'}
      </p>
      <Problem error={view.error} />
      <div className="sheet-nav">
        <button type="button" className="sheet-btn" disabled={!!blocked} onClick={() => void port.scan()}>Scan</button>
        {view.scans.length > 0 && (
          <button type="button" className="sheet-btn" onClick={() => port.open({ kind: 'view', id: view.scans[0].id })}>
            Earlier scans
          </button>
        )}
      </div>
    </Modal>
  );
}

function ScanViewer({ view, port, id }: { view: ScannerView; port: ScannerPort; id: number }) {
  const scans = view.scans;
  const at = Math.max(0, scans.findIndex((s) => s.id === id));
  const scan = scans[at];
  const go = (to: number) => { if (to >= 0 && to < scans.length) port.open({ kind: 'view', id: scans[to].id }); };
  const keys = (e: React.KeyboardEvent) => {
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') { go(at + 1); e.preventDefault(); }
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') { go(at - 1); e.preventDefault(); }
  };
  return (
    <Modal title="Your scans" onClose={port.close} testId="m477-scan-viewer" wide onKeyDown={keys}>
      {!scan ? (
        <p className="sheet-caption" role="status">No scans yet.</p>
      ) : (
        <>
          <p className="sheet-caption" role="status" data-testid="m477-scan-caption">
            {scanCaption(scan, view.library)} ({at + 1} of {scans.length}, newest first)
          </p>
          <div className="sheet-pages">
            {scan.images.map((img, i) => (
              <figure key={img.file} className="sheet-page">
                <img src={img.url} alt={`Scanned image ${i + 1} of scan ${scan.id}`} data-testid="m477-scan-image" />
                <figcaption>
                  Image {i + 1}{img.w && img.h ? ` · ${img.w} × ${img.h}` : ''}{' '}
                  <a href={img.url} download={img.file} className="sheet-btn" aria-label={`Download image ${i + 1} of scan ${scan.id}`}>
                    Download
                  </a>
                </figcaption>
              </figure>
            ))}
          </div>
        </>
      )}
      <nav className="sheet-nav" aria-label="Scans">
        <button type="button" className="sheet-btn" disabled={at <= 0} onClick={() => go(at - 1)}>Newer</button>
        <button type="button" className="sheet-btn" disabled={at >= scans.length - 1} onClick={() => go(at + 1)}>Older</button>
        <button type="button" className="sheet-btn" onClick={() => port.open({ kind: 'scan' })}>Scan again…</button>
      </nav>
    </Modal>
  );
}
