import { clock } from '../capacity/chartScale';
import { BarChart, type ChartState } from './BarChart';
import type { Bar, Thing, VisitorReport } from './visitorsApi';
import { signed, whole } from './visitorsFormat';

const COLUMNS: Record<Thing['kind'], Array<[key: string, label: string]>> = {
  video: [['views', 'Views'], ['likes', 'Likes'], ['comments', 'Comments']],
  repo: [['stars', 'Stars'], ['forks', 'Forks'], ['watchers', 'Watchers']],
};
const CHARTS = [['views', 'YouTube views', 'views'], ['likes', 'YouTube likes', 'likes'], ['comments', 'YouTube comments', 'comments'], ['stars', 'GitHub stars', 'stars'], ['forks', 'GitHub forks', 'forks']] as const;

function Things({ report, kind, title }: { report: VisitorReport; kind: Thing['kind']; title: string }) {
  const rows = report.outside?.things.filter((thing) => thing.kind === kind) ?? [];
  if (!rows.length) return null;
  const columns = COLUMNS[kind].filter(([key]) => rows.some((row) => key in row.now));
  return (
    <section className="wa-card">
      <h2>{title}</h2>
      <div className="vis-scroll">
        <table className="cap-live vis-ways">
          <thead><tr><th scope="col">{kind === 'video' ? 'Video' : 'Project'}</th>{columns.map(([key, label]) => <th key={key} scope="col">{label}</th>)}<th scope="col">Visitors it brought</th></tr></thead>
          <tbody>
            {rows.map((row) => {
              const [site, name] = [row.id.slice(0, row.id.indexOf(':')), row.id.slice(row.id.indexOf(':') + 1)];
              const way = report.ways.find(({ link }) => row.link && link === row.link);
              return (
                <tr key={row.id}>
                  <th scope="row">
                    <a href={site === 'youtube' ? `https://www.youtube.com/watch?v=${encodeURIComponent(name)}` : `https://github.com/${name}`} target="_blank" rel="noreferrer">{row.title}</a>
                    <small>{row.link ? `/${row.link}` : 'no address of its own'}</small>
                  </th>
                  {columns.map(([key]) => <td key={key}>{key in row.now ? <>{whole(row.now[key])}<small>{signed(row.gained[key])}</small></> : '–'}</td>)}
                  <td>{way ? whole(way.arrived) : '–'}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </section>
  );
}

/** The museum's numbers on YouTube and GitHub, over the same time as the visits. */
export function OutsideNumbers({ chart }: { chart: ChartState }) {
  const { report } = chart;
  const { outside } = report;
  if (!outside) return <section className="wa-card"><h2>YouTube and GitHub</h2><p className="wa-note">This server does not ask other sites.</p></section>;
  const at = new Map(outside.points.map((point) => [point.t, point]));
  const sites = Object.entries(outside.sites);
  return (
    <>
      <Things report={report} kind="video" title="Videos on YouTube" />
      <Things report={report} kind="repo" title="Source code on GitHub" />
      {CHARTS.filter(([key]) => outside.points.some((point) => key in point)).map(([key, title, unit]) => {
        const value = (bar: Bar) => at.get(bar.t)?.[key] ?? 0;
        return <BarChart key={key} {...chart} title={title} unit={`new ${unit}`} value={value} total={`${whole(report.points.reduce((n, bar) => n + value(bar), 0))} new`} />;
      })}
      <BarChart {...chart} title="Visitors in the museum" unit="visitors" value={(bar) => bar.visitors} total={`${whole(report.totals.visitors)} in all`} />
      <p className="wa-note">
        The number under each figure is what came in the time chosen. The sites are asked once an hour
        {outside.since !== null && <>, since {clock(outside.since, true)}</>}, and YouTube itself is some hours behind.
        They give sums only, so what a video brought is known by the address in its description.
        {outside.sites.youtube?.by === 'feed' && ' YouTube tells the number of comments only to a server with an API key.'}
      </p>
      {sites.filter(([, { problem }]) => problem).map(([site, { problem, at: last }]) => (
        <p key={site} className="wa-status wa-status--err" role="status">
          {site === 'youtube' ? 'YouTube' : 'GitHub'} did not answer the last time ({problem}). {last ? `These are its numbers of ${clock(last, true)}.` : ''}
        </p>
      ))}
    </>
  );
}
