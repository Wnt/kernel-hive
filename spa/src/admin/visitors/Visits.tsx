import { useEffect, useRef, useState } from 'react';
import { clock } from '../capacity/chartScale';
import { deedLine, deedTitle, deedUnit, ofName } from './deedNames';
import { fetchVisit, fetchVisits, type OneVisit, type VisitRow, type WayIn } from './visitorsApi';
import { countryName, span, whole } from './visitorsFormat';

const nth = (n: number) => `${n}${n % 100 > 10 && n % 100 < 14 ? 'th' : ['th', 'st', 'nd', 'rd'][n % 10] ?? 'th'}`;
const cameBy = ({ link, site }: { link: string; site: string }) => (link ? `/${link}` : site || 'directly');
const second = (t: number) => `${clock(t)}:${String(new Date(t * 1000).getSeconds()).padStart(2, '0')}`;
/** Worth a word in the list of visits. */
const TOLD = ['apart', 'card', 'guide', 'sit', 'print', 'fax', 'web', 'chat'];

/** Every visit of the time, the newest first, and one of them step by step. */
export function Visits({ hours, way, stationName }: { hours: number; way: WayIn; stationName: (id: string) => string }) {
  const [rows, setRows] = useState<VisitRow[] | null>(null);
  const [visit, setVisit] = useState<OneVisit | null>(null);
  const [problem, setProblem] = useState('');
  const top = useRef<HTMLElement>(null);
  useEffect(() => {
    let left = false;
    setVisit(null);
    fetchVisits(hours, way).then(
      (got) => { if (!left) { setRows(got); setProblem(''); } },
      (error: unknown) => { if (!left) setProblem(error instanceof Error ? error.message : 'unknown error'); },
    );
    return () => { left = true; };
  }, [hours, way]);
  const open = (id: number) => fetchVisit(id).then(
    (got) => { setVisit(got); setProblem(''); },
    (error: unknown) => setProblem(error instanceof Error ? error.message : 'unknown error'),
  );
  useEffect(() => { if (visit) top.current?.scrollIntoView({ block: 'start' }); }, [visit]);

  return (
    <>
      {problem && <p className="wa-status wa-status--err" role="alert">Could not load the visits: {problem}</p>}
      {visit && <One ref={top} visit={visit} stationName={stationName} onOpen={(id) => void open(id)} onClose={() => setVisit(null)} />}
      <section className="wa-card">
        <h2>Visits</h2>
        {rows === null ? <p className="wa-note">Loading…</p> : rows.length === 0 ? <p className="wa-note">Nobody came in this time.</p> : (
          <ul className="vis-visits">
            {rows.map((row) => (
              <li key={row.id}>
                <button type="button" aria-pressed={visit?.id === row.id} onClick={() => void open(row.id)}>
                  <b>{clock(row.start, true)}</b>
                  <span>{countryName(row.country)}, {row.device}, came by {cameBy(row)}{row.nth > 1 && `, ${nth(row.nth)} visit`}</span>
                  <span>
                    {span(row.last - row.start)}{row.hall && ', in the hall'}, {row.machines === 1 ? '1 machine' : `${row.machines} machines`}, {whole(row.inputs)} clicks and keys
                    {TOLD.filter((what) => row.did[what]).map((what) => ` · ${deedTitle(what)}${row.did[what] > 1 ? ` × ${row.did[what]}` : ''}`)}
                  </span>
                </button>
              </li>
            ))}
          </ul>
        )}
        <p className="wa-note">At most the 200 newest. A visit ends after half an hour without a sign of life. Nobody is named here, and no address is kept.</p>
      </section>
    </>
  );
}

function One({ ref, visit, stationName, onOpen, onClose }: {
  ref: React.Ref<HTMLElement>;
  visit: OneVisit;
  stationName: (id: string) => string;
  onOpen: (id: number) => void;
  onClose: () => void;
}) {
  return (
    <section ref={ref} className="wa-card vis-one">
      <header>
        <h2>Visit of {clock(visit.start, true)}</h2>
        <button type="button" className="wa-btn wa-btn--secondary" onClick={onClose}>Close</button>
      </header>
      <p className="wa-note">
        {countryName(visit.country)}, {visit.device}, came by {cameBy(visit)} to {visit.host || 'an unknown address'}, stayed {span(visit.last - visit.start)}.
        {visit.others.length > 1 && <> This is the {nth(visit.nth)} of {visit.others.length} visits:{visit.others.map((id, i) => <button key={id} type="button" className="vis-nth" aria-current={id === visit.id} onClick={() => onOpen(id)}>{i + 1}</button>)}</>}
      </p>
      {visit.stations.length > 0 && (
        <div className="vis-scroll">
          <table className="cap-live">
            <thead><tr><th scope="col">Machine</th><th scope="col">Time</th><th scope="col">Clicks</th><th scope="col">Keys</th></tr></thead>
            <tbody>{visit.stations.map((row) => <tr key={row.name}><td>{stationName(row.name)}</td><td>{span(row.seconds)}</td><td>{whole(row.clicks)}</td><td>{whole(row.keys)}</td></tr>)}</tbody>
          </table>
        </div>
      )}
      <ol className="vis-log">
        <li><time>{second(visit.start)}</time><span>Arrived by {cameBy(visit)}</span></li>
        {visit.log.map(({ t, what, of, n }) => (
          <li key={`${t}${what}${of}`} className={`is-${what}`}>
            <time>{second(t)}</time>
            <span>{deedLine(what)}{of && <> <b>{ofName(what, of, stationName)}</b></>}{(n > 1 || what === 'metres' || what === 'input') && <small> {whole(n)} {deedUnit(what)}</small>}</span>
          </li>
        ))}
        <li><time>{second(visit.last)}</time><span>Last sign of life</span></li>
      </ol>
      {visit.log.length === 0 && <p className="wa-note">This visit was before single deeds were counted.</p>}
    </section>
  );
}
