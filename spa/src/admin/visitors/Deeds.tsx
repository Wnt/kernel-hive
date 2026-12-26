import { useState } from 'react';
import { BarChart, type ChartState } from './BarChart';
import { deedTitle, deedUnit, ofName } from './deedNames';
import type { Bar } from './visitorsApi';
import { part, whole } from './visitorsFormat';

/** What visitors did, of every kind; pressing one shows when, and at which machines. */
export function Deeds({ chart, stationName }: { chart: ChartState; stationName: (id: string) => string }) {
  const { report } = chart;
  const [chosen, setChosen] = useState('');
  const kind = report.did.find(({ what }) => what === chosen) ?? report.did[0];
  if (!kind) return <section className="wa-card"><h2>What they did</h2><p className="wa-note">Nothing has been counted in this time.</p></section>;
  const unit = deedUnit(kind.what);
  return (
    <>
      <section className="wa-card">
        <h2>What they did</h2>
        <div className="vis-scroll">
          <table className="cap-live vis-ways vis-deeds">
            <thead><tr><th scope="col">Deed</th><th scope="col">Visitors</th><th scope="col">How many</th><th scope="col">Per visitor</th></tr></thead>
            <tbody>
              {report.did.map((row) => (
                <tr key={row.what} className={row === kind ? 'is-chosen' : ''}>
                  <th scope="row"><button type="button" aria-pressed={row === kind} onClick={() => setChosen(row.what)}>{deedTitle(row.what)}</button></th>
                  <td>{whole(row.visitors)}<small>{part(row.visitors, report.totals.visitors)}</small></td>
                  <td>{whole(row.times)}<small>{deedUnit(row.what)}</small></td>
                  <td>{(row.times / row.visitors).toFixed(1)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="wa-note">
          Press a row to see when and where. Only that it happened is kept: never a text, a page, a number dialled or a key.
          Faxes, prints, web pages and messages are counted for whoever used that machine last.
        </p>
      </section>
      <BarChart {...chart} title={deedTitle(kind.what)} unit={unit} value={(bar: Bar) => bar.did[kind.what] ?? 0} total={`${whole(kind.times)} ${unit} in all`} />
      {kind.of.length > 0 && (
        <section className="wa-card">
          <h2>{deedTitle(kind.what)}: where most</h2>
          <ul className="vis-list">
            {kind.of.map((row) => (
              <li key={row.name}>
                <span>{ofName(kind.what, row.name, stationName)}</span>
                <b>{whole(row.visitors)} {row.visitors === 1 ? 'visitor' : 'visitors'}, {whole(row.times)} {unit}</b>
                <i style={{ width: `${Math.max(1, (100 * row.visitors) / kind.of[0].visitors)}%` }} />
              </li>
            ))}
          </ul>
        </section>
      )}
    </>
  );
}
