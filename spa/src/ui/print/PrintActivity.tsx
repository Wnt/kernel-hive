import { useCallback, useEffect, useRef, useState, type CSSProperties, type MouseEvent } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { reach } from '../../analytics';
import { useMuseum } from '../../state/store';
import { LOCAL_KEYS_ATTR } from '../grid/StreamView/keyboardLock';
import {
  applyEvents, BESIDE_FEATURES, BESIDE_TARGET, noticeText, pageOutcome, pagesBaseline, pollUrl,
  PAGES_GIVE_UP_MS, PAGES_POLL_MS, POLL_MS, PRINTED_LINGER_MS, PRINTER_ID, PRINTER_PATH,
  type Notice, type PagesAnswer, type PrintActivityAnswer,
} from './printActivity';

// The print notice on a station page (printActivity.ts has the why). Mounted by
// StreamView inside the stage, so it stays visible in fullscreen. It never takes
// focus: it is announced politely (role=status), and its buttons carry
// LOCAL_KEYS_ATTR so Enter/Space work on them once a visitor chooses to focus
// one, while every other key keeps going to the guest.

const local = { [LOCAL_KEYS_ATTR]: '' };

/** Polls /print-activity for this station; the notice, and a way to close it. */
function usePrintNotice(station: string, enabled: boolean) {
  const [notice, setNotice] = useState<Notice | null>(null);
  const dismissed = useRef(new Set<string>());
  const since = useRef<number | null>(null);

  useEffect(() => {
    if (!enabled) return;
    let stopped = false;
    let timer = 0;
    const tick = async () => {
      if (document.visibilityState === 'visible') {
        try {
          const r = await fetch(pollUrl(station, since.current), { credentials: 'same-origin', cache: 'no-store' });
          if (r.status === 401 || r.status === 403 || r.status === 404) stopped = true; // not for this visitor
          if (r.ok) {
            const a = (await r.json()) as PrintActivityAnswer;
            if (a.events.length) {
              reach('station.print.jobSeen');
              setNotice((n) => applyEvents(n, a.events, station, dismissed.current));
            }
            since.current = a.seq;
          }
        } catch { /* offline for a moment: the cursor keeps the events for the next poll */ }
      }
      if (!stopped) timer = window.setTimeout(() => void tick(), POLL_MS);
    };
    void tick();
    return () => { stopped = true; clearTimeout(timer); };
  }, [station, enabled]);

  // A job on its way: watch the printer's output bin for the page.
  const job = notice?.job;
  const waiting = notice?.stage === 'printing' || notice?.stage === 'sent';
  useEffect(() => {
    if (!job || !waiting) return;
    let stopped = false;
    let timer = 0;
    let baseline: number | null = null;
    const began = Date.now();
    const check = async () => {
      try {
        const r = await fetch(`/mfp/${PRINTER_ID}/api/pages`, { credentials: 'same-origin', cache: 'no-store' });
        const pages = r.ok ? ((await r.json()) as PagesAnswer) : null;
        if (pages && baseline === null) baseline = pagesBaseline(pages);
        else if (pages && baseline !== null) {
          const out = pageOutcome(pages, baseline);
          if (out) {
            setNotice((n) => (n?.job === job ? { ...n, stage: out } : n));
            return;
          }
        }
      } catch { /* try again */ }
      if (!stopped && Date.now() - began < PAGES_GIVE_UP_MS) timer = window.setTimeout(() => void check(), PAGES_POLL_MS);
    };
    void check();
    return () => { stopped = true; clearTimeout(timer); };
  }, [job, waiting]);

  // A printed notice goes away on its own; a printing one waits for the visitor.
  const stage = notice?.stage;
  useEffect(() => {
    if (stage !== 'printed' || !job) return;
    const t = window.setTimeout(() => {
      dismissed.current.add(job);
      setNotice((n) => (n?.job === job ? null : n));
    }, PRINTED_LINGER_MS);
    return () => clearTimeout(t);
  }, [stage, job]);

  const dismiss = useCallback(() => {
    setNotice((n) => {
      if (n) dismissed.current.add(n.job);
      return null;
    });
  }, []);
  return { notice, dismiss };
}

/** A mouse click leaves focus on the button; give the keyboard back to the guest. */
function releaseFocus(e: MouseEvent<HTMLElement>) {
  if (e.detail > 0) e.currentTarget.blur();
}

export function PrintActivity({ osId }: { osId: string }) {
  const prints = useMuseum((s) => s.vms.find((v) => v.id === osId)?.print === 'client');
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
      <Link
        to={PRINTER_PATH}
        {...local}
        className="print-pill"
        style={S.pill}
        title="This station prints to the HP M477 over the retronet: open the printer"
        onClick={() => reach('station.print.pill', 'act')}
      >
        {'\u{1F5A8}\uFE0E Prints to the HP M477 \u2192'}
      </Link>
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
  pill: {
    position: 'absolute', left: 'max(10px, env(safe-area-inset-left))', bottom: 'max(10px, env(safe-area-inset-bottom))',
    zIndex: 62, padding: '4px 10px', borderRadius: 999, fontSize: 12, textDecoration: 'none',
    background: 'rgba(251,249,243,0.9)', color: 'var(--ink)', backdropFilter: 'blur(8px)',
    border: '1px solid var(--line)', boxShadow: '0 4px 14px rgba(20,16,10,0.18)',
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
