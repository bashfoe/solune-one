import { defineConfig } from 'vite';

// two pages: the site and its 404 (same fonts and tokens)
export default defineConfig({ build: { rollupOptions: { input: { main: 'index.html', lost: '404.html' } } } });
