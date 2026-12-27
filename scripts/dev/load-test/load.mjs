#!/usr/bin/env node
// A crowd at the museum's door, in steps, that stops by itself. See README.md beside this.
import { readFileSync, statSync, writeFileSync } from 'node:fs';
import { connect } from 'node:http2';
import { parseArgs } from 'node:util';

const HOSTS = ['kernelhive.fi', 'kernelhive.madekivi.fi'];
const { values: ask } = parseArgs({ options: {
  host: { type: 'string', default: HOSTS[0] },
  token: { type: 'string' },
  watch: { type: 'string' },
  kind: { type: 'string', default: 'pages' }, // pages: idle visitors; files: visitors who load the hall once
  steps: { type: 'string' },
  secs: { type: 'string' }, // a step's length; with files its longest
  'poll-secs': { type: 'string', default: '60' }, // how often an idle page asks /clientcmd; 5 before the change
  'max-gb': { type: 'string', default: '4' },
  out: { type: 'string', default: 'load-test.json' },
} });
const LIMIT = { errors: 0.02, p95: ask.kind === 'files' ? 60_000 : 2_000 };
const steps = (ask.steps ?? (ask.kind === 'files' ? '16,64,128,192' : '10,50,200,500,1000,2000')).split(',').map(Number);
const secs = Number(ask.secs ?? (ask.kind === 'files' ? 75 : 8));
const pollSecs = Number(ask['poll-secs']);
const maxBytes = Number(ask['max-gb']) * 1e9;

const fail = (why) => { console.error(`load-test: ${why}`); process.exit(2); };
const copy = /^127\.0\.0\.1:\d+$/.test(ask.host); // a copy of the server on this computer
if (!copy && !HOSTS.includes(ask.host)) fail(`only our own addresses: ${HOSTS.join(', ')}`);
if (!ask.token || !ask.watch) fail('--token <file> and --watch http://<watcher> are needed');
if (!['pages', 'files'].includes(ask.kind) || !(secs > 0 && secs <= 90) || !(pollSecs >= 1) || !(maxBytes > 0 && maxBytes <= 5e9)
  || !steps.length || steps.some((n) => !(n > 0 && n <= 3000))) fail('a step, a time or a size is out of range');
if (statSync(ask.token).mode & 0o077) fail('the token file is readable by others: chmod 600');
const headers = {
  'x-kh-load-test': readFileSync(ask.token, 'utf8').trim(), 'user-agent': 'kh-load-test', origin: `https://${ask.host}`,
};

const sleep = (ms) => new Promise((done) => { setTimeout(done, ms); });
let stopped = '';
const stop = (why) => { stopped ||= why; };
process.on('SIGINT', () => stop('interrupted'));

async function watcher(path) {
  const answer = await fetch(new URL(path, ask.watch), { signal: AbortSignal.timeout(3000) });
  if (!answer.ok) throw new Error(`watcher: ${answer.status}`);
  return answer.json();
}

let bytes = 0;
const open = new Set();
/** One browser: one HTTP/2 connection and its cookie. */
class Visitor {
  cookie = '';
  connection() {
    if (!this.line || this.line.closed || this.line.destroyed) {
      this.line = connect(`${copy ? 'http' : 'https'}://${ask.host}`);
      this.line.on('error', () => {});
      open.add(this.line);
      this.line.on('close', () => open.delete(this.line));
    }
    return this.line;
  }
  ask(path, body) {
    const began = performance.now();
    return new Promise((done) => {
      const end = (status, text = '') => done({ status, text, ms: performance.now() - began });
      const request = this.connection().request({
        ':path': path, ':method': body ? 'POST' : 'GET', ...headers, ...(this.cookie && { cookie: this.cookie }),
        ...(body && { 'content-type': 'application/json', 'content-length': Buffer.byteLength(body) }),
      });
      let status = 0;
      const pieces = [];
      request.setTimeout(ask.kind === 'files' ? 90_000 : 20_000, () => { request.close(); end(0); });
      request.on('response', (got) => {
        status = got[':status'];
        const cookie = got['set-cookie']?.find((c) => c.startsWith('osg_visit='));
        if (cookie) this.cookie = cookie.split(';')[0];
      });
      request.on('data', (piece) => { bytes += piece.length; if (body) pieces.push(piece); });
      request.on('end', () => end(status, Buffer.concat(pieces).toString()));
      request.on('error', () => end(0));
      request.on('close', () => end(status && request.rstCode === 0 ? status : 0));
      request.end(body);
    });
  }
  leave() { this.line?.destroy(); }
}

