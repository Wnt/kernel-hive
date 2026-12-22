// A visible Chrome that stays behind the user's windows, shared by all scripts on this Mac.
// page(w, h) opens a window of its own in it without taking the focus; close pages, not the browser.
const {chromium} = require('playwright'), {spawnSync} = require('child_process'), os = require('os');
const PORT = +(process.env.HQ_CHROME_PORT || 9364), URL = `http://127.0.0.1:${PORT}`;
const up = () => fetch(URL + '/json/version').then(r => r.ok, () => false);
exports.connect = async () => {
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
    for (let i = 0; i < 60 && !await up(); i++) await new Promise(r => setTimeout(r, 250));
  }
  const b = await chromium.connectOverCDP(URL), ctx = b.contexts()[0], cdp = await b.newBrowserCDPSession();
  let turn = Promise.resolve();
  const open = async (width, height) => {
    const next = ctx.waitForEvent('page');
    await cdp.send('Target.createTarget', {url: 'about:blank', background: true, newWindow: true, width, height});
    const p = await next;
    await p.setViewportSize({width, height});
    return p;
  };
  return {
    page: (w, h) => (turn = turn.then(() => open(w, h))),  // one at a time
    done: () => b.close(),  // over CDP this only disconnects
  };
};
