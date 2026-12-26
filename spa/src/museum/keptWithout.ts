/** The browser keeps a page one has left, to show it again at once on the way back, and with it all the
 *  graphics memory of the hall. The next page's hall beside it is more than an iPhone has: it stops
 *  drawing. So the hall goes with its visitor (`letGo`), and is opened `anew` for one who comes back.
 *  Returns what ends this; that says whether the hall is still there. */
export function keptWithout(letGo: () => void, anew: () => void): () => boolean {
  let there = true;
  const hide = () => {
    if (!there) return;
    there = false;
    letGo();
  };
  const show = () => { if (!there) anew(); };
  window.addEventListener('pagehide', hide);
  window.addEventListener('pageshow', show);
  return () => {
    window.removeEventListener('pagehide', hide);
    window.removeEventListener('pageshow', show);
    return there;
  };
}
