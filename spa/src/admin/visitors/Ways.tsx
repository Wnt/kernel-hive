import { Fragment, useEffect, useRef, useState, type FormEvent } from 'react';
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

/** What came of a press, and the address it was on; '' is the form for a new one. */
interface Answer { at: string; row: number; text: string; bad: boolean }
type Tell = (text: string, bad?: boolean) => void;

/** Beside what was pressed: on a phone the rest of the list is off the screen. */
function Said({ answer }: { answer: Answer | null }) {
  const line = useRef<HTMLParagraphElement>(null);
  // What was pressed may be at the very foot of the screen.
  useEffect(() => { if (answer) line.current?.scrollIntoView({ block: 'nearest' }); }, [answer]);
  return <p ref={line} className={`vis-said${answer?.bad ? ' is-problem' : ''}`} role={answer?.bad ? 'alert' : 'status'} hidden={!answer}>{answer?.text}</p>;
}

function Addresses({ report, onReport }: { report: VisitorReport; onReport: (next: VisitorReport) => void }) {
  const [busy, setBusy] = useState(false);
  const [answer, setAnswer] = useState<Answer | null>(null);
  const [link, setLink] = useState('');
  const [name, setName] = useState('');

  const rows = report.ways.filter((way) => way.link && way.name);
  const tellAt = (at: string): Tell => {
    const row = rows.findIndex((way) => way.link === at);
    return (text, bad = false) => setAnswer({ at, row, text, bad });
  };
  const change = async (asked: LinkChange, done: string, tell: Tell) => {
    setBusy(true);
    setAnswer(null);
    try {
      onReport(await changeLinks(report.hours, asked));
      tell(done);
      return true;
    } catch (error) {
      tell(error instanceof Error ? error.message : 'unknown error', true);
      return false;
    } finally {
      setBusy(false);
    }
  };
  const add = async (event: FormEvent) => {
    event.preventDefault();
    if (!await change({ do: 'add', link, name }, `${report.host}/${link.replace(/^\/|\/$/g, '').toLowerCase()} now opens the museum.`, tellAt(''))) return;
    setLink('');
    setName('');
  };
  const copy = (address: string, tell: Tell) => {
    navigator.clipboard.writeText(address).then(
      () => tell(`Copied ${address}`),
      () => tell(`This browser did not copy it: ${address}`, true),
    );
  };

  /** The answer stands where the address was that is gone now. */
  const removed = answer?.at && !rows.some((way) => way.link === answer.at) ? answer : null;
  return (
    <details className="wa-card">
      <summary>Addresses to put in links</summary>
      <p className="wa-note">
        Each one opens the front page. Give every public link its own, and the table above tells them apart. A new address
        works at once. One that has brought a visitor cannot be removed, so that a published link keeps working.
      </p>
      <ul className="vis-links">
        {rows.map((way, i) => (
          <Fragment key={`${way.link} ${way.name}`}>
            {removed?.row === i && <li><Said answer={removed} /></li>}
            <Address
              way={way}
              busy={busy}
              answer={answer?.at === way.link ? answer : null}
              onChange={(asked, done) => void change(asked, done, tellAt(way.link))}
              onCopy={() => copy(`https://${report.host}/${way.link}`, tellAt(way.link))}
            />
          </Fragment>
        ))}
        {removed && removed.row >= rows.length && <li><Said answer={removed} /></li>}
      </ul>
      <form className="vis-new" onSubmit={(event) => void add(event)}>
        <label>New address<input value={link} onChange={(event) => setLink(event.target.value)} placeholder="look" autoCapitalize="none" autoCorrect="off" spellCheck={false} maxLength={26} required /></label>
        <label>Where the link is<input value={name} onChange={(event) => setName(event.target.value)} placeholder="Forum post" maxLength={60} required /></label>
        <button type="submit" className="wa-btn" disabled={busy}>Add</button>
        <Said answer={answer?.at === '' ? answer : null} />
      </form>
    </details>
  );
}

function Address({ way, busy, answer, onChange, onCopy }: {
  way: Way;
  busy: boolean;
  answer: Answer | null;
  onChange: (asked: LinkChange, done: string) => void;
  onCopy: () => void;
}) {
  const [name, setName] = useState(way.name);
  const rename = (event: FormEvent) => {
    event.preventDefault();
    onChange({ do: 'name', link: way.link, name }, `/${way.link} is now “${name.trim()}”.`);
  };
  const remove = () => {
    if (window.confirm(`Remove /${way.link}? A link that has it no longer opens the museum.`)) onChange({ do: 'remove', link: way.link }, `/${way.link} is removed.`);
  };
  return (
    <li>
      <form onSubmit={rename}>
        <code>/{way.link}</code>
        <input value={name} onChange={(event) => setName(event.target.value)} aria-label={`Where the link with /${way.link} is`} maxLength={60} required />
        <button type="submit" className="wa-btn" disabled={busy || name.trim() === way.name}>Save</button>
        <button type="button" className="wa-btn wa-btn--secondary" onClick={onCopy}>Copy</button>
        <button type="button" className="wa-btn wa-btn--secondary" disabled={busy} onClick={remove}>Remove</button>
        <Said answer={answer} />
      </form>
    </li>
  );
}
