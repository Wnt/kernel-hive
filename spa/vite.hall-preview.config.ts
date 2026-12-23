import path from 'node:path';
import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

// The museum alone, as a folder that runs from any address: scripts/dev/hall-preview.sh.
export default defineConfig({
  root: path.resolve(import.meta.dirname, 'hall-preview'),
  base: './',
  publicDir: false,
  plugins: [react()],
  define: {
    'import.meta.env.VITE_HALL_BASE': JSON.stringify('./hall/'),
    'import.meta.env.VITE_HALL_PACKED': JSON.stringify('.gz.bin'),
    'import.meta.env.VITE_KH_BUILD_ID': JSON.stringify('hall-preview'),
  },
  build: { target: 'es2022', emptyOutDir: true },
});
