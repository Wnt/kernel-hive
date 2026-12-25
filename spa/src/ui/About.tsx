import { useEffect } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useReleaseNotes } from '../data/releaseNotes';
import { useSession } from '../data/SessionContext';
import { posterFor } from '../data/posterIndex';
import { releaseWeekViews, type WeekView } from './releaseNotesView';
import { parseMarkup, plainText, stationPath, type MarkupToken } from './releaseNotesMarkup';
import './About.css';

// /about — what this project is, plus the weekly release notes.
// The prose is sourced from README.md's opening and deliberately states no
// counts (the lineup changes; /fleet is the live answer). The notes come from
// /release-notes.json, which scripts/release-notes.py LAYS OUT from the
// hand-written registry/release-notes/*.json — no week's words are generated
// here or there. Each week is a native <details>, so collapsing costs no JS
// state at all.

const CONTACT = 'kernelhive@madekivi.fi';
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
          Kernel Hive is a &ldquo;living computer museum&rdquo;: a single host runs vintage and
          exotic operating systems as live emulated or virtualised guests — from 1980s home
          computers to hobby OSes still under active development — and streams each one,
          interactively, into a web browser. A visitor can watch a guest boot, move its pointer and
          type into it; {guest
            ? 'the gallery is open to anyone on the internet, without an account.'
            : 'the gallery is reachable over the internet but gated behind passkey sign-in, so sessions are authenticated rather than open to the world.'}
        </p>
        <p className="about-lede">
          It is a personal home-lab project, not a product: everything is built against one specific
          machine. The code is published for reading, reuse and reference at{' '}
          <a href={REPO_URL} target="_blank" rel="noreferrer">{REPO_URL}</a>. For what is running
          right now — every station, its emulator and its I/O paths — see the{' '}
          <Link to="/fleet">fleet table</Link>.
        </p>

        <h2 className="about-title about-title--notes">What the museum is, and is not</h2>
        <p className="about-lede">
          Kernel Hive is a private hobby project. It is free to visit, it carries no paid
          advertising and it sells nothing. Period advertisements on the posters are there as
          history. The museum is not affiliated with, endorsed by or sponsored by the makers of the
          systems and machines it shows. Their names and trademarks belong to their owners and are
          used here only to say what each exhibit is.
        </p>

        <h2 className="about-title">Programs and files stay in the machines</h2>
        <p className="about-lede">
          Every system runs on the museum&rsquo;s own computer. Your browser gets the picture and
          the sound, and sends back what you type and where you point. The museum offers no
          programs, disk images or ROMs for download, there is no way to copy files from a machine
          to your own computer, and the machines have no connection to the internet. The one thing
          you can take with you is a picture: a page you print or fax to the museum&rsquo;s printer
          can be saved as an image.
        </p>

        <h2 className="about-title" id="counting">What the museum counts</h2>
        <p className="about-lede">
          To see what is worth building, the museum counts what its visitors do: the site or link
          they came by, the country and kind of device, how long they stayed, which rooms,
          cards and machines they opened, how many clicks and key presses a machine got, and that a page was
          printed, a fax sent, an old web page opened or a message written to the chat robot. It
          counts them only: what you type, print, fax or write is not in these statistics. A visit has no
          name in them, and your internet address is not kept with it. One cookie, which lasts a week, tells one
          visitor from the next. The counting is done on the museum&rsquo;s own computer, no other
          company gets it, and it is deleted after 400 days.
        </p>

        <h2 className="about-title" id="contact">Contact and rights holders</h2>
        <p className="about-lede">
          Write to <a href={`mailto:${CONTACT}`}>{CONTACT}</a>. If you hold the rights to something
          shown here and want it corrected or removed, say which machine, text or picture it is,
          what right you hold and how to reach you. A machine can be taken out of use at once, and
          when a request looks justified that is done while it is being looked into.
        </p>

        <h2 className="about-title about-title--notes">Release notes</h2>
        <ReleaseNotes />
      </div>
    </div>
  );
}
