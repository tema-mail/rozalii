import { defineConfig } from 'astro/config';
import preact from '@astrojs/preact';
import { fileURLToPath } from 'node:url';

// Опт opt.rozalii.ru – регион Вебмастера «Россия», ЛК не ставим (Артём 22.12.2026). Стенд – opt.rozalii.deford.ru.
// Фото товаров берутся из розницы при сборке (public/img – ссылка на ../retail/public/img).
const SITE = process.env.PUBLIC_SITE_URL || 'https://opt.rozalii.ru';

export default defineConfig({
  site: SITE,
  integrations: [preact()],
  trailingSlash: 'always',
  build: { format: 'directory', inlineStylesheets: 'auto' },
  devToolbar: { enabled: false },
  vite: {
    resolve: { alias: { '@shared': fileURLToPath(new URL('../shared', import.meta.url)) } },
    server: { fs: { allow: ['..'] } },
    define: { 'import.meta.env.PUBLIC_KIND': JSON.stringify('opt') },
  },
});
