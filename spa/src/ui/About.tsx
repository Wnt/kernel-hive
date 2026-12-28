import { useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useReleaseNotes } from '../data/releaseNotes';
import { useSession } from '../data/SessionContext';
import { posterFor } from '../data/posterIndex';
import { releaseWeekViews, type WeekView } from './releaseNotesView';
import { parseMarkup, plainText, stationPath, type MarkupToken } from './releaseNotesMarkup';
import './About.css';

// /about — what this project is, plus the weekly release notes.
// The prose follows docs/lab/MUSEUM-TEXTS.md and deliberately states no
// counts (the lineup changes; /fleet is the live answer). The notes come from
// /release-notes.json, which scripts/release-notes.py LAYS OUT from the
// hand-written registry/release-notes/*.json — no week's words are generated
// here or there. Each week is a native <details>, so collapsing costs no JS
// state at all.

const CONTACT = 'hello@kernelhive.fi';
const REPO_URL = 'https://github.com/Wnt/kernel-hive';

// The authored markup, as elements. A station becomes a real link into the
// gallery; everything the vocabulary does not cover stayed `text` in the parser
// and renders literally, so no authored string can inject markup here.
function Markup({ tokens }: { tokens: MarkupToken[] }) {
  return (
    <>
      {tokens.map((token, index) => {
        const key = `${token.kind}-${index}`;
        if (token.kind === 'text') return <span key={key}>{token.text}</span>;
        if (token.kind === 'station') {
          return (
            <Link key={key} className="about-station" to={stationPath(token.id)}>
              {token.text}
            </Link>
          );
        }
        const children = <Markup tokens={token.children} />;
        if (token.kind === 'bold') return <strong key={key}>{children}</strong>;
        if (token.kind === 'italic') return <em key={key}>{children}</em>;
        return <u key={key}>{children}</u>;
      })}
    </>
  );
}

// The tile row: one thumbnail per station the week names, in the order
// scripts/release-notes.py resolved (New stations first, capped at 8). The
// image comes from posterIndex.ts — the same source every other poster
// thumbnail in the SPA uses — so a station missing a capture just renders no
// image rather than a broken one.
function ScreenshotStrip({ screenshots }: { screenshots: WeekView['screenshots'] }) {
  if (screenshots.length === 0) return null;
  return (
    <div className="about-week-screenshots">
      {screenshots.map(({ id, name }) => {
        const hero = posterFor(id)?.hero;
        return (
          <Link key={id} className="about-screenshot" to={stationPath(id)}>
            {hero && <img src={hero} width={200} alt={name} loading="lazy" />}
            <span className="about-screenshot-caption">{name}</span>
          </Link>
        );
      })}
    </div>
  );
}

function WeekBlock({ week }: { week: WeekView }) {
  return (
    <details className="about-week" open={week.defaultOpen}>
      <summary>
        <span className="about-week-number">{week.heading}</span>
        <span className="about-week-title">{week.title}</span>
        <span className="about-week-range">{week.range}</span>
        <span className="about-week-code">{week.code}</span>
      </summary>
      <div className="about-week-body">
        {week.sourceNote && <p className="about-week-source">{week.sourceNote}</p>}
        <ScreenshotStrip screenshots={week.screenshots} />
        {week.summary.map((section) => (
          <section className="about-section" key={section.theme}>
            <h3 className="about-theme">{section.theme}</h3>
            <p className="about-week-para"><Markup tokens={parseMarkup(section.text)} /></p>
          </section>
        ))}
        {week.bullets.length > 0 && (
          <ul className="about-bullets">
            {week.bullets.map((bullet) => {
              const tokens = parseMarkup(bullet);
              return <li key={plainText(tokens).slice(0, 60)}><Markup tokens={tokens} /></li>;
            })}
          </ul>
        )}
      </div>
    </details>
  );
}


