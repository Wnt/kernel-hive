import { useCallback, useEffect, useMemo, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { useMuseum } from '../../state/store';
import { AdminNav } from '../AdminNav';
import '../AdminPage.css';
import { clock } from '../capacity/chartScale';
import '../capacity/capacity.css';
import { WalkinAdminError } from '../walkinAdminApi';
import '../WalkinAdminPanel.css';
import { BarChart } from './BarChart';
import { fetchAllTime, fetchVisitors, type AllTime, type Bar, type Named, type VisitorReport, type WayIn } from './visitorsApi';
import { Deeds } from './Deeds';
import { Funnel } from './Funnel';
import { OutsideNumbers } from './OutsideNumbers';
import { Paths } from './Paths';
import { Visits } from './Visits';
import { Ways } from './Ways';
import { countryName, span, wayName, whole } from './visitorsFormat';
import './visitors.css';

const RANGES = [{ hours: 6, label: '6 h' }, { hours: 12, label: '12 h' }, { hours: 24, label: '24 h' }, { hours: 48, label: '48 h' }, { hours: 168, label: '7 d' }, { hours: 720, label: '30 d' }];
const VIEWS = [
  { key: '', label: 'Overview' }, { key: 'funnel', label: 'Funnel' }, { key: 'deeds', label: 'What they did' },
  { key: 'paths', label: 'Paths' }, { key: 'visits', label: 'Visits' }, { key: 'outside', label: 'YouTube and GitHub' },
];
const REFRESH_MS = 60000;
/** So many rows before "Show all". */
const FEW = 10;

const visitors = (bar: Bar) => bar.visitors;
const atMachines = (bar: Bar) => bar.atMachines;
const clicks = (bar: Bar) => bar.clicks;
const keys = (bar: Bar) => bar.keys;

function Shares({ title, rows, of, nameOf }: { title: string; rows: Named[]; of: number; nameOf: (name: string) => string }) {
  return (
    <section className="wa-card">
      <h2>{title}</h2>
      {rows.length === 0 ? <p className="wa-note">Nothing yet.</p> : (
        <ul className="vis-list">
          {rows.map((row) => (
            <li key={row.name}>
              <span>{nameOf(row.name)}</span>
              <b>{whole(row.visitors)}</b>
              <i style={{ width: `${Math.max(1, (100 * row.visitors) / Math.max(1, of))}%` }} />
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}

function Machines({ report, nameOf }: { report: VisitorReport; nameOf: (id: string) => string }) {
  const [all, setAll] = useState(false);
  const rows = all ? report.stations : report.stations.slice(0, FEW);
  return (
    <section className="wa-card">
      <h2>Most popular machines</h2>
      {rows.length === 0 ? <p className="wa-note">Nobody has used a machine in this time.</p> : (
        <div className="vis-scroll">
          <table className="cap-live">
            <thead><tr><th scope="col">Machine</th><th scope="col">Visitors</th><th scope="col">Time</th><th scope="col">Clicks</th><th scope="col">Keys</th></tr></thead>
            <tbody>
              {rows.map((row) => (
                <tr key={row.name}>
                  <td><a href={`/os/${row.name}`}>{nameOf(row.name)}</a></td>
                  <td>{whole(row.visitors)}</td><td>{span(row.seconds)}</td><td>{whole(row.clicks)}</td><td>{whole(row.keys)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {report.stations.length > FEW && (
        <button type="button" className="wa-btn wa-btn--secondary vis-more" onClick={() => setAll(!all)}>
          {all ? 'Show fewer' : `Show all ${report.stations.length}`}
        </button>
      )}
    </section>
  );
}

function AllTimeUse({ use, nameOf }: { use: AllTime; nameOf: (id: string) => string }) {
  const rows = Object.entries(use).sort(([, a], [, b]) => b.clicks + b.keys - a.clicks - a.keys);
  const sum = (key: 'clicks' | 'keys') => whole(rows.reduce((n, [, row]) => n + row[key], 0));
  return (
    <details className="wa-card">
      <summary>All input since August 2026: {sum('clicks')} clicks and {sum('keys')} key presses</summary>
      <p className="wa-note">The older counter, by machine and without dates. It has everybody in it, admins and the home network too.</p>
      <div className="cap-table">
        <table>
          <thead><tr><th scope="col">Machine</th><th scope="col">Clicks</th><th scope="col">Keys</th></tr></thead>
          <tbody>{rows.map(([id, row]) => <tr key={id}><td>{nameOf(id)}</td><td>{whole(row.clicks)}</td><td>{whole(row.keys)}</td></tr>)}</tbody>
        </table>
      </div>
    </details>
  );
}

function Figures({ report: { now, totals } }: { report: VisitorReport }) {
  const rows: Array<[string, string, string]> = [
    ['Here now', whole(now.visitors), `${whole(now.atMachines)} at a machine`],
    ['Visitors', whole(totals.visitors), `${whole(totals.visits)} visits`],
    ['Used a machine', whole(totals.atMachines), totals.visitors ? `${Math.round((100 * totals.atMachines) / totals.visitors)} % of visitors` : ''],
    ['Typical visit', span(totals.medianSeconds), 'half stay longer'],
    ['Had to wait in line', whole(totals.waited), 'visits'],
  ];
  return (
    <section className="wa-card">
      <dl className="cap-stats">
        {rows.map(([label, value, note]) => <div key={label}><dt>{label}</dt><dd>{value}<small>{note}</small></dd></div>)}
      </dl>
    </section>
  );
}

export function VisitorsPage() {
  const vms = useMuseum((state) => state.vms);
  const names = useMemo(() => new Map(vms.map((vm) => [vm.id, vm.displayName])), [vms]);
  const stationName = useCallback((id: string) => names.get(id) ?? id, [names]);
  const [report, setReport] = useState<VisitorReport | null>(null);
  const [allTime, setAllTime] = useState<AllTime | null>(null);
  const [hours, setHours] = useState(24);
  const [at, setAt] = useState<number | null>(null);
  const [problem, setProblem] = useState<string | null>(null);
  /** The way in one looks at, as in the list; '' is all of them. */
  const [wayKey, setWayKey] = useState('');
  const way = useMemo<WayIn>(() => (wayKey ? JSON.parse(wayKey) as WayIn : null), [wayKey]);
  const [params, setParams] = useSearchParams();
  const view = VIEWS.find(({ key }) => key === params.get('view'))?.key ?? '';

  useEffect(() => {
    let left = false;
    const load = () => fetchVisitors(hours, way).then((doc) => {
      if (left) return;
      setReport(doc);
      setAt(null);
      setProblem(null);
    }, (error: unknown) => {
      if (left) return;
      const refused = error instanceof WalkinAdminError && (error.status === 401 || error.status === 403);
      setProblem(refused ? 'Admin sign-in required.' : `Could not load the visitor counts: ${error instanceof Error ? error.message : 'unknown error'}`);
    });
    void load();
    const timer = window.setInterval(() => { if (!document.hidden) void load(); }, REFRESH_MS);
    return () => { left = true; window.clearInterval(timer); };
  }, [hours, way]);
  useEffect(() => { fetchAllTime().then(setAllTime, () => { /* only an extra */ }); }, []);

  const changed = useCallback(({ ways }: VisitorReport) => setReport((now) => now && { ...now, ways }), []);

  const chart = report && { report, at, onAt: setAt };
  return (
    <div className="admin-page-scroll">
      <AdminNav />
      <div className="admin-page cap-page">
        <header className="admin-page-head">
          <h1>Visitors</h1>
          <p className="admin-page-sub">Who comes to the museum, from where, and what they use.</p>
        </header>
        <div className="wa-panel">
          <div className="wa-switch" role="radiogroup" aria-label="Time range" style={{ flexDirection: 'row' }}>
            {RANGES.map((range) => (
              <button
                key={range.hours}
                type="button"
                role="radio"
                aria-checked={range.hours === hours}
                className={`wa-switch-opt${range.hours === hours ? ' active' : ''}`}
                onClick={() => setHours(range.hours)}
              >
                {range.label}
              </button>
            ))}
          </div>
          <nav className="vis-views" aria-label="Views">
            {VIEWS.map(({ key, label }) => (
              <button key={key} type="button" aria-current={key === view ? 'page' : undefined} onClick={() => setParams(key ? { view: key } : {}, { replace: true })}>{label}</button>
            ))}
          </nav>
          {report && (
            <label className="vis-way">Came by
              <select value={wayKey} onChange={(event) => setWayKey(event.target.value)}>
                <option value="">Any way in</option>
                {report.ways.filter((one) => one.arrived > 0 || JSON.stringify({ link: one.link, site: one.site }) === wayKey).map((one) => {
                  const key = JSON.stringify({ link: one.link, site: one.site });
                  return <option key={key} value={key}>{wayName(one)} ({whole(one.arrived)})</option>;
                })}
              </select>
            </label>
          )}
          {problem && <p className="wa-status wa-status--err" role="alert">{problem} <a href="/login">Sign in</a></p>}
          {!report && !problem && <p className="wa-status">Loading…</p>}
          {report && chart && (
            <>
              {view === '' && (
                <>
                  <Figures report={report} />
                  <BarChart {...chart} title="Visitors" unit="visitors" value={visitors} total={`${whole(report.totals.visitors)} in all`} />
                  <BarChart {...chart} title="Visitors at a machine" unit="visitors" value={atMachines} total={`${whole(report.totals.atMachines)} in all`} />
                  <Machines report={report} nameOf={stationName} />
                  <BarChart {...chart} title="Clicks" unit="clicks" value={clicks} total={`${whole(report.totals.clicks)} in all`} />
                  <BarChart {...chart} title="Key presses" unit="key presses" value={keys} total={`${whole(report.totals.keys)} in all`} />
                  <div className="vis-lists">
                    <Shares title="Countries" rows={report.countries} of={report.totals.visitors} nameOf={countryName} />
                    <Shares title="Devices" rows={report.devices} of={report.totals.visitors} nameOf={(name) => name[0].toUpperCase() + name.slice(1)} />
                    <Shares title="Our own addresses" rows={report.hosts} of={report.totals.visitors} nameOf={(name) => name || 'Unknown'} />
                  </div>
                  {allTime && <AllTimeUse use={allTime} nameOf={stationName} />}
                </>
              )}
              {view === 'funnel' && <><Funnel report={report} way={way} /><Ways report={report} onReport={changed} /></>}
              {view === 'deeds' && <Deeds chart={chart} stationName={stationName} />}
              {view === 'paths' && <Paths report={report} />}
              {view === 'visits' && <Visits hours={hours} way={way} stationName={stationName} />}
              {view === 'outside' && <OutsideNumbers chart={chart} />}
              <p className="wa-note">
                {report.since ? `Counted since ${clock(report.since, true)}. ` : 'Counting starts with the next visitor. '}
                Only the public address counts. Left out: {report.leftOut.admin} {report.leftOut.admin === 1 ? 'admin' : 'admins'} and {report.leftOut.robot} automated {report.leftOut.robot === 1 ? 'browser' : 'browsers'}.
                A visitor who clears their cookies counts as a new one. Countries: <a href="https://db-ip.com" rel="noopener">DB-IP</a> Lite.
              </p>
            </>
          )}
        </div>
      </div>
    </div>
  );
}
