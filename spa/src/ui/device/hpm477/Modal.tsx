// ============================================================================
//  Modal — the scanner dialogs' shell (as SheetViewer's)
//  ---------------------------------------------------------------------------
//  An accessible modal in the document body (the stage is a scroller with
//  layout containment, which would carry a fixed layer away). While it is open
//  it owns the keyboard (data-key-owner), so arrows, letters and Tab never
//  reach the guest; Tab stays inside; Escape closes it on key-up, because the
//  stream's forwarder consumes Escape on key-down. Focus goes back to whatever
//  opened it.
// ============================================================================

import { useEffect, useRef, type ReactNode } from 'react';
import { createPortal } from 'react-dom';

export function Modal({ title, onClose, testId, wide, onKeyDown, children }: {
  title: string;
  onClose: () => void;
  testId: string;
  wide?: boolean;
  /** Keys the dialog handles itself (paging); Escape and Tab are handled here. */
  onKeyDown?: (e: React.KeyboardEvent) => void;
  children: ReactNode;
}) {
  const panel = useRef<HTMLDivElement>(null);
  const close = useRef(onClose);
  close.current = onClose;
  const titleId = `${testId}-title`;

  useEffect(() => {
    const opener = document.activeElement;
    panel.current?.focus();
    const onUp = (e: KeyboardEvent) => { if (e.key === 'Escape') close.current(); };
    window.addEventListener('keyup', onUp);
    return () => {
      window.removeEventListener('keyup', onUp);
      if (opener instanceof HTMLElement && opener.isConnected) opener.focus();
    };
  }, []);

  const keys = (e: React.KeyboardEvent) => {
    if (e.key === 'Escape') { close.current(); e.preventDefault(); return; }
    if (e.key === 'Tab') { trapTab(e, panel.current); return; }
    onKeyDown?.(e);
  };

  return createPortal(
    <div className="sheet-scrim" onClick={(e) => { if (e.target === e.currentTarget) close.current(); }}>
      <div
        ref={panel}
        className={`sheet-viewer${wide ? '' : ' scan-dialog'}`}
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        tabIndex={-1}
        data-key-owner=""
        data-testid={testId}
        onKeyDown={keys}
      >
        <header className="sheet-head">
          <h2 id={titleId}>{title}</h2>
          <button type="button" className="sheet-btn" onClick={() => close.current()}>Close</button>
        </header>
        {children}
      </div>
    </div>,
    document.body,
  );
}

const FOCUSABLE = 'button:not(:disabled), a[href], input:not(:disabled)';

/** Keep Tab inside the dialog. */
function trapTab(e: React.KeyboardEvent, root: HTMLElement | null) {
  const items = [...(root?.querySelectorAll<HTMLElement>(FOCUSABLE) ?? [])];
  if (items.length === 0) { e.preventDefault(); return; }
  const first = items[0], last = items[items.length - 1];
  const at = document.activeElement;
  if (e.shiftKey && (at === first || at === root)) { last.focus(); e.preventDefault(); }
  else if (!e.shiftKey && at === last) { first.focus(); e.preventDefault(); }
}
