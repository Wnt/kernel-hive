import { placeName } from './deedNames';
import type { VisitorReport } from './visitorsApi';
import { part, whole } from './visitorsFormat';

/** The ways through the museum, where visits ended, and who came again. */
export function Paths({ report }: { report: VisitorReport }) {
  const { paths, loyalty } = report;
  const gaps: Array<[string, number]> = [['Within a day', loyalty.gaps.day], ['After 1 to 3 days', loyalty.gaps.days], ['Later than that', loyalty.gaps.week]];
  return (
    <>
      <section className="wa-card">
        <h2>Ways through the museum</h2>
        {paths.ways.length === 0 ? <p className="wa-note">Nothing has been counted in this time.</p> : (
          <ol className="vis-paths">
            {paths.ways.map(({ steps, more, visits }) => (
              <li key={`${steps.join('>')}${more}`}>
                <b>{whole(visits)}<small>{part(visits, paths.visits)}</small></b>
                <ol>{steps.map((step, i) => <li key={i}>{placeName(step)}</li>)}{more && <li aria-label="and more">…</li>}</ol>
              </li>
            ))}
          </ol>
        )}
        <p className="wa-note">Visits by their first steps, the most common first. Walking and rooms are left out.</p>
      </section>
      <div className="vis-lists">
        <Counted title="What visits ended with" rows={paths.ends.map(({ name, visits }) => [placeName(name), visits])} of={paths.visits} unit="visit" />
        <Counted title="Visits by one visitor" rows={Object.entries(loyalty.visitsEach).map(([name, n]) => [name === '1' ? '1 visit' : `${name} visits`, n])} of={loyalty.visitors} unit="visitor" />
        <Counted title="How soon they came again" rows={gaps} of={gaps.reduce((n, [, count]) => n + count, 0)} unit="return" />
      </div>
      <p className="wa-note">
        {whole(loyalty.back)} of {whole(loyalty.visitors)} visitors had been here before. A visitor without an account is known by a cookie that lasts a week, so a later return counts as somebody new.
      </p>
    </>
  );
}

function Counted({ title, rows, of, unit }: { title: string; rows: Array<[string, number]>; of: number; unit: string }) {
  return (
    <section className="wa-card">
      <h2>{title}</h2>
      <ul className="vis-list">
        {rows.map(([name, n]) => (
          <li key={name} title={`${whole(n)} ${n === 1 ? unit : `${unit}s`}`}>
            <span>{name}</span><b>{whole(n)}</b><i style={{ width: `${(100 * n) / Math.max(1, of)}%` }} />
          </li>
        ))}
      </ul>
    </section>
  );
}
