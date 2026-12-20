import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { describe, expect, it } from 'vitest';
import type { PosterTableBlock } from '../types';
import { PosterTable } from './posterBlocks';

const text = (value: string) => [{ kind: 'text' as const, text: value }];

describe('poster spec table', () => {
  const block: PosterTableBlock = {
    kind: 'table',
    header: [text('Part'), text('Detail')],
    rows: [
      [text('Processor'), [{ kind: 'strong', children: text('ARM Cortex-A9') }, { kind: 'text', text: ', 1200 MHz' }]],
      [text('Memory'), text('256 MB DRAM')],
    ],
  };

  it('renders a header row and one row per entry, the first cell as a row header', () => {
    const html = renderToStaticMarkup(createElement(PosterTable, { block, keyPrefix: 't' }));
    expect(html).toContain('<th scope="col">Part</th><th scope="col">Detail</th>');
    expect(html).toContain('<tr><th scope="row">Processor</th><td><strong>ARM Cortex-A9</strong>, 1200 MHz</td></tr>');
    expect(html).toContain('<tr><th scope="row">Memory</th><td>256 MB DRAM</td></tr>');
    expect(html.match(/<tr>/g)).toHaveLength(3);
  });

  it('wraps the table in its own horizontal scroller', () => {
    const html = renderToStaticMarkup(createElement(PosterTable, { block, keyPrefix: 't' }));
    expect(html.startsWith('<div class="exhibit-poster-table-wrap"><table class="exhibit-poster-table">')).toBe(true);
  });
});
