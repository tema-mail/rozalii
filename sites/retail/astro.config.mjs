import { defineConfig } from 'astro/config';
import preact from '@astrojs/preact';
import { fileURLToPath } from 'node:url';

// Розница rozalii.ru. Стенд – rozalii.deford.ru (адрес задаёт PUBLIC_SITE_URL при сборке).
// Опт – отдельный проект ../opt (opt.rozalii.ru), общий код – ../shared (алиас @shared).
const SITE = process.env.PUBLIC_SITE_URL || 'https://rozalii.ru';

export default defineConfig({
  site: SITE,
  integrations: [preact()],
  trailingSlash: 'always',
  build: { format: 'directory', inlineStylesheets: 'auto' },
  devToolbar: { enabled: false },
  vite: {
    resolve: { alias: { '@shared': fileURLToPath(new URL('../shared', import.meta.url)) } },
    server: { fs: { allow: ['..'] } },
    define: { 'import.meta.env.PUBLIC_KIND': JSON.stringify('retail') },
  },
});
