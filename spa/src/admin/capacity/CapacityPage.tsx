import { useCallback, useEffect, useRef, useState } from 'react';
import { AdminNav } from '../AdminNav';
import '../AdminPage.css';
import { WalkinAdminError } from '../walkinAdminApi';
import '../WalkinAdminPanel.css';
import { changeLimits, fetchCapacity, fetchHistory, type CapacityStatus, type History } from './capacityApi';
import './capacity.css';
import { clock, percent, type Series } from './chartScale';
import { LoadChart } from './LoadChart';

const RANGES = [6, 12, 24, 48];
const STATUS_MS = 10000;
const HISTORY_MS = 60000;

const some: Record<'cpu' | 'io' | 'memory', Series> = {
  cpu: { key: 'cpu_some', label: 'something waited' },
  io: { key: 'io_some', label: 'something waited' },
  memory: { key: 'memory_some', label: 'something waited' },
};
const CHARTS: Array<{ title: string; note: string; series: Series[] }> = [
  {
    title: 'Machines waiting for the CPU', series: [{ key: 'machines_wait', label: 'the machines waited' }],
    note: 'Of the time the machines wanted a core, the share they had to wait for one. At 30 % they run at 70 % of the speed they ask for. Sleeping machines are left out. The load guard goes by this.',
  },
  { title: 'Anything waiting for the CPU', series: [some.cpu], note: 'The share of the time in which at least one task on the host, a build or a backup too, had to wait for a core.' },
  {
    title: 'Waiting for the disks', series: [some.io, { key: 'io_full', label: 'everything waited' }],
    note: 'The share of the time in which at least one task, or every task that had work, stood still for a read or a write.',
  },
  {
    title: 'Waiting for memory', series: [some.memory, { key: 'memory_full', label: 'everything waited' }],
    note: 'The share of the time lost to finding free memory. Anything above zero for long means there is too little of it.',
  },
  { title: 'In use', series: [{ key: 'cpu_used', label: 'CPU' }, { key: 'memory_used', label: 'memory' }], note: 'How much of all cores and of all memory is in use.' },
];
const COLUMNS: Series[] = [
  { key: 'machines_wait', label: 'Machines wait' }, { key: 'cpu_some', label: 'CPU wait' }, { key: 'io_some', label: 'Disk wait' }, { key: 'io_full', label: 'Disk, all' },
  { key: 'memory_some', label: 'Memory wait' }, { key: 'memory_full', label: 'Memory, all' },
  { key: 'cpu_used', label: 'CPU used' }, { key: 'memory_used', label: 'Memory used' },
];

function Switch({ label, on, busy, onChange }: { label: string; on: boolean; busy: boolean; onChange: (on: boolean) => void }) {
  return (
    <div className="wa-switch" role="radiogroup" aria-label={label}>
      {[false, true].map((value) => (
        <button
          key={String(value)}
          type="button"
          role="radio"
          aria-checked={value === on}
          className={`wa-switch-opt${value === on ? ' active' : ''}`}
          disabled={busy}
          onClick={() => { if (value !== on) onChange(value); }}
        >
          {value ? 'On' : 'Off'}
        </button>
      ))}
    </div>
  );
}

function WaitLimit({ value, busy, onChange }: { value: number; busy: boolean; onChange: (value: number) => void }) {
  const [typed, setTyped] = useState(String(value));
  useEffect(() => setTyped(String(value)), [value]);
  const next = Number(typed);
  const valid = Number.isInteger(next) && next >= 5 && next <= 95;
  return (
    <form className="cap-limit" onSubmit={(event) => { event.preventDefault(); if (valid && next !== value) onChange(next); }}>
      <label htmlFor="cap-limit">Full load is when the machines wait</label>
      <input id="cap-limit" className="wa-purge-input" type="number" min={5} max={95} step={1} value={typed} onChange={(event) => setTyped(event.target.value)} />
      <span>% of the time they want a core, over a minute</span>
      <button type="submit" className="wa-btn wa-btn--secondary" disabled={busy || !valid || next === value}>Set</button>
    </form>
  );
}

