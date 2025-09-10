import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import { resolve } from 'path';

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@marketing-hub/ui': resolve(__dirname, '../../packages/ui/src'),
    },
  },
  server: {
    port: 5173,
  },
});

