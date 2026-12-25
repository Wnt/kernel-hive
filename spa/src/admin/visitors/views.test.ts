import { createElement } from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { describe, expect, it } from 'vitest';
import { Deeds } from './Deeds';
import { ofName } from './deedNames';
import { Funnel } from './Funnel';
import { OutsideNumbers } from './OutsideNumbers';
import { Paths } from './Paths';
import type { VisitorReport } from './visitorsApi';

const steps = { arrived: 4, hall: 3, explored: 2, opened: 2, used: 1, beyond: 1 };
const report: VisitorReport = {
  hours: 6, stepSeconds: 900, from: 9000, to: 10_800, since: 1, didSince: 9900, host: 'museum.example.com',
  now: { visitors: 1, atMachines: 0 },
  totals: { visitors: 4, visits: 5, atMachines: 2, medianSeconds: 60, clicks: 1, keys: 2, waited: 0 },
  points: [{ t: 9000, visitors: 4, atMachines: 2, clicks: 1, keys: 2, did: { fax: 2 } }, { t: 9900, visitors: 0, atMachines: 0, clicks: 0, keys: 0, did: {} }],
  countries: [], devices: [], hosts: [], stations: [], leftOut: { admin: 0, robot: 0 },
  ways: [{ link: 'go', name: 'Short', site: '', ...steps }],
  steps,
  did: [{ what: 'room', visitors: 1, times: 1, of: [{ name: 'the-1980s', visitors: 1, times: 1 }] }, { what: 'fax', visitors: 1, times: 2, of: [{ name: 'win95', visitors: 1, times: 2 }] }],
  paths: { visits: 5, ways: [{ steps: ['hall', 'machine'], more: true, visits: 5 }], ends: [{ name: 'machine', visits: 5 }] },
  loyalty: { visitors: 4, back: 1, gaps: { day: 1, days: 0, week: 0 }, visitsEach: { 1: 3, 2: 1, '3-5': 0, '6+': 0 } },
  outside: {
    things: [
      { id: 'youtube:abc', kind: 'video', title: 'Tour', link: 'go', published: 1, now: { views: 330, likes: 6 }, gained: { views: 30, likes: -1 } },
      { id: 'github:a/b', kind: 'repo', title: 'a/b', link: '', published: 1, now: { stars: 2, forks: 0 }, gained: { stars: 2, forks: 0 } },
    ],
    points: [{ t: 9000, views: 30, likes: 0, stars: 2 }, { t: 9900, views: 0, likes: 0, stars: 0 }],
    since: 1,
    sites: { youtube: { by: 'feed', at: 1, problem: '' }, github: { by: 'api', at: 1, problem: 'HTTP 403' } },
  },
};
const chart = { report, at: null, onAt: () => {} };
const words = (html: string) => html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');

describe('the views of the visitors page', () => {
  it('name a room as its sign does', () => {
    expect(ofName('room', '1995-1999', String)).toBe('1995–1999');
    expect(ofName('room', 'entrance-hall', String)).toBe('Entrance hall');
  });
  it('keep the numbers of other sites apart from the steps', () => {
    const all = words(renderToStaticMarkup(createElement(Funnel, { report, way: null })));
    expect(all).toContain('YouTube views +30 330 in all');
    expect(all).toContain('GitHub stars +2');
    expect(all.indexOf('nobody can be followed')).toBeLessThan(all.indexOf('Arrived'));
    expect(all).toMatch(/Explored it .* 2 50 %/);
    const go = words(renderToStaticMarkup(createElement(Funnel, { report, way: { link: 'go', site: '' } })));
    expect([go.includes('YouTube views'), go.includes('GitHub stars')]).toEqual([true, false]);
  });

  it('name deeds, rooms and places in words', () => {
    const deeds = words(renderToStaticMarkup(createElement(Deeds, { chart, stationName: (id) => id.toUpperCase() })));
    expect(deeds).toContain('Dialled a fax');
    expect(deeds).toContain('The 1980s');
    expect(words(renderToStaticMarkup(createElement(Paths, { report })))).toContain('3D hall A machine …');
  });

  it('tie a video to its visitors by its address, and say when a site did not answer', () => {
    const got = words(renderToStaticMarkup(createElement(OutsideNumbers, { chart })));
    expect(got).toMatch(/Tour \/go 330 \+30 6 −1 4/);
    expect(got).toContain('GitHub did not answer the last time (HTTP 403)');
  });
});
