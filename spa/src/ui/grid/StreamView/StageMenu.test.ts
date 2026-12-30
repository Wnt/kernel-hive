// Browser fullscreen shows only the machine: the way back to the gallery is for the window.
import { createElement, type ComponentProps } from 'react';
import { act, create, type ReactTestInstance } from 'react-test-renderer';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { StageMenu } from './StageMenu';

const toggleFullscreen = vi.fn();
function menu(fs: boolean) {
  vi.stubGlobal('document', Object.assign(new EventTarget(), { fullscreenElement: fs ? {} : null }));
  const props = {
    osId: 'amiga', dotColor: '', statusLabel: '', streamable: false, transport: 'showcase', fs, mobile: false, oskOpen: false,
    restoreState: 'idle', restoreToGolden: () => {}, demoState: 'idle', demoTypeIn: () => {}, toggleFullscreen, exit: () => {}, posterAvailable: false,
  } as ComponentProps<typeof StageMenu>;
  let root!: ReturnType<typeof create>;
  act(() => { root = create(createElement(StageMenu, props)); });
  const named = (label: string) => root.root.findAll((one: ReactTestInstance) => one.type === 'button' && (one.props['aria-label'] ?? one.props.title) === label);
  return { named };
}

describe('the signs over a machine', () => {
  afterEach(() => { vi.unstubAllGlobals(); });

  it('lead back to the gallery from the window only', () => {
    expect(menu(false).named('Back to the gallery')).toHaveLength(1);
    expect(menu(true).named('Back to the gallery')).toHaveLength(0);
  });

  it('lead out of fullscreen too, for whoever has no Escape', () => {
    const { named } = menu(true);
    act(() => { named('Controls')[0].props.onClick(); });
    act(() => { named('Leave fullscreen')[0].props.onClick(); });
    expect(toggleFullscreen).toHaveBeenCalledOnce();
  });
});
