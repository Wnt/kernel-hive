import { useCallback, useEffect, useRef, useState, type CSSProperties, type MouseEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { reach } from '../../analytics';
import { useMuseum } from '../../state/store';
import { LOCAL_KEYS_ATTR } from '../grid/StreamView/keyboardLock';
import {
  BESIDE_FEATURES, BESIDE_TARGET, finishedKeys, noticeFrom, noticeText,
  PRINTED_LINGER_MS, PRINTER_PATH, type Notice, type PrintActivityAnswer,
} from './printNotice';
import { watchPrints } from './printPoll';

// The print notice on a station page (printNotice.ts has the why). Mounted by
// StreamView inside the stage, so it stays visible in fullscreen. It never takes
// focus: it is announced politely (role=status), and its buttons carry
// LOCAL_KEYS_ATTR so Enter/Space work on them once a visitor chooses to focus
// one, while every other key keeps going to the guest.

const local = { [LOCAL_KEYS_ATTR]: '' };

/** Polls /print-activity for this station; the notice, and a way to close it. */
function usePrintNotice(station: string, enabled: boolean) {
  const [notice, setNotice] = useState<Notice | null>(null);
  // Jobs that never show: finished before this page opened, dismissed, or printed and lingered out.
  const ignore = useRef(new Set<string>());
  const last = useRef<PrintActivityAnswer | null>(null);
  const seen = useRef<string | null>(null);

  useEffect(() => {
    if (!enabled) return undefined;
    return watchPrints(station, (a, first) => {
      if (first) for (const k of finishedKeys(a)) ignore.current.add(k);
      last.current = a;
      const n = noticeFrom(a, ignore.current);
      if (n && n.job !== seen.current) {
        seen.current = n.job;
        reach('station.print.jobSeen');
      }
      setNotice((prev) => (prev?.job === n?.job && prev?.stage === n?.stage ? prev : n));
    });
  }, [station, enabled]);

  // A printed notice goes away on its own; a printing one waits for the visitor.
  const job = notice?.job;
  const stage = notice?.stage;
  useEffect(() => {
    if (stage !== 'printed' || !job) return;
    const t = window.setTimeout(() => {
      ignore.current.add(job);
      setNotice((n) => (n?.job === job ? (last.current ? noticeFrom(last.current, ignore.current) : null) : n));
    }, PRINTED_LINGER_MS);
    return () => clearTimeout(t);
  }, [stage, job]);

  const dismiss = useCallback(() => {
    setNotice((n) => {
      if (n) ignore.current.add(n.job);
      return null;
    });
  }, []);
  return { notice, dismiss };
}

/** A mouse click leaves focus on the button; give the keyboard back to the guest. */
function releaseFocus(e: MouseEvent<HTMLElement>) {
  if (e.detail > 0) e.currentTarget.blur();
}

/** How long the link to the printer stands on the picture; after that it is in the ☰ menu
 *  (PrinterMenuRow), as anywhere on the picture it would cover something of the guest's own. */
const PILL_MS = 8000;

const usePrints = (osId: string) => useMuseum((s) => s.vms.find((v) => v.id === osId)?.print === 'client');

/** The way to the printer in the station's menu. */
export function PrinterMenuRow({ osId, style }: { osId: string; style: CSSProperties }) {
  if (!usePrints(osId)) return null;
  return (
    <Link
      to={PRINTER_PATH}
      style={{ ...style, boxSizing: 'border-box', textDecoration: 'none' }}
      title="This station prints to the HP M477 over the retronet: open the printer"
      onClick={() => reach('station.print.pill', 'act')}
    >
      {'\u{1F5A8}\uFE0E Printer: HP M477'}
    </Link>
  );
}

export function PrintActivity({ osId }: { osId: string }) {
  const prints = usePrints(osId);
  const [pill, setPill] = useState(true);
  useEffect(() => {
    const t = window.setTimeout(() => setPill(false), PILL_MS);
    return () => clearTimeout(t);
  }, []);
  const { notice, dismiss } = usePrintNotice(osId, prints);
  const navigate = useNavigate();
  const shown = useRef<string | null>(null);
  useEffect(() => {
    if (notice && shown.current !== notice.job) {
      shown.current = notice.job;
      reach('station.print.noticeShown', 'show');
    }
  }, [notice]);
  if (!prints) return null;

  const openPrinter = () => {
    reach('station.print.openPrinter', 'act');
    navigate(PRINTER_PATH);
  };
  const openBeside = (e: MouseEvent<HTMLButtonElement>) => {
    reach('station.print.openBeside', 'act');
    const w = window.open(PRINTER_PATH, BESIDE_TARGET, BESIDE_FEATURES);
    if (!w) return navigate(PRINTER_PATH); // a blocked pop-up: go there instead
    w.focus();
    releaseFocus(e);
  };

  return (
    <>
      {pill && (
        <Link
          to={PRINTER_PATH}
          {...local}
          className="print-pill"
          style={S.pill}
          title="This station prints to the HP M477 over the retronet: open the printer"
          aria-label="Open the printer"
          onClick={() => reach('station.print.pill', 'act')}
        >
          {'\u{1F5A8}\uFE0E'}
        </Link>
      )}
      {notice && (
        <div role="status" aria-live="polite" className="print-notice" style={S.toast} data-stage={notice.stage}>
          <span style={S.text}>
            <span aria-hidden="true">{'\u{1F5A8}\uFE0E '}</span>
            {noticeText(notice.stage)}
          </span>
          <span style={S.actions}>
            <button type="button" {...local} style={S.primary} onClick={openPrinter}>Open printer</button>
            <button type="button" {...local} style={S.btn} onClick={openBeside}>Open beside</button>
            <button type="button" {...local} style={S.close} aria-label="Dismiss" title="Dismiss" onClick={dismiss}>×</button>
          </span>
        </div>
      )}
    </>
  );
}

const S: Record<string, CSSProperties> = {
  // As wide as the back button above it, so that it stands beside the picture and not on it.
  pill: {
    position: 'absolute', left: 'max(10px, env(safe-area-inset-left))', top: 'calc(max(10px, env(safe-area-inset-top)) + 52px)',
    zIndex: 60, boxSizing: 'border-box', width: 44, height: 44, display: 'flex', alignItems: 'center', justifyContent: 'center',
    borderRadius: 10, fontSize: 18, lineHeight: 1, textDecoration: 'none',
    background: 'rgba(251,249,243,0.9)', color: 'var(--ink)', backdropFilter: 'blur(8px)',
    border: '1px solid var(--line)', boxShadow: '0 6px 20px rgba(20,16,10,0.22)',
  },
  toast: {
    position: 'absolute', right: 'max(14px, env(safe-area-inset-right))', bottom: 'max(14px, env(safe-area-inset-bottom))',
    zIndex: 70, maxWidth: 'min(460px, calc(100% - 28px))', display: 'flex', flexWrap: 'wrap', alignItems: 'center', gap: 10,
    padding: '10px 12px', borderRadius: 10, fontSize: 14, lineHeight: 1.35,
    background: 'rgba(251,249,243,0.97)', color: 'var(--ink)', backdropFilter: 'blur(8px)',
    border: '1px solid var(--line-strong)', boxShadow: '0 6px 20px rgba(20,16,10,0.22)',
  },
  text: { flex: '1 1 200px' },
  actions: { display: 'flex', gap: 6, alignItems: 'center' },
  btn: {
    padding: '5px 10px', borderRadius: 6, fontSize: 13, cursor: 'pointer',
    background: 'transparent', color: 'inherit', border: '1px solid var(--line-strong)',
  },
  primary: {
    padding: '5px 10px', borderRadius: 6, fontSize: 13, cursor: 'pointer', fontWeight: 600,
    background: 'var(--accent-wash)', color: 'var(--accent-ink)', border: '1px solid var(--accent-line)',
  },
  close: { padding: '2px 8px', fontSize: 18, lineHeight: 1, cursor: 'pointer', background: 'transparent', color: 'inherit', border: 'none' },
};
