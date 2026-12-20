import type { ReactNode } from 'react';
import type { PosterInlineRun } from '../types';

/** Inline poster runs (text, strong, emphasis, safe links) as React nodes. */
export function renderRuns(runs: PosterInlineRun[], keyPrefix: string): ReactNode {
  return runs.map((run, index) => {
    const key = `${keyPrefix}-${index}`;
    switch (run.kind) {
      case 'text':
        return run.text;
      case 'emphasis':
        return <em key={key}>{renderRuns(run.children, key)}</em>;
      case 'strong':
        return <strong key={key}>{renderRuns(run.children, key)}</strong>;
      case 'link': {
        const external = /^https?:\/\//.test(run.href);
        return (
          <a
            key={key}
            href={run.href}
            target={external ? '_blank' : undefined}
            rel={external ? 'noreferrer' : undefined}
          >
            {renderRuns(run.children, key)}
          </a>
        );
      }
    }
  });
}
