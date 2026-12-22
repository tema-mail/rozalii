// Единый список индексируемых страниц розницы: из него строятся sitemap.xml и HTML-карта /sitemap/.
// Новая страница сайта – строка здесь (иначе её не будет в карте; проверка – scripts/check-sitemap.py).
import { R, O, SECTIONS, SIZES, SERVICES, CITIES } from './site';
import { PRODUCTS } from './catalog';

export interface PageLink { href: string; name: string }
export interface PageGroup { title: string; links: PageLink[] }

export function retailGroups(): PageGroup[] {
  return [
    { title: 'Главное', links: [{ href: R.home, name: 'Главная' }, { href: R.about, name: 'О компании' }, { href: R.contacts, name: 'Контакты' }] },
    { title: 'Каталог', links: [
      { href: R.catalog, name: 'Общий каталог' },
      ...SECTIONS.map((s) => ({ href: `/catalog/${s.key}/`, name: s.name })),
      ...SIZES.map((z) => ({ href: `${R.wreaths}${z.slug}/`, name: `Венки ${z.cm} см` })),
      { href: R.cemetery, name: 'Венки на кладбище' },
    ] },
    ...SECTIONS.map((s) => ({ title: s.name, links: PRODUCTS.filter((p) => p.section === s.key).map((p) => ({ href: p.url, name: p.title })) })),
    { title: 'Услуги', links: [{ href: R.services, name: 'Все услуги' }, ...SERVICES.map((s) => ({ href: `${R.services}${s.slug}/`, name: s.name }))] },
    { title: 'Доставка', links: [{ href: R.delivery, name: 'Доставка и оплата' }, ...CITIES.map((c) => ({ href: `${R.delivery}${c.slug}/`, name: `Доставка – ${c.name}` }))] },
  ];
}

/** Документы: в HTML-карте есть, в sitemap.xml не кладём (не продвигаем). */
export const LEGAL_LINKS: PageLink[] = [
  { href: R.policy, name: 'Политика конфиденциальности' },
  { href: R.agreement, name: 'Пользовательское соглашение' },
  { href: R.consent, name: 'Согласие на обработку персональных данных' },
];

/** Индексируемые страницы опта. /cooperation/ и /price-list/ – noindex, пока клиент не дал условия и цены: добавить сюда, когда откроем. */
export function optGroups(): PageGroup[] {
  return [
    { title: 'Опт', links: [
      { href: O.home, name: 'Главная' },
      { href: O.catalog, name: 'Оптовый каталог' },
      ...SECTIONS.map((s) => ({ href: `/catalog/${s.opt}/`, name: `${s.short} оптом` })),
      { href: O.delivery, name: 'Доставка по России' },
      { href: O.production, name: 'Производство' },
      { href: O.contacts, name: 'Контакты' },
    ] },
  ];
}
