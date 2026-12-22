// Разметка schema.org для обоих сайтов: организация, крошки, товар, FAQ, список товаров.
import { SITE } from './site';
import type { Product } from './catalog';

export const orgLd = (url: string, opt = false) => ({
  '@context': 'https://schema.org', '@type': opt ? 'Organization' : 'Store',
  name: opt ? 'Розалии – ритуальные венки оптом' : SITE.legal, url,
  telephone: SITE.phones.map((p) => p.text), email: SITE.email,
  address: { '@type': 'PostalAddress', addressLocality: 'Сергиево-Посадский г. о.', streetAddress: 'д. Воронцово, 41с2',
    addressRegion: 'Московская область', addressCountry: 'RU' },
  ...(opt ? { areaServed: 'RU' } : { openingHours: 'Mo-Su 09:00-21:00', areaServed: ['Москва', 'Московская область'] }),
});

export const crumbsLd = (site: URL | undefined, items: { name: string; href: string }[]) => ({
  '@context': 'https://schema.org', '@type': 'BreadcrumbList',
  itemListElement: items.map((c, i) => ({ '@type': 'ListItem', position: i + 1, name: c.name, item: new URL(c.href, site).href })),
});

export const faqLd = (items: [string, string][]) => ({
  '@context': 'https://schema.org', '@type': 'FAQPage',
  mainEntity: items.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a.replace(/<[^>]+>/g, '') } })),
});

/** Товар. Цены нет – offers не ставим: пустая цена в разметке – ошибка для Яндекса и Google. */
export const productLd = (site: URL | undefined, p: Product) => ({
  '@context': 'https://schema.org', '@type': 'Product', name: p.title, sku: p.sku,
  image: p.photos.slice(0, 4).map((x) => new URL(`${x}-1000.webp`, site).href),
  brand: { '@type': 'Brand', name: 'Розалии' }, category: p.sectionName,
  ...(p.price ? { offers: { '@type': 'Offer', price: p.price, priceCurrency: 'RUB', availability: 'https://schema.org/InStock',
    url: new URL(p.url, site).href } } : {}),
});
