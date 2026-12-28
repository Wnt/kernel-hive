import { useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useReleaseNotes } from '../data/releaseNotes';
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
  const { hash } = useLocation();
  // The browser looked for the heading before this page was drawn.
  useEffect(() => { if (hash) document.getElementById(hash.slice(1))?.scrollIntoView(); }, [hash]);
  return (
    <div className="about-view">
      <div className="about-inner">
        <h2 className="about-title">About Kernel Hive</h2>
        <p className="about-lede">
          Kernel Hive is a museum of old computers that you can use in your browser. Each one runs its
          original software in an emulator, a program that imitates the old computer. The code is{' '}
          <a href={REPO_URL} target="_blank" rel="noreferrer">on GitHub</a>, and{' '}
          <Link to="/fleet">all the machines are in this table</Link>.
        </p>
        <p className="about-lede">
          The museum is a private hobby. It is free, has no paid advertising and is not connected with
          the makers of the machines. Names and trademarks belong to their owners.
        </p>
        <p className="about-lede">
          Nothing can be copied out of the machines, except pages sent to the museum&rsquo;s printer,
          which you can save as pictures.
        </p>

        <h2 className="about-title" id="counting">What is counted</h2>
        <p className="about-lede">
          The museum counts where visitors come from and what they open and use, but not what they
          type, print, fax or write. It keeps no names, and no internet address with the visit. A
          cookie tells visitors apart for a week. The numbers are not given to anyone and are deleted
          after 400 days.
        </p>

        <h2 className="about-title" id="contact">Contact</h2>
        <p className="about-lede">
          <a href={`mailto:${CONTACT}`}>{CONTACT}</a>. If you hold the rights to something here and want
          it corrected or removed, say what it is and what rights you hold. A machine can be closed at
          once.
        </p>

        <h2 className="about-title about-title--notes">Release notes</h2>
        <ReleaseNotes />
      </div>
    </div>
  );
}