function InUse({ live }: { live: CapacityStatus['live'] }) {
  return (
    <section className="wa-card">
      <h2>Machines in use now: {live.inUse}</h2>
      {live.stations.length === 0 ? <p className="wa-note">Nobody is using a machine.</p> : (
        <table className="cap-live">
          <thead><tr><th scope="col">Machine</th><th scope="col">Using</th><th scope="col">In line</th><th scope="col">Time left</th></tr></thead>
          <tbody>
            {live.stations.map((row) => (
              <tr key={row.station}>
                <td><a href={`/os/${row.station}`}>{row.station}</a></td>
                <td>{row.players}</td>
                <td>{row.waiting}</td>
                <td>{row.secondsLeft === null ? '–' : `${Math.ceil(row.secondsLeft / 60)} min`}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
      <p className="wa-note">Pages open at a machine through the public address. The home network and walk-in copies are not counted.</p>
    </section>
  );
}

function Now({ status: { now, tenMinutes } }: { status: CapacityStatus }) {
  const row = (label: string, key: Series['key']) => (
    <div key={label}>
      <dt>{label}</dt>
      <dd>{now ? percent(now[key]) : '–'}<small>{tenMinutes ? `${percent(tenMinutes[key])} over 10 min` : 'no 10 min average yet'}</small></dd>
    </div>
  );
  return (
    <section className="wa-card">
      <h2>The host now</h2>
      <dl className="cap-stats">
        {row('Machines waiting for the CPU', 'machines_wait')}
        {row('Anything waiting for the CPU', 'cpu_some')}
        {row('Waiting for the disks', 'io_some')}
        {row('Waiting for memory', 'memory_some')}
        {row('CPU in use', 'cpu_used')}
        {row('Memory in use', 'memory_used')}
      </dl>
    </section>
  );
}

/** Runs `load` now and every `ms` while the page is looked at. */
function usePolling(load: () => void, ms: number) {
  useEffect(() => {
    load();
    const timer = window.setInterval(() => { if (!document.hidden) load(); }, ms);
    return () => window.clearInterval(timer);
  }, [load, ms]);
}

export function CapacityPage() {
  const [status, setStatus] = useState<CapacityStatus | null>(null);
  const [history, setHistory] = useState<History | null>(null);
  const [hours, setHours] = useState(RANGES[0]);
  const [at, setAt] = useState<number | null>(null);
  const [busy, setBusy] = useState(false);
  const [problem, setProblem] = useState<string | null>(null);
  const [forbidden, setForbidden] = useState(false);
  /** An answer to a question asked before the last change is out of date. */
  const change = useRef(0);

  const failed = useCallback((error: unknown) => {
    if (error instanceof WalkinAdminError && (error.status === 401 || error.status === 403)) setForbidden(true);
    else setProblem(error instanceof Error ? error.message : 'unknown error');
  }, []);
  const loadStatus = useCallback(() => {
    const mine = change.current;
    fetchCapacity().then((doc) => { if (mine === change.current) { setStatus(doc); setProblem(null); } }, failed);
  }, [failed]);
  const wanted = useRef(hours);
  const loadHistory = useCallback(() => {
    wanted.current = hours;
    fetchHistory(hours).then((doc) => { if (wanted.current === doc.hours) setHistory(doc); }, failed);
  }, [failed, hours]);
  usePolling(loadStatus, STATUS_MS);
  usePolling(loadHistory, HISTORY_MS);

  const set = (limits: Parameters<typeof changeLimits>[0]) => {
    change.current += 1;
    setBusy(true);
    changeLimits(limits).then((doc) => { setStatus(doc); setProblem(null); }, failed).finally(() => setBusy(false));
  };

  return (
    <div className="admin-page-scroll">
      <AdminNav />
      <div className="admin-page cap-page">
        <header className="admin-page-head">
          <h1>Capacity</h1>
          <p className="admin-page-sub">Who may use a machine when many want to, and how busy the host is.</p>
        </header>
        <div className="wa-panel">
          {forbidden && <p className="wa-status wa-status--err">Admin sign-in required. <a href="/login">Sign in</a>.</p>}
          {problem && <p className="wa-status wa-status--err" role="alert">Could not reach the server: {problem}</p>}
          {!status && !forbidden && !problem && <p className="wa-status">Loading…</p>}
          {status && !forbidden && (
            <>
              <section className="wa-card">
                <h2>Turns of 60 minutes</h2>
                <Switch label="Turns of 60 minutes" on={status.turns} busy={busy || !status.turnsReady} onChange={(turns) => set({ turns })} />
                {!status.turnsReady && <p className="wa-note">Turns cannot be switched on yet: the machines are still getting the update they need.</p>}
                <p className="wa-note">
                  {status.turns
                    ? 'One visitor uses a machine at a time, for 60 minutes at most. The others wait in a line and see their place in it.'
                    : 'Any number of visitors use the same machine at once, for as long as they like.'}
                </p>
                <p className="wa-note">
                  When it is switched on, whoever came to a machine first goes on with a full hour and the others move into its line. When nobody waits, an
                  ended turn can be started again at once. Admins and the home network are never held back, and the printer is used by everybody together.
                </p>
              </section>
              <section className="wa-card">
                <h2>Load guard</h2>
                <Switch label="Load guard" on={status.guard} busy={busy} onChange={(guard) => set({ guard })} />
                <p className="wa-note">
                  {status.guard
                    ? 'At full load, a machine nobody is using stays paused and cannot be opened. Those in use go on, and so do their lines.'
                    : 'Every machine wakes up for whoever opens it, however busy the host is.'}
                </p>
                <p className="wa-note">
                  A machine that waits for a core runs slow and stutters. The guard closes within a minute when those running wait too much.
                </p>
                <WaitLimit value={status.waitLimit} busy={busy} onChange={(waitLimit) => set({ waitLimit })} />
                <p className={`cap-state${status.guard && status.hostFull ? ' is-full' : ''}`} role="status">
                  {status.waiting === null ? 'Not measured yet. ' : `Now ${percent(status.waiting)}. `}
                  {!status.guard ? 'The guard is off.'
                    : status.hostFull ? `No new machines open until it has been below ${status.opensBelow} % for three minutes.` : 'New machines open as usual.'}
                </p>
              </section>
              <InUse live={status.live} />
              <Now status={status} />
            </>
          )}
          {history && !forbidden && (
            <>
              <div className="cap-range">
                <h2>The last {history.hours} hours</h2>
                <div className="wa-switch" role="radiogroup" aria-label="Time range">
                  {RANGES.map((range) => (
                    <button
                      key={range}
                      type="button"
                      role="radio"
                      aria-checked={range === hours}
                      className={`wa-switch-opt${range === hours ? ' active' : ''}`}
                      onClick={() => setHours(range)}
                    >
                      {range} h
                    </button>
                  ))}
                </div>
              </div>
              {CHARTS.map((chart) => <LoadChart key={chart.title} {...chart} history={history} at={at} onAt={setAt} />)}
              <details className="wa-card">
                <summary>The same readings as a table</summary>
                <div className="cap-table">
                  <table>
                    <thead><tr><th scope="col">Time</th>{COLUMNS.map(({ key, label }) => <th key={key} scope="col">{label}</th>)}</tr></thead>
                    <tbody>
                      {[...history.points].reverse().map((p) => (
                        <tr key={p.t}><td>{clock(p.t, true)}</td>{COLUMNS.map(({ key }) => <td key={key}>{percent(p[key])}</td>)}</tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </details>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
