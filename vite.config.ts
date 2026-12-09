import { defineConfig } from 'vite';

// two pages: the site and its 404 (same fonts and tokens)
// BASE is the sub-path on GitHub Pages (/solune-one/); locally the site sits at the root
export default defineConfig({ base: process.env.BASE || '/', build: { rollupOptions: { input: { main: 'index.html', lost: '404.html' } } } });
