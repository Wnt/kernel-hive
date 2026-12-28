// Central config. Rename the museum here — it flows through the whole UI.
export const MUSEUM_NAME = 'The Kernel Hive';

// Rotated in the app bar (see .appbar-tag in index.css) — order matches the
// nth-child animation-delay rules there, so add/remove/reorder in both places.
export const MUSEUM_TAGLINES = [
  'More than a hundred old systems.',
  'Break anything you like. It can be reset.',
  "The internet's weirdest server room.",
  'Old computers that you can use.',
  'Your grandpa\'s favourite OS. Still running.',
] as const;