const VISIT = JSON.stringify({ from: '', via: '', hall: true, did: [] });
/** What an idle page asks, in seconds between two. */
const IDLE = [['/clientcmd?since=0&session=00000000&tile=', null, pollSecs], ['/visit', VISIT, 60], ['/auth/state', null, 60]];

async function live(visitor, until, note, files, going) {
  if (files) {
    // As in a browser: all at once on one connection. True: this visitor got the whole hall.
    const got = await Promise.all(files.map(async (path) => { const it = await visitor.ask(path); note(it); return it.status; }));
    return got.every((status) => status === 200);
  }
  await Promise.all(IDLE.map(async ([path, body, every]) => {
    await sleep(Math.random() * every * 1000);
    while (Date.now() < until && going()) {
      note(await visitor.ask(path, body ?? undefined));
      await sleep(every * 1000);
    }
  }));
}

const at = (sorted, share) => Math.round(sorted[Math.min(sorted.length - 1, Math.floor(sorted.length * share))] ?? 0);

const first = await watcher('/status').catch((error) => fail(`no watcher: ${error.message}`));
if (!first.ok) fail(`the watcher says no: ${first.why}`);
const { files } = await watcher('/files');
const probe = new Visitor();
const said = await probe.ask('/visit', VISIT);
if (said.status !== 200 || !said.text.includes('"counted": false')) fail('the server does not know our token: nothing sent');
probe.leave();

const results = [];
for (const n of steps) {
  if (stopped) break;
  await watcher(`/step?kind=${ask.kind}&n=${n}`);
  const visitors = Array.from({ length: n }, () => new Visitor());
  const answers = [];
  const errors = {};
  const from = bytes;
  const began = Date.now();
  const until = began + secs * 1000;
  let over = false;
  const going = () => !over && !stopped;
  const note = ({ status, ms }) => {
    if (!going()) return;
    answers.push(ms);
    if (status !== 200) errors[status] = (errors[status] ?? 0) + 1;
  };
  const guard = setInterval(async () => {
    const bad = Object.values(errors).reduce((a, b) => a + b, 0);
    if (answers.length >= 50 && bad / answers.length > LIMIT.errors) stop(`errors ${bad} of ${answers.length}`);
    if (answers.length >= 50 && at(answers.toSorted((a, b) => a - b), 0.95) > LIMIT.p95) stop(`slow: p95 over ${LIMIT.p95} ms`);
    if (bytes > maxBytes) stop(`${ask['max-gb']} GB moved`);
    const now = await watcher('/status').catch(() => ({ ok: false, why: 'the watcher is gone' }));
    if (!now.ok) stop(now.why);
  }, 1000);
  const whole = []; // how long each visitor waited for the last file
  let left = n;
  for (const visitor of visitors) {
    void live(visitor, until, note, ask.kind === 'files' ? files : null, going).then((all) => {
      if (!going()) return;
      left -= 1;
      if (all) whole.push(Date.now() - began);
    });
  }
  // The step is over when its time is, or all have the hall; what is still on its way is cut off.
  while (Date.now() < until && left && !stopped) await sleep(100);
  clearInterval(guard);
  const took = (Date.now() - began) / 1000;
  const sorted = answers.toSorted((a, b) => a - b);
  whole.sort((a, b) => a - b);
  results.push({
    kind: ask.kind, visitors: n, ...(ask.kind === 'files' && { whole: whole.length, wholeP50: at(whole, 0.5), wholeLast: at(whole, 1) }), secs: took, requests: answers.length, perSecond: +(answers.length / took).toFixed(1),
    p50: at(sorted, 0.5), p95: at(sorted, 0.95), errors: { ...errors }, mbit: +((bytes - from) * 8 / 1e6 / took).toFixed(1),
  });
  console.log(JSON.stringify(results.at(-1)));
  over = true;
  for (const visitor of visitors) visitor.leave();
  await sleep(1500);
}
for (const line of open) line.destroy();
await watcher('/step?kind=done&n=0').catch(() => {});
const doc = { host: ask.host, at: new Date().toISOString(), pollSecs, stopped, movedMB: Math.round(bytes / 1e6), results };
writeFileSync(ask.out, `${JSON.stringify(doc, null, 1)}\n`);
console.log(stopped ? `stopped: ${stopped}` : 'all steps done', `(${ask.out})`);
process.exit(0); // visitors who were still waiting for their next question
