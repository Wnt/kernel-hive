import { useState, type FormEvent } from 'react';
import { changeLinks, type LinkChange, type VisitorReport, type Way } from './visitorsApi';
import { part, whole } from './visitorsFormat';

const STEPS = [
  { key: 'arrived', label: 'Arrived' }, { key: 'hall', label: 'Entered the hall' },
  { key: 'opened', label: 'Opened a machine' }, { key: 'used', label: 'Used it' },
] as const;

function WayName({ way }: { way: Way }) {
  if (way.link) return <>{way.name || 'No longer on the list'}<small>/{way.link}</small></>;
  return way.site ? <>{way.site}<small>another site</small></> : <>Directly<small>or not told by the browser</small></>;
}

/** Which link or site brought the visitors, how far they got, and the addresses to put in links. */
export function Ways({ report, onReport }: { report: VisitorReport; onReport: (next: VisitorReport) => void }) {
  return (
    <>
      <section className="wa-card">
        <h2>How visitors found the museum</h2>
        <div className="vis-scroll">
          <table className="cap-live vis-ways">
            <thead><tr><th scope="col">Way in</th>{STEPS.map(({ key, label }) => <th key={key} scope="col">{label}</th>)}</tr></thead>
            <tbody>
              {report.ways.map((way) => (
                <tr key={way.link ? `/${way.link}` : way.site} className={way.arrived ? '' : 'is-none'}>
                  <th scope="row"><WayName way={way} /></th>
                  {STEPS.map(({ key }) => (
                    <td key={key}>{whole(way[key])}{key !== 'arrived' && way.arrived > 0 && <small>{part(way[key], way.arrived)}</small>}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="wa-note">
          Each visitor is counted once, under the link or site that first brought them. Used it: at least one click or key
          press on a machine. A link straight to a machine passes the hall by.
        </p>
      </section>
      <Addresses report={report} onReport={onReport} />
    </>
  );
}

function Addresses({ report, onReport }: { report: VisitorReport; onReport: (next: VisitorReport) => void }) {
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState('');
  const [problem, setProblem] = useState('');
  const [link, setLink] = useState('');
  const [name, setName] = useState('');

  const change = async (asked: LinkChange, done: string) => {
    setBusy(true);
    setResult('');
    setProblem('');
    try {
      onReport(await changeLinks(report.hours, asked));
      setResult(done);
      return true;
    } catch (error) {
      setProblem(error instanceof Error ? error.message : 'unknown error');
      return false;
    } finally {
      setBusy(false);
    }
  };
  const add = async (event: FormEvent) => {
    event.preventDefault();
    if (!await change({ do: 'add', link, name }, `${report.host}/${link.replace(/^\/|\/$/g, '').toLowerCase()} now opens the museum.`)) return;
    setLink('');
    setName('');
  };
  const copy = (address: string) => {
    navigator.clipboard.writeText(address).then(
      () => { setProblem(''); setResult(`Copied ${address}`); },
      () => { setResult(''); setProblem(`This browser did not copy it: ${address}`); },
    );
  };

  return (
    <details className="wa-card">
      <summary>Addresses to put in links</summary>
      <p className="wa-note">
        Each one opens the front page. Give every public link its own, and the table above tells them apart. A new address
        works at once. One that has brought a visitor cannot be removed, so that a published link keeps working.
      </p>
      {problem && <p className="wa-status wa-status--err" role="alert">{problem}</p>}
      <p className="wa-result" role="status">{result}</p>
      <ul className="vis-links">
        {report.ways.filter((way) => way.link && way.name).map((way) => (
          <Address key={`${way.link} ${way.name}`} way={way} busy={busy} onChange={change} onCopy={() => copy(`https://${report.host}/${way.link}`)} />
        ))}
      </ul>
      <form className="vis-new" onSubmit={(event) => void add(event)}>
        <label>New address<input value={link} onChange={(event) => setLink(event.target.value)} placeholder="look" autoCapitalize="none" autoCorrect="off" spellCheck={false} maxLength={26} required /></label>
        <label>Where the link is<input value={name} onChange={(event) => setName(event.target.value)} placeholder="Forum post" maxLength={60} required /></label>
        <button type="submit" className="wa-btn" disabled={busy}>Add</button>
      </form>
    </details>
  );
}

function Address({ way, busy, onChange, onCopy }: {
  way: Way;
  busy: boolean;
  onChange: (asked: LinkChange, done: string) => Promise<boolean>;
  onCopy: () => void;
}) {
  const [name, setName] = useState(way.name);
  const rename = (event: FormEvent) => {
    event.preventDefault();
    void onChange({ do: 'name', link: way.link, name }, `/${way.link} is now “${name.trim()}”.`);
  };
  const remove = () => {
    if (window.confirm(`Remove /${way.link}? A link that has it no longer opens the museum.`)) void onChange({ do: 'remove', link: way.link }, `/${way.link} is removed.`);
  };
  return (
    <li>
      <form onSubmit={rename}>
        <code>/{way.link}</code>
        <input value={name} onChange={(event) => setName(event.target.value)} aria-label={`Where the link with /${way.link} is`} maxLength={60} required />
        <button type="submit" className="wa-btn" disabled={busy || name.trim() === way.name}>Save</button>
        <button type="button" className="wa-btn wa-btn--secondary" onClick={onCopy}>Copy</button>
        <button type="button" className="wa-btn wa-btn--secondary" disabled={busy} onClick={remove}>Remove</button>
      </form>
    </li>
  );
}
