/** The few signs on the picture's edge, all drawn on a 24 by 24 grid. */
const PATHS = {
  close: 'M5 5l14 14M19 5L5 19',
  enter: 'M14 4h5v16h-5M4 12h11M11 8l4 4-4 4',
  grid: 'M4 4h6v6H4zM14 4h6v6h-6zM4 14h6v6H4zM14 14h6v6h-6z',
  find: 'M10.5 4a6.5 6.5 0 1 0 0 13 6.5 6.5 0 0 0 0-13zM15.3 15.3L20.5 20.5',
  full: 'M9 4H4v5M15 4h5v5M9 20H4v-5M15 20h5v-5',
  together: 'M4 9h5V4M20 9h-5V4M4 15h5v5M20 15h-5v5',
  keyboard: 'M3 6h18v12H3zM7 10h.01M11 10h.01M15 10h.01M18 10h.01M8 14.5h8',
};

export default function Icon({ name }: { name: keyof typeof PATHS }) {
  return (
    <svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
      <path d={PATHS[name]} />
    </svg>
  );
}
