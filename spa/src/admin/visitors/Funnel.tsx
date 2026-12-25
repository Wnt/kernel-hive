import { clock } from '../capacity/chartScale';
import { STEPS } from './deedNames';
import type { Outside, VisitorReport, WayIn } from './visitorsApi';
import { part, signed, whole } from './visitorsFormat';

/** What other sites say of themselves in this time, for the way in one looks at. */
function outsideRows(outside: Outside, way: WayIn): Array<{ label: string; gained: number; now: number }> {
  const things = way ? outside.things.filter((thing) => way.link && thing.link === way.link) : outside.things;
  return ([['views', 'YouTube views'], ['likes', 'YouTube likes'], ['comments', 'YouTube comments'], ['stars', 'GitHub stars'], ['forks', 'GitHub forks']] as const)
    .map(([key, label]) => {
      const with_ = things.filter((thing) => key in thing.now);
      return { label, there: with_.length > 0, gained: with_.reduce((n, one) => n + one.gained[key], 0), now: with_.reduce((n, one) => n + one.now[key], 0) };
    })
    .filter(({ there }) => there);
}

/** How far the visitors came. The numbers of other sites stand above the line and are no part of it. */
export function Funnel({ report, way }: { report: VisitorReport; way: WayIn }) {
  const { steps, outside, didSince } = report;
  const above = outside ? outsideRows(outside, way) : [];
  return (
    <section className="wa-card">
      <h2>From a link to a machine</h2>
      {above.length > 0 && (
        <>
          <h3>On other sites, in this time</h3>
          <dl className="cap-stats vis-above">
            {above.map(({ label, gained, now }) => <div key={label}><dt>{label}</dt><dd>{signed(gained)}<small>{whole(now)} in all</small></dd></div>)}
          </dl>
          <p className="wa-note">These are sums those sites publish. They do not say who looked, so nobody can be followed from there to here.</p>
        </>
      )}
      <h3>Visitors in the museum</h3>
      <ol className="vis-funnel">
        {STEPS.map(({ key, label, means }) => (
          <li key={key}>
            <span>{label}<small>{means}</small></span>
            <b>{whole(steps[key])}<small>{steps.arrived > 0 ? part(steps[key], steps.arrived) : ''}</small></b>
            <i style={{ width: `${(100 * steps[key]) / Math.max(1, steps.arrived)}%` }} />
          </li>
        ))}
      </ol>
      <p className="wa-note">
        Each visitor is counted once in every step they took. A link straight to a machine passes the hall by, so a later step can have more visitors than the one before it.
        {didSince !== null && didSince > report.from && <> “Explored it” and “Went further” are counted since {clock(didSince, true)}.</>}
      </p>
    </section>
  );
}
