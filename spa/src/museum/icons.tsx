/** The few signs on the picture's edge, all drawn on a 24 by 24 grid. */
const PATHS = {
  about: 'M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 11v6M12 7.5v.01',
  close: 'M5 5l14 14M19 5L5 19',
  enter: 'M14 4h5v16h-5M4 12h11M11 8l4 4-4 4',
  grid: 'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',
  find: 'M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13zM15.3 15.3L20.5 20.5',
  page: 'M3 5h18v14H3zM3 9.5h18M6 7.25h.01M9 7.25h.01',
  screen: 'M9 4H4v5M15 4h5v5M9 20H4v-5M15 20h5v-5',
  window: 'M20 4l-6 6M14 5v5h5M4 20l6-6M10 19v-5H5',
  around: 'M21 12c0 2.2-4 4-9 4s-9-1.8-9-4 4-4 9-4c2.6 0 5 .5 6.6 1.3M19.5 5v4.5H15',
  together: 'M4 9h5V4M20 9h-5V4M4 15h5v5M20 15h-5v5',
  right: 'M12 3a6 6 0 0 1 6 6v6a6 6 0 0 1-12 0V9a6 6 0 0 1 6-6zM12 3v7M6 10h12M15 6.5v.5',
  turn: 'M5 3h7v11H5zM16 5a5 5 0 0 1 4 5M18 8.5l2 2 1.5-2.3M9 18v3h11v-7h-4',
  bag: 'M9 8V6a3 3 0 0 1 6 0v2M5 8h14l1 13H4z',
  back: 'M9 14L4 9l5-5M4 9h10a6 6 0 0 1 0 12h-3',
  guide: 'M6 3h8l4 4v14H6zM14 3v4h4M9 12h6M9 16h6',
  sound: 'M4 9.5v5h4l5 4.5V5L8 9.5zM16.5 9a4.5 4.5 0 0 1 0 6M19 6.5a8 8 0 0 1 0 11',
  silent: 'M4 9.5v5h4l5 4.5V5L8 9.5zM17 9.5l5 5M22 9.5l-5 5',
  keyboard: 'M3 6h18v12H3zM7 10h.01M11 10h.01M15 10h.01M18 10h.01M8 14.5h8',
};

export default function Icon({ name }: { name: keyof typeof PATHS }) {
  return (
    <svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d={PATHS[name]} />
    </svg>
  );
}
