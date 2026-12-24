import { createElement, type ReactElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { afterAll, describe, expect, it, vi } from 'vitest';
import { KeyboardToggleBadge } from './KeyboardToggleBadge';
import { PRESENT_CSS } from './styles';
import { TouchControlBadge } from './TouchControlBadge';

vi.stubGlobal('document', { fullscreenElement: null });
afterAll(() => { vi.unstubAllGlobals(); });

// On a phone these stand where the film of the boot has Skip and 0.5x.
const badges: [string, ReactElement][] = [
  ['keyboard', createElement(KeyboardToggleBadge, { onOpen: () => {} })],
  ['right-click', createElement(TouchControlBadge, { state: { armMode: 'none' } as never, onArm: () => {} })],
];

describe('the buttons over the picture while the boot film plays', () => {
  it.each(badges)('%s: the outermost element, which takes the taps, is the one that is hidden', (_, badge) => {
    const [outermost] = /^<div[^>]*>/.exec(renderToStaticMarkup(badge))!;
    expect(outermost).toContain('pointer-events:auto');
    expect(outermost).toContain('data-touch-badge');
    expect(PRESENT_CSS).toContain('.sv-stage:has([data-boot-film]) [data-touch-badge] { visibility: hidden; }');
  });
});
