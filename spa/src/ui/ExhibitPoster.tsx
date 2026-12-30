import { publicAssetUrl } from '../data/publicAssetUrl';
import { Fragment, useEffect, useRef, useState, type CSSProperties } from 'react';
import { createPortal } from 'react-dom';
import { usePosterDoc, useTypeInDoc } from '../data/posterDocs';
import { reach } from '../analytics';
import { did } from '../data/presence';
import type {
  EnrichedVM,
  PosterBlock,
  PosterDoc,
  PosterImage,
} from '../types';
import { PosterTable } from './posterBlocks';
import { renderRuns } from './posterRuns';
import './ExhibitPoster.css';
import PosterGalleryCarousel from './PosterGalleryCarousel';
import { gallerySlotIndex } from './posterGallerySection';
import { currentFullscreenElement } from './fullscreen';
import { beginPosterReadEpisode } from './posterReadEpisode';

function PosterFigure({ image, hero = false }: { image: PosterImage; hero?: boolean }) {
  const [missing, setMissing] = useState(false);
  if (missing) return null;
  return (
    <figure className={hero ? 'exhibit-poster-hero' : 'exhibit-poster-figure'}>
      <img src={publicAssetUrl(image.src)} alt={image.alt} onError={() => setMissing(true)} />
      <figcaption>
        {image.caption}
        {image.credit && <span className="exhibit-poster-credit"> {image.credit}</span>}
      </figcaption>
    </figure>
  );
}

function Block({ block, index }: { block: PosterBlock; index: number }) {
  const key = `block-${index}`;
  switch (block.kind) {
    case 'heading':
      return block.level === 2
        ? <h2>{renderRuns(block.runs, key)}</h2>
        : <h3>{renderRuns(block.runs, key)}</h3>;
    case 'paragraph':
      return <p>{renderRuns(block.runs, key)}</p>;
    case 'list':
      return (
        <ul>
          {block.items.map((item, itemIndex) => (
            <li key={`${key}-${itemIndex}`}>{renderRuns(item, `${key}-${itemIndex}`)}</li>
          ))}
        </ul>
      );
    case 'quote':
      return <blockquote>{renderRuns(block.runs, key)}</blockquote>;
    case 'image':
      return (
        <figure className="exhibit-poster-figure">
          <img src={publicAssetUrl(block.src)} alt={block.alt} />
        </figure>
      );
    case 'table':
      return <PosterTable block={block} keyPrefix={key} />;
  }
}

/**
 * An 8-bit machine's memory does not survive being rounded to whole megabytes:
 * `ramMB: 0` rendered as "0 MB", which is not merely imprecise but wrong -- the
 * card said zero beside an `arch` line reading "64 KB". Stations under a megabyte
 * carry `ramKB` instead and are shown in their own unit.
 */
function formatRam(ramMB?: number, ramKB?: number): string {
  if (ramKB !== undefined && ramKB > 0) return `${ramKB} KB`;
  if (ramMB !== undefined && ramMB > 0) return `${ramMB} MB`;
  return '—';
}

function factRows(vm: EnrichedVM): Array<[string, string]> {
  return [
    ['Year', String(vm.year)],
    ['Lineage', vm.lineage],
    ['Architecture', vm.arch],
    ['RAM', formatRam(vm.ramMB, vm.ramKB)],
    ['Iconic software', vm.eraSoftware.join(' · ') || '—'],
    ['Period browser', vm.periodBrowser || '—'],
    ['Iconic apps', vm.iconicApps.join(' · ') || '—'],
  ];
}

/** Why this visitor sees a card instead of the machine. */
function closedWords(closed: NonNullable<EnrichedVM['closed']>) {
  return closed === 'nobody'
    ? 'This machine is out of use for now. You can still look at it and read about it.'
    : <>This machine is for visitors the museum has invited. An account you made yourself does not open it. If you have an invitation, <a href="/login">sign in with it</a>.</>;
}

