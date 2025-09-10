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
    // Ensure the dev server is reachable from the host when running in Docker
    host: true,
    port: 5173,
    // Keep the exact port, don't auto-increment
    strictPort: true,
  },
});
