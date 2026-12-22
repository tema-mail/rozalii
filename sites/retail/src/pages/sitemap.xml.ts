// sitemap.xml розницы – из shared/lib/pages.ts. Стенд тоже отдаёт карту, но robots закрывает его целиком.
import type { APIRoute } from 'astro';
import { retailGroups } from '@shared/lib/pages';

export const GET: APIRoute = ({ site }) => {
  const seen = new Set<string>();
  const urls = retailGroups().flatMap((g) => g.links).map((l) => new URL(l.href, site).href).filter((h) => !seen.has(h) && seen.add(h));
  const body = `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n${urls.map((u) => `  <url><loc>${u}</loc></url>`).join('\n')}\n</urlset>\n`;
  return new Response(body, { headers: { 'Content-Type': 'application/xml; charset=utf-8' } });
};
