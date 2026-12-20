// ============================================================================
//  SheetViewer — the printed sheets, looked at
//  ---------------------------------------------------------------------------
//  An accessible modal over the stage. Opened by the output bin (the sheets
//  the visitor just took) or by the "Printed pages" button (every sheet the
//  unit printed since its last start, with a strip of them all that marks the
//  ones still in the bin). One sheet at a time, newest first; the two
//  sides of a duplex sheet sit side by side as ONE sheet; every page has a
//  Download link. While it is open it owns the keyboard (data-key-owner), so
//  arrows and Tab never reach the guest; Escape closes it on key-up, because
//  the stream's forwarder consumes Escape on key-down. Under each sheet, where
//  it came from (E6, sheets.ts originText): "Sent by <station> (...)", a copy
//  or a printer report; in the strip, the sheets of one job sit together.
// ============================================================================

import { useCallback, useEffect, useRef } from 'react';
import { createPortal } from 'react-dom';
import { useMuseum } from '../../../state/store';
import type { DeviceHardware } from '../deviceTypes';
import { groupJobs, originText, sheetCaption } from './sheets';
import { useSheets } from './useSheets';

export function SheetViewer({ hardware }: { hardware: DeviceHardware }) {
  const [{ viewer }, port] = useSheets(hardware);
  const panel = useRef<HTMLDivElement>(null);
  const opener = useRef<Element | null>(null);
  const open = viewer != null;
  const vms = useMuseum((st) => st.vms);
  const titleOf = useCallback((id: string) => vms.find((v) => v.id === id)?.displayName, [vms]);

  useEffect(() => {
    if (!open) return undefined;
    opener.current = document.activeElement;
    panel.current?.focus();
    const onUp = (e: KeyboardEvent) => { if (e.key === 'Escape') port.close(); };
    window.addEventListener('keyup', onUp);
    return () => {
      window.removeEventListener('keyup', onUp);
      const back = opener.current;
      if (back instanceof HTMLElement && back.isConnected) back.focus();
    };
  }, [open, port]);

  if (!viewer) return null;
  const { sheets, at, reason } = viewer;
  const sheet = sheets[at];
  const go = (to: number) => port.show(to);
  const onKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') { go(at + 1); e.preventDefault(); }
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') { go(at - 1); e.preventDefault(); }
    else if (e.key === 'Escape') { port.close(); e.preventDefault(); }
    else if (e.key === 'Tab') trapTab(e, panel.current);
  };

  // In the document body: the stage is a scroller with layout containment, which
  // would carry a fixed layer away with its content.
  return createPortal(
    <div className="sheet-scrim" onClick={(e) => { if (e.target === e.currentTarget) port.close(); }}>
      <div
        ref={panel}
        className="sheet-viewer"
        role="dialog"
        aria-modal="true"
        aria-labelledby="sheet-title"
        tabIndex={-1}
        data-key-owner=""
        data-testid="m477-sheet-viewer"
        onKeyDown={onKeyDown}
      >
        <header className="sheet-head">
          <h2 id="sheet-title">
            {reason === 'taken'
              ? `You took ${sheets.length === 1 ? 'a sheet' : `${sheets.length} sheets`} from the output bin`
              : 'Printed pages'}
          </h2>
          <button type="button" className="sheet-btn" onClick={() => port.close()}>Close</button>
        </header>
        <p className="sheet-caption" role="status" data-testid="m477-sheet-caption">
          {sheetCaption(sheet, at, sheets.length)}
        </p>
        {originText(sheet.origin, titleOf) && (
          <p className="sheet-origin" data-testid="m477-sheet-origin">{originText(sheet.origin, titleOf)}</p>
        )}
        {reason === 'list' && sheets.length > 1 && (
          <ul className="sheet-strip" aria-label="Every printed sheet, newest first, by job" data-testid="m477-printed-list">
            {groupJobs(sheets).map((g) => (
              <li key={`${g.job ?? 'x'}-${g.first}`} className="sheet-job" data-job={g.job ?? undefined}>
                <ul className="sheet-job-sheets" aria-label={originText(g.sheets[0].origin, titleOf) ?? 'Sheets'}>
                  {g.sheets.map((s, k) => {
                    const i = g.first + k;
                    return (
                      <li key={s.key}>
                        <button
                          type="button"
                          className="sheet-thumb"
                          aria-current={i === at}
                          onClick={() => go(i)}
                          aria-label={`${sheetCaption(s, i, sheets.length)}${s.inBin ? ', in the output bin' : ''}`}
                          title={originText(s.origin, titleOf) ?? undefined}
                        >
                          <img src={s.pages[0].url} alt="" loading="lazy" width={54} height={76} />
                          {s.inBin && <span className="sheet-badge">In bin</span>}
                        </button>
                      </li>
                    );
                  })}
                </ul>
              </li>
            ))}
          </ul>
        )}
        <div className="sheet-pages">
          {sheet.pages.map((p) => (
            <figure key={p.serial} className="sheet-page">
              <img
                src={p.url}
                alt={`Printed page ${p.serial}${p.face ? `, ${p.face} side` : ''}`}
                data-testid="m477-sheet-image"
              />
              <figcaption>
                {p.face ? `${p.face === 'front' ? 'Front' : 'Back'} · ` : ''}Page {p.serial}{' '}
                <a href={p.url} download={p.image} className="sheet-btn" aria-label={`Download page ${p.serial}`}>Download</a>
              </figcaption>
            </figure>
          ))}
        </div>
        <nav className="sheet-nav" aria-label="Sheets">
          <button type="button" className="sheet-btn" disabled={at <= 0} onClick={() => go(at - 1)}>Newer</button>
          <button type="button" className="sheet-btn" disabled={at >= sheets.length - 1} onClick={() => go(at + 1)}>Older</button>
        </nav>
      </div>
    </div>,
    document.body,
  );
}

/** Keep Tab inside the dialog. */
function trapTab(e: React.KeyboardEvent, root: HTMLElement | null) {
  const items = [...(root?.querySelectorAll<HTMLElement>('button:not(:disabled), a[href]') ?? [])];
  if (items.length === 0) { e.preventDefault(); return; }
  const first = items[0], last = items[items.length - 1];
  const at = document.activeElement;
  if (e.shiftKey && (at === first || at === root)) { last.focus(); e.preventDefault(); }
  else if (!e.shiftKey && at === last) { first.focus(); e.preventDefault(); }
}
