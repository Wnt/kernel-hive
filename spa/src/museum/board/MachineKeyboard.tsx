import { useCallback, useEffect, useLayoutEffect, useMemo, useRef, useState, useSyncExternalStore } from 'react';
import { reach } from '../../analytics';
import type { StreamControlHandle } from '../../three/useStreamControl';
import { KeySurface } from '../../ui/keyboard/KeySurface';
import { keyAt, layoutOf, type Room } from './boardLayout';
import type { Board, BoardPage } from './boardTypes';
import { Keys } from './Keys';
import { darker, lighter } from './shade';
import './board.css';

const MODIFIER = /^(Shift|Control|Alt|Meta)|^shift|^ctrl$|^cbm$/;
const PAGES: Record<BoardPage['id'], { sign: string; name: string }> = {
  all: { sign: '', name: 'All keys' },
  main: { sign: 'ABC', name: 'Letters' },
  more: { sign: 'F1 \u2190\u2192', name: 'Function keys, signs and arrows' },
  pad: { sign: '789', name: 'Number pad' },
};

/**
 * The machine's own keyboard for the thumbs, in place of the page's: the keys that
 * stand before the screen in the hall, in their colours and with their print, laid
 * out for the width there is.
 */
export default function MachineKeyboard({ board, control, onClose }: { board: Board; control: StreamControlHandle | null; onClose: () => void }) {
  const latest = useRef(control);
  useEffect(() => { latest.current = control; }, [control]);
  const [sender] = useState(() => board.sender(() => latest.current));
  const down = useSyncExternalStore(sender.subscribe, sender.snapshot);

  // Nothing may stay pressed on the machine when the page goes away, or its connection does.
  useEffect(() => {
    const letGo = () => sender.releaseAll();
    const hidden = () => { if (document.hidden) letGo(); };
    window.addEventListener('blur', letGo);
    window.addEventListener('pagehide', letGo);
    document.addEventListener('visibilitychange', hidden);
    return () => {
      window.removeEventListener('blur', letGo);
      window.removeEventListener('pagehide', letGo);
      document.removeEventListener('visibilitychange', hidden);
      letGo();
    };
  }, [sender, control]);

  const place = useRef<HTMLDivElement>(null);
  const [room, setRoom] = useState<{ wide: number; page: Room } | null>(null);
  useLayoutEffect(() => {
    const measure = () => {
      if (!place.current) return;
      const { paddingTop, paddingBottom } = getComputedStyle(place.current.parentElement!);
      setRoom({ wide: place.current.clientWidth, page: { wide: window.innerWidth, high: window.innerHeight, below: parseFloat(paddingTop) + parseFloat(paddingBottom) } });
    };
    measure();
    window.addEventListener('resize', measure);
    return () => window.removeEventListener('resize', measure);
  }, []);

  const [chosen, setChosen] = useState<BoardPage['id']>('main');
  const layout = useMemo(() => room && layoutOf(board, room.wide, room.page), [board, room]);
  const page = layout && (layout.pages.find(({ id }) => id === chosen) ?? layout.pages[0]);
  const size = page && layout.size(page);
  const press = useCallback((id: string) => {
    reach('keyboard.osk.used', 'act');
    sender.press(id);
  }, [sender]);

  const { look } = board;
  const isDark = (color: string) => parseInt(color.slice(1, 3), 16) < 128;
  const dark = isDark(look.shell);
  // The dark print of light keys would not show on a dark case.
  const print = !dark ? '#2b2c33' : isDark(look.ink) ? '#f0efe9' : look.ink;
  const colors = {
    '--shell': look.shell, '--shell-light': lighter(look.shell, dark ? 0.12 : 0.35), '--shell-dark': darker(look.shell, 0.2),
    '--well': look.well, '--print': print,
  } as React.CSSProperties;

  return (
    <div className="machine-keys" style={colors}>
      <div className="machine-keys-strip">
        {layout && layout.pages.length > 1 && layout.pages.map(({ id }) => (
          <button key={id} type="button" aria-label={PAGES[id].name} aria-pressed={page?.id === id} onClick={() => setChosen(id)}>{PAGES[id].sign}</button>
        ))}
        <button type="button" className="machine-keys-close" aria-label="Close the keyboard" onClick={onClose}>
          <svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round"><path d="M5 9l7 7 7-7" /></svg>
        </button>
      </div>
      <div ref={place} className="machine-keys-well">
        {page && size && (
          <KeySurface label="Keyboard" keyAt={(at) => keyAt(page.keys, at, size)} onPress={press} onRelease={sender.release} isModifier={(id) => MODIFIER.test(id)}>
            <Keys page={page} look={look} {...size} down={down} />
          </KeySurface>
        )}
      </div>
    </div>
  );
}
