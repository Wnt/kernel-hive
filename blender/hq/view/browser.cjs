// A visible Chrome that stays behind the user's windows, shared by all scripts on this Mac.
// page(w, h) opens a window of its own in it without taking the focus; done() closes the run's own windows.
// Whoever starts the Chrome also starts `node browser.cjs watch`, which closes it after 10 idle minutes,
// so windows left behind by a stopped run do not pile up.
const {spawn, spawnSync} = require('child_process'), os = require('os');
const PORT = +(process.env.HQ_CHROME_PORT || 9364), URL = `http://127.0.0.1:${PORT}`;
const up = () => fetch(URL + '/json/version').then(r => r.ok, () => false);
const wait = ms => new Promise(r => setTimeout(r, ms));
// true while a program other than Chrome is connected to the debugging port, and also when lsof cannot tell
const inUse = () => {
  const r = spawnSync('/usr/sbin/lsof', ['-nP', `-iTCP:${PORT}`, '-sTCP:ESTABLISHED', '-Fpn'], {encoding: 'utf8'});
  if (r.error || r.status > 1) return true;
  let pid = 0;
  return r.stdout.split('\n').some(l => {
    if (l[0] === 'p') pid = +l.slice(1);
    return l[0] === 'n' && l.endsWith(`->127.0.0.1:${PORT}`) && pid !== process.pid;
  });
};
const watch = async () => {
  const limit = +(process.env.HQ_CHROME_IDLE_MIN || 10) * 60e3;
  for (let last = Date.now(); await up(); await wait(5000)) {
    if (inUse()) last = Date.now();
    if (Date.now() - last < limit) continue;
    const {webSocketDebuggerUrl} = await (await fetch(URL + '/json/version')).json(), ws = new WebSocket(webSocketDebuggerUrl);
    await new Promise((ok, no) => { ws.onopen = ok; ws.onerror = no; });
    ws.send(JSON.stringify({id: 1, method: 'Browser.close'}));
    await wait(3000);
    return;
  }
};
if (require.main === module && process.argv[2] === 'watch') watch().then(() => process.exit(0), () => process.exit(1));
exports.connect = async () => {
  const {chromium} = require('playwright');
  if (process.platform !== 'darwin') {
    const b = await chromium.launch({executablePath: process.env.CHROME || undefined,
      args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--no-sandbox']});
    return {page: (w, h) => b.newPage({viewport: {width: w, height: h}}), done: () => b.close()};
  }
  if (!await up()) {
    // -g and no startup window: stays behind; -n: a new instance beside the user's own Chrome
    spawnSync('open', ['-g', '-n', '-a', 'Google Chrome', '--args', `--remote-debugging-port=${PORT}`,
      `--user-data-dir=${os.homedir()}/.cache/hq-chrome-${PORT}`, '--no-startup-window', '--no-first-run', '--no-default-browser-check', '--use-angle=metal',
      '--disable-backgrounding-occluded-windows', '--disable-renderer-backgrounding', '--disable-background-timer-throttling']);
    for (let i = 0; i < 60 && !await up(); i++) await wait(250);
    spawn(process.execPath, [__filename, 'watch'], {detached: true, stdio: 'ignore'}).unref();
  }
  const b = await chromium.connectOverCDP(URL), ctx = b.contexts()[0], cdp = await b.newBrowserCDPSession();
  let turn = Promise.resolve();
  const own = [];
  const open = async (width, height) => {
    // other scripts open windows in the same browser at the same moment: take the one with our own target id
    const {targetId} = await cdp.send('Target.createTarget', {url: 'about:blank', background: true, newWindow: true, width, height});
    const id = async p => {
      const s = await ctx.newCDPSession(p).catch(() => null);
      if (!s) return null;
      const r = await s.send('Target.getTargetInfo').catch(() => null);
      await s.detach().catch(() => {});
      return r && r.targetInfo.targetId;
    };
    const seen = new Set();
    let p = null;
    for (let i = 0; i < 200 && !p; i++) {
      for (const q of ctx.pages()) {
        if (seen.has(q)) continue;
        if (await id(q) === targetId) { p = q; break; }
        seen.add(q);
      }
      if (!p) await wait(50);
    }
    if (!p) throw new Error('the new window did not appear');
    own.push(p);
    await p.setViewportSize({width, height});
    return p;
  };
  return {
    page: (w, h) => (turn = turn.then(() => open(w, h))),  // one at a time
    done: async () => {
      await Promise.all(own.map(p => p.isClosed() || p.close().catch(() => {})));
      await b.close();  // over CDP this only disconnects
    },
  };
};
