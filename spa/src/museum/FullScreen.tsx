import { useFullscreenOn } from '../ui/chromeDock';
import { fullscreenOffered } from '../ui/fullscreen';
import { LOCAL_KEYS_ATTR } from '../ui/grid/StreamView/keyboardLock';
import { toggleFullScreen } from './fullScreenMode';
import Icon from './icons';

const LOCAL_KEYS = { [LOCAL_KEYS_ATTR]: '' };

/** Fills the screen with the hall. It stands next to the last sign in the corner, so it is always in the same place. */
export default function FullScreenButton() {
  const on = useFullscreenOn();
  if (!fullscreenOffered()) return null;
  const label = on ? 'Leave full screen' : 'Full screen';
  return (
    <button {...LOCAL_KEYS} type="button" className="museum-icon" aria-label={label} title={label} onClick={(event) => toggleFullScreen(event.currentTarget)}>
      <Icon name={on ? 'window' : 'screen'} />
    </button>
  );
}
