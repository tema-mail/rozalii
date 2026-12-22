// robots.txt: стенд закрыт целиком; бой – открыт, служебные закрыты, метки рекламы склеены (Clean-param Яндекса).
import type { APIRoute } from 'astro';

export const GET: APIRoute = ({ site }) => {
  const stand = import.meta.env.PUBLIC_STAND === '1';
  const body = stand
    ? 'User-agent: *\nDisallow: /\n'
    : ['User-agent: *', 'Disallow: /thank-you/', 'Disallow: /request/', '',
       'User-agent: Yandex', 'Disallow: /thank-you/', 'Disallow: /request/',
       'Clean-param: utm_source&utm_medium&utm_campaign&utm_content&utm_term&yclid&gclid&from', '',
       `Sitemap: ${new URL('/sitemap.xml', site).href}`, ''].join('\n');
  return new Response(body, { headers: { 'Content-Type': 'text/plain; charset=utf-8' } });
};