export default function ExhibitPoster({
  osId,
  vm,
  machine,
  brochure,
  onUse,
  onClose,
}: {
  osId: string;
  vm: EnrichedVM;
  /** The computer the exhibit stands on in the 3D museum. */
  machine?: string;
  /** What to show of an exhibit without a station, which has no poster of its own. */
  brochure?: { doc: PosterDoc; facts: [string, string][] };
  /** Opens the station itself; left out where one is already at it. */
  onUse?: () => void;
  onClose: () => void;
}) {
  const own = usePosterDoc(osId);
  const poster = brochure?.doc ?? own;
  // The machine's own manuals (registry/examples/<id>/index.json) — linked here
  // too, so they are one tap away without opening the type-in editor.
  const manuals = useTypeInDoc(osId)?.manuals ?? [];
  const posterReady = poster !== undefined;
  const panelRef = useRef<HTMLElement>(null);
  const closeRef = useRef<HTMLButtonElement>(null);
  // `.exhibit-poster-backdrop` is the scroll container, not `.exhibit-poster`
  // (which is `overflow: hidden` — see ExhibitPoster.css, where the sticky
  // close button depends on the same fact).
  const scrollRef = useRef<HTMLDivElement>(null);
  useEffect(() => did('card', osId), [osId]);

  useEffect(() => {
    // The doc arrives async; focus management only applies once the panel exists.
    if (!posterReady) return;
    const previouslyFocused = document.activeElement as HTMLElement | null;
    closeRef.current?.focus();

    const onKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        event.preventDefault();
        event.stopImmediatePropagation();
        onClose();
        return;
      }
      if (event.key !== 'Tab') return;
      const panel = panelRef.current;
      if (!panel) return;
      const focusable = Array.from(
        panel.querySelectorAll<HTMLElement>('a[href], button:not([disabled]), [tabindex]:not([tabindex="-1"])'),
      );
      if (focusable.length === 0) {
        event.preventDefault();
        panel.focus();
        return;
      }
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (event.shiftKey && document.activeElement === first) {
        event.preventDefault();
        last.focus();
      } else if (!event.shiftKey && document.activeElement === last) {
        event.preventDefault();
        first.focus();
      }
    };

    window.addEventListener('keydown', onKeyDown, true);
    return () => {
      window.removeEventListener('keydown', onKeyDown, true);
      previouslyFocused?.focus();
    };
  }, [onClose, posterReady]);

  // ---- is any of this prose read? ------------------------------------------
  // One episode per opened poster: visible dwell, deepest scroll depth, and the
  // number of times the reader turned back. Keyed on `posterReady` because the
  // doc arrives async and there is nothing to scroll until it has — the same
  // reason the focus effect above waits for it. See posterReadEpisode.ts for
  // what these observe and, more importantly, what they do not claim.
  useEffect(() => {
    if (!posterReady) return;
    const el = scrollRef.current;
    const episode = beginPosterReadEpisode();
    const onScroll = () => {
      if (!el) return;
      episode.scrolled(el.scrollTop, el.clientHeight, el.scrollHeight);
    };
    el?.addEventListener('scroll', onScroll, { passive: true });
    return () => {
      el?.removeEventListener('scroll', onScroll);
      // Settled on EVERY teardown path, including the poster dismissed unread.
      episode.end();
    };
  }, [posterReady]);

  if (!poster) return null;
  const heroImage = poster.hero
    ? poster.images.find((image) => image.src === poster.hero) ?? {
        src: poster.hero,
        alt: '',
        caption: '',
      }
    : undefined;
  const remainingImages = poster.images.filter((image) => image.src !== poster.hero);
  const style = { '--poster-accent': vm.accent } as CSSProperties;
  const titleId = `exhibit-poster-title-${osId}`;
  const gallery = poster.gallery;
  const galleryAfterIndex = gallerySlotIndex(poster.blocks, gallery);

  return createPortal((
    <div
      ref={scrollRef}
      className="exhibit-poster-backdrop"
      style={style}
      onMouseDown={(event) => {
        if (event.target === event.currentTarget) onClose();
      }}
    >
      <div className="exhibit-poster-close-anchor">
        <button
          ref={closeRef}
          className="exhibit-poster-close"
          type="button"
          onClick={onClose}
          aria-label={`Close exhibit information for ${poster.title}`}
        >
          <span aria-hidden="true">×</span>
        </button>
      </div>

      <article
        ref={panelRef}
        className="exhibit-poster"
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        tabIndex={-1}
      >
        <header className="exhibit-poster-header">
          <p className="exhibit-poster-kicker">Kernel Hive · Exhibit notes</p>
          <h1 id={titleId}>{poster.title}</h1>
          <p className="exhibit-poster-subtitle">{poster.subtitle}</p>
          {vm.closed && <p className="exhibit-poster-closed">{closedWords(vm.closed)}</p>}
          {onUse && <button type="button" className="exhibit-poster-use" onClick={onUse}>Use this machine</button>}
        </header>

        <dl className="exhibit-poster-facts" aria-label="Exhibit facts">
          {(brochure?.facts ?? [...(machine ? [['Machine', machine]] : []), ...(poster.facts ?? factRows(vm))]).map(([label, value]) => (
            <div key={label}>
              <dt>{label}</dt>
              <dd>{value}</dd>
            </div>
          ))}
        </dl>

        {heroImage && <PosterFigure image={heroImage} hero />}

        <div className="exhibit-poster-essay">
          {poster.blocks.map((block, index) => (
            <Fragment key={index}>
              <Block block={block} index={index} />
              {gallery && index === galleryAfterIndex && (
                <PosterGalleryCarousel
                  images={gallery.images}
                  adLinks={gallery.adLinks}
                  idPrefix={`exhibit-poster-${osId}`}
                />
              )}
            </Fragment>
          ))}
          {remainingImages.map((image) => <PosterFigure key={image.src} image={image} />)}
          {manuals.length > 0 && (
            <section aria-label="Manuals">
              <h2>Manuals</h2>
              <ul>
                {manuals.map((m) => (
                  <li key={m.url}>
                    <a href={m.url} target="_blank" rel="noreferrer" onClick={() => reach('poster.manual.opened', 'act')}>
                      {m.title}
                    </a>
                    {m.lang && m.lang !== 'en' ? ` (${m.lang})` : ''}
                    {m.note ? ` · ${m.note}` : ''}
                  </li>
                ))}
              </ul>
            </section>
          )}
        </div>

        <footer className="exhibit-poster-footer">
          · The Kernel Hive ·
        </footer>
      </article>
    </div>
  ), currentFullscreenElement() ?? document.body);
}