function ReleaseNotes() {
  const doc = useReleaseNotes();
  if (doc === undefined) return <p className="about-status">Loading release notes…</p>;
  if (doc === null) {
    return (
      <p className="about-status">
        No release notes published. Re-render them with <code>make release-notes</code> (it writes{' '}
        <code>spa/public/release-notes.json</code> from <code>registry/release-notes/*.json</code>).
      </p>
    );
  }
  return (
    <>
      <p className="about-note">
        What changed, a week at a time, newest first. A week ends {doc.cutoff}; the newest one is
        open below, the rest fold out.
      </p>
      <div className="about-weeks">
        {releaseWeekViews(doc).map((week) => <WeekBlock key={week.key} week={week} />)}
      </div>
    </>
  );
}

export function About() {
  const guest = useSession().role === 'guest';
  const { hash } = useLocation();
  // The browser looked for the heading before this page was drawn.
  useEffect(() => { if (hash) document.getElementById(hash.slice(1))?.scrollIntoView(); }, [hash]);
  return (
    <div className="about-view">
      <div className="about-inner">
        <h2 className="about-title">About Kernel Hive</h2>
        <p className="about-lede">
          Kernel Hive is a museum of old computers that you can use. Most of them are from the 1960s to
          the 2000s, and a few are newer. Each one runs its original software in an emulator, a program
          that imitates the old computer. Nearly all of them run on a single server, which sends the
          picture to your browser and takes your key presses and clicks back to the machine. {guest
            ? 'The museum is open to everyone, and you do not need an account.'
            : 'You are signed in with a passkey.'}
        </p>
        <p className="about-lede">
          Kernel Hive is a private hobby. Its code is{' '}
          <a href={REPO_URL} target="_blank" rel="noreferrer">on GitHub</a>, and there is{' '}
          <Link to="/fleet">a table of all the machines</Link> and the emulators they run on.
        </p>

        <h2 className="about-title about-title--notes">Free and independent</h2>
        <p className="about-lede">
          The museum is free to visit, carries no paid advertising and sells nothing. The old
          advertisements beside some of the machines are there as history. The museum is not
          affiliated with, endorsed by or sponsored by the makers of the systems and machines it
          shows. Their names and trademarks belong to their owners and are used only to say what each
          exhibit is.
        </p>

        <h2 className="about-title">Programs and files stay here</h2>
        <p className="about-lede">
          There are no programs, disk images or ROMs to download, and you cannot copy a file from a
          machine to your own computer. The machines are not connected to the internet either. The
          only thing you can save is a page that you have printed or faxed to the museum&rsquo;s
          printer. You get it as a picture.
        </p>

        <h2 className="about-title" id="counting">What the museum counts</h2>
        <p className="about-lede">
          To see what is worth building, the museum counts what visitors do. The statistics show
          which site or link people came from, their country and kind of device, how long they
          stayed, and which rooms, cards and machines they opened. They also show how many clicks
          and key presses a machine got, and when somebody printed a page, sent a fax, opened one of
          the old web pages kept here or wrote to the chatbot.
        </p>
        <p className="about-lede">
          What you type, print, fax or write is not in the statistics. They contain no names, and
          your internet address is not kept with your visit. A cookie that lasts a week tells one
          visitor from another. The statistics stay on the museum&rsquo;s own computer, they are not
          given to any company, and they are deleted after 400 days.
        </p>

        <h2 className="about-title" id="contact">Contact and rights holders</h2>
        <p className="about-lede">
          Write to <a href={`mailto:${CONTACT}`}>{CONTACT}</a>. If you hold the rights to something
          shown here and want it corrected or removed, please say which machine, text or picture it
          is, what rights you hold and how to reach you. A machine can be taken out of use at once.
          If a request looks justified, the machine is closed first and the matter looked into after
          that.
        </p>

        <h2 className="about-title about-title--notes">Release notes</h2>
        <ReleaseNotes />
      </div>
    </div>
  );
}
